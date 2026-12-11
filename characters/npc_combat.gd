extends "res://characters/polo_man/action_poses.gd"

signal knocked_down

const Armor := preload("res://characters/armor/body_armor.gd")
const VehicleCondition := preload("res://vehicles/damage/vehicle_condition.gd")
const Contact := preload("res://characters/melee_range.gd")
const Art := preload("res://characters/npc_action_art.gd")
const LootPickup := preload("res://characters/items/LootPickup.tscn")
const CASH_DROP_CHANCE := 0.60
const AMMO_DROP_CHANCE := 0.60
const PUNCH_HIT := preload("res://characters/sounds/punch_hit.wav")
# CartoonPunch by nicholasdaryl (CC0), https://freesound.org/s/563356/
const VEHICLE_HIT := preload("res://characters/sounds/vehicle_hit.wav")
enum Behavior { CALM, COUNTER, FLEE, RETURNING, DOWN, WARY, STARTLED, DEAD, STUMBLING, WATCHING, POLICE_DUTY, ARMED_COUNTER }
const NOTICE_RADIUS := 150.0
const AIM_RADIUS := 300.0
const SHOT_RADIUS := 390.0
const LAUNCH_SPEED := 128.0
const PRONE_LAYER := 4
const FLIGHT_GRAVITY := 440.0
const KNOCKOUT_SECONDS := 15.0
const SHOT_QUIET_SECONDS := 35.0
const STUMBLE_PAUSE := 0.28
const GET_UP_SECONDS := 0.58
const DODGE_SPEED := 84.0
const DODGE_BRAKING := 240.0
const RUN_ACCELERATION := 145.0
const FIRST_STEP_SPEED := 28.0
const RUN_GAIT_SPEED := 56.0

static var force_melee_counter := OS.is_debug_build() and bool(ProjectSettings.get_setting("debug/combat/force_melee_counter", false))

static var force_gun_counter := not force_melee_counter and OS.is_debug_build() and bool(ProjectSettings.get_setting("debug/combat/force_gun_counter", false))

@export_range(0, 1) var counter_chance := 0.2
const COUNTER_DRAW_DELAY := 0.30
enum CounterPhase { NONE, OPENING_PUNCH, DRAW_DELAY, GUN }
var counter_phase := CounterPhase.NONE
var _counter_draw_left := 0.0
var behavior := Behavior.CALM:
	set(value):
		behavior = value
		if counter_phase != CounterPhase.NONE and value in [Behavior.CALM, Behavior.RETURNING, Behavior.DOWN, Behavior.DEAD]:
			counter_phase = CounterPhase.NONE
var max_health: int
var health: float
var armor: Armor
var guaranteed_cash := false
var carried_cash: int
var carried_ammo_kind := -1
var _loot_dropped := false
var vehicle_reaction_time := randf_range(0.46, 0.70)
var _rng := RandomNumberGenerator.new()
var _art := Art.new()
var _opponent: CharacterRig
var _trail := PackedVector2Array()
var _home_facing: CharacterRig.Facing
var _panic_distance := 210.0
var _startle_time := 0.0
var _flee_lift := 0.0
var _attention := 0.0
var _shot_panic := false
var _shot_origin := Vector2.ZERO
var _escape_speed := 102.0
var _stumble_after := INF
var _stumble_elapsed := 0.0
var _quiet_seconds := SHOT_QUIET_SECONDS
var _recover := 0.0
var _stride_speed := 0.0
var _last_stride_tick := -2
var _dodge_goal := Vector2.ZERO
var _dodge_remaining := 0.0
var _route_side := 1.0
var _path := preload("res://characters/pedestrian_path.gd").new()
var _fall_time := 0.0
var _fall_side := 1.0
const FallArt := preload("res://characters/npc_fall_art.gd")
const FALL_DURATION := FallArt.DURATION
var _fall_art: FallArt
var _flight_duration := 0.0
var _flight_elapsed := 0.0
var _launch_vehicle: PhysicsBody2D
var _wake_in := 0.0
var _remembers_player := false
var _sight_check_in := 0.0
@onready var _feet: CollisionShape2D = rig.get_node("Feet")
@onready var _standing_shape := _feet.shape
@onready var _standing_layer := rig.collision_layer
@onready var _standing_mask := rig.collision_mask
@onready var _standing_z := rig.z_index
@onready var _shadow: Polygon2D = rig.get_node("ContactShadow")
@onready var _core: Polygon2D = _shadow.get_node("Core")
@onready var _standing_shadow := _shadow.polygon
@onready var _standing_core := _core.polygon
@onready var _standing_shadow_scale := _shadow.scale
@onready var _standing_core_scale := _core.scale


static func melee_damage() -> int:
	return 100 if force_melee_counter else 12


static func roll_health(rng: RandomNumberGenerator) -> int:
	return rng.randi_range(50, 100)


static func incapacitated(remaining: float, maximum: float, gunshot: bool) -> bool:
	return remaining <= 0.0 if gunshot else remaining <= maximum * 0.2


func _ready() -> void:
	if "appearance_seed" in rig:
		_rng.seed = rig.get("appearance_seed")
	else:
		_rng.seed = hash([rig.scene_file_path, rig.position, rig.name])
	max_health = roll_health(_rng)
	health = max_health
	carried_cash = randi_range(1, 50)
	strike.connect(_counter_contact)
	set_physics_process(false)


func busy() -> bool:
	return behavior != Behavior.CALM


func fallen() -> bool:
	return behavior in [Behavior.DOWN, Behavior.DEAD]


func dodge_vehicle(near_exit: Vector2, far_exit: Vector2, forward: Vector2, until_clear: float) -> bool:
	if fallen() or behavior == Behavior.STUMBLING or rig.ejecting() or current != Action.IDLE:
		return false
	for exit: Vector2 in [near_exit, far_exit]:
		for angle_offset: float in [0.0, 0.65, -0.65]:
			var escape := exit + forward * exit.length() * angle_offset
			if rig.test_move(rig.global_transform, escape):
				continue
			if behavior == Behavior.CALM:
				_notice(null)
				behavior = Behavior.RETURNING
			_dodge_goal = rig.global_position + escape
			_dodge_remaining = until_clear + 0.15
			return true
	return false


func _notice(attacker: CharacterRig) -> void:
	if behavior == Behavior.CALM:
		_trail = PackedVector2Array([rig.global_position])
		_home_facing = rig.facing
		_route_side = -1 if _rng.randf() < 0.5 else 1
	_opponent = attacker
	set_physics_process(true)


func can_witness_melee(attacker: CharacterRig) -> bool:
	return (not _remembers_player
			and behavior in [Behavior.CALM, Behavior.RETURNING, Behavior.WARY, Behavior.WATCHING]
			and can_see(attacker, NOTICE_RADIUS))


func notice_melee(attacker: CharacterRig, intervene: bool) -> void:
	_notice(attacker)
	behavior = Behavior.COUNTER if intervene else Behavior.WATCHING
	_attention = 6.0 if intervene else 2.5
	rig.velocity = Vector2.ZERO
	rig.advance_walk(0)
	var toward := attacker.global_position - rig.global_position
	if not toward.is_zero_approx():
		rig.facing = Contact.facing(toward)


func notice_weapon(attacker: CharacterRig, targeted: bool) -> void:
	if not can_draw_counter_weapon() or (force_melee_counter and behavior == Behavior.COUNTER):
		return
	if fallen() or _shot_panic or behavior == Behavior.POLICE_DUTY:
		return
	if behavior == Behavior.FLEE:
		if targeted:
			_attention = maxf(_attention, 2.0)
			_panic_distance = maxf(_panic_distance,AIM_RADIUS+50)
		return
	if behavior == Behavior.STARTLED:
		return
	if not targeted and behavior == Behavior.COUNTER:
		return
	_notice(attacker)
	if targeted:
		_stop_action()
		behavior = Behavior.STARTLED
		_startle_time = 0.42
		_panic_distance = AIM_RADIUS+50
		_attention = 5.0
	else:
		behavior = Behavior.WARY
		_attention = 0.7
	var toward := attacker.global_position-rig.global_position
	if not toward.is_zero_approx():
		rig.facing = Contact.facing(toward)


func hear_shot(attacker: CharacterRig, origin := Vector2.INF) -> void:
	if not can_draw_counter_weapon() or (force_melee_counter and behavior == Behavior.COUNTER):
		return
	if fallen() or behavior == Behavior.POLICE_DUTY:
		return
	_notice(attacker)
	if current == Action.MELEE:
		_stop_action()
	if not _shot_panic:
		_shot_panic = true
		_quiet_seconds = _rng.randf_range(SHOT_QUIET_SECONDS, SHOT_QUIET_SECONDS + 18.0)
		_escape_speed = _rng.randf_range(62.0, 128.0)
		_panic_distance = SHOT_RADIUS + _rng.randf_range(75.0, 190.0)
		_stumble_after = _rng.randf_range(30.0, 135.0) if _rng.randf() < 0.10 else INF
		if behavior != Behavior.FLEE:
			behavior = Behavior.STARTLED
			_startle_time = _rng.randf_range(0.06, 1.35)
			rig.advance_walk(0)
	_shot_origin = origin if origin.is_finite() else attacker.global_position
	_attention = _quiet_seconds


func _apply_damage(damage: float, minimum_health: int) -> void:
	var previous := health
	health = maxf(minimum_health, health - damage)
	rig.flash_on_hit()
	if previous > 0 and health == 0:
		get_tree().call_group(&"npc_death_feedback", &"flash")


func take_hit(attacker: CharacterRig, damage: int, gunshot := false, gun: Texture2D = null) -> void:
	if damage <= 0 or behavior == Behavior.DEAD or (fallen() and not gunshot):
		return
	# Melee leaves at least one HP.
	var received := armor.damage_after_hit(damage, gun) if gunshot and armor else float(damage)
	_apply_damage(received, 0 if gunshot else 1)
	if behavior == Behavior.DOWN:
		if health == 0:
			behavior = Behavior.DEAD
			_draw_fall()
		return
	if behavior == Behavior.STUMBLING:
		_finish_stumble()
	_lower_flee_hands()
	var was_calm := behavior in [Behavior.CALM, Behavior.RETURNING, Behavior.WARY, Behavior.WATCHING]
	if not gunshot:
		if force_gun_counter and counter_phase == CounterPhase.NONE:
			counter_phase = CounterPhase.OPENING_PUNCH
			if rig.has_method(&"holster_weapon"):
				rig.call(&"holster_weapon")
		rig.play_action_sound(PUNCH_HIT)
	if force_melee_counter or counter_phase == CounterPhase.OPENING_PUNCH or (force_gun_counter and behavior == Behavior.POLICE_DUTY):
		_notice(attacker)
		_shot_panic = false
		if behavior != Behavior.POLICE_DUTY:
			behavior = Behavior.COUNTER
	elif gunshot:
		hear_shot(attacker)
	else:
		_notice(attacker)
		if was_calm:
			behavior = Behavior.COUNTER if _rng.randf() < counter_chance else Behavior.FLEE
			_panic_distance = 210
	var toward := attacker.global_position - rig.global_position
	if not toward.is_zero_approx():
		rig.facing = Contact.facing(toward)
	rig.velocity = Vector2.ZERO
	if incapacitated(health, max_health, gunshot):
		_fall_side = -1.0 if toward.x > 0 else 1.0
		_knock_out(false, health == 0)
		return
	play(Action.HIT)
	_attention = maxf(_attention, 6.0)
	_recover = 0.06


func _drop_loot() -> void:
	if _loot_dropped:
		return
	_loot_dropped = true
	var parent := rig.get_parent()
	if carried_cash > 0 and (guaranteed_cash or randf() < CASH_DROP_CHANCE):
		var cash := LootPickup.instantiate()
		cash.amount = carried_cash
		cash.position = rig.position + Vector2(0, 10)
		parent.add_child(cash)
	carried_cash = 0
	if carried_ammo_kind >= 0 and randf() < AMMO_DROP_CHANCE:
		var ammo := LootPickup.instantiate()
		ammo.set_ammo(carried_ammo_kind, randi_range(4, 12))
		ammo.position = rig.position + Vector2(18, 10)
		parent.add_child(ammo)


# Return time airborne so the striking vehicle can recognize the same pass on landing.
func vehicle_contact(vehicle: PhysicsBody2D, incoming: Vector2, outward: Vector2,
		remaining: Vector2, previous_peak: float) -> float:
	if behavior == Behavior.DEAD or _flight_duration > 0.0:
		return 0.0
	var speed := incoming.length() if fallen() else maxf(0.0, incoming.dot(outward))
	if speed <= 0.0:
		return 0.0
	if behavior == Behavior.STUMBLING:
		_finish_stumble()
	var previous_damage := _vehicle_damage(previous_peak)
	var damage := _vehicle_damage(speed) - previous_damage
	if damage > 0:
		if previous_damage == 0:
			rig.play_action_sound(VEHICLE_HIT, lerpf(-6.0, 0.0, smoothstep(20.0, LAUNCH_SPEED, speed)))
		_apply_damage(damage, 0)
	if fallen():
		if health == 0:
			behavior = Behavior.DEAD
			_draw_fall()
		return 0.0
	if speed >= LAUNCH_SPEED or health == 0:
		var impulse := outward * speed * 0.9 + incoming.slide(outward) * 0.25
		_fall_side = -1.0 if impulse.x < 0 else 1.0
		if speed >= LAUNCH_SPEED:
			_flight_duration = clampf(speed * 0.0026, 0.34, 0.65)
			impulse = _deflect_launch(vehicle, incoming, outward, impulse)
		rig.facing = Contact.facing(-impulse)
		_knock_out(false, health == 0)
		if speed >= LAUNCH_SPEED:
			launch_fallen(vehicle, impulse, _flight_duration)
		return _flight_duration
	if behavior == Behavior.CALM:
		_notice(null)
	_lower_flee_hands()
	behavior = Behavior.FLEE if _shot_panic else Behavior.RETURNING
	if current != Action.HIT:
		play(Action.HIT)
	var push := maxf(0.0, remaining.dot(outward))
	if push > 0.0:
		rig.add_collision_exception_with(vehicle)
		rig.move_and_collide(outward * push)
		rig.remove_collision_exception_with(vehicle)
		if rig.global_position.distance_to(_trail[-1]) > 12.0:
			_trail.append(rig.global_position)
	return 0.0


func launch_fallen(vehicle: PhysicsBody2D, impulse: Vector2, duration: float) -> void:
	rig.velocity = impulse
	_flight_duration = duration
	_flight_elapsed = 0.0
	_launch_vehicle = vehicle
	rig.add_collision_exception_with(vehicle)
	rig.collision_mask = 1
	rig.collision_layer = 0
	rig.z_index = 3


func _deflect_launch(vehicle: PhysicsBody2D, incoming: Vector2, outward: Vector2,
		impulse: Vector2) -> Vector2:
	var forward := incoming.normalized()
	var side := forward.orthogonal()
	var offset := (rig.global_position - vehicle.global_position).dot(side)
	var bias := offset
	if absf(bias) < 0.5:
		bias = outward.dot(side)
	if absf(bias) < 0.001:
		bias = -1.0 if _rng.randi_range(0, 1) == 0 else 1.0
	side *= signf(bias)
	# Clear the swept silhouette even on a square hit or a wide diagonal vehicle.
	var footprint: CollisionPolygon2D = vehicle.get_node("Footprint")
	var edge := 0.0
	for point in footprint.polygon:
		edge = maxf(edge, (footprint.to_global(point) - vehicle.global_position).dot(side))
	# Roll toward the roadside so the reclining torso also clears the lane.
	if absf(side.x) > 0.25:
		_fall_side = signf(side.x)
	var body_clearance := absf(rig.body_offset.y * rig.global_scale.y) * 0.40
	var gap := edge - offset * signf(bias) + body_clearance
	var along := impulse.dot(forward)
	var lateral := maxf(impulse.dot(side), along * 0.26)
	return forward * along + side * maxf(lateral, gap / _flight_duration)


func _vehicle_damage(speed: float) -> int:
	return roundi(speed * speed / 780.0)


func _advance_flight(delta: float) -> void:
	var step := minf(delta, _flight_duration - _flight_elapsed)
	var hit := rig.move_and_collide(rig.velocity * step)
	if hit:
		rig.velocity = rig.velocity.slide(hit.get_normal())
		rig.move_and_collide(hit.get_remainder().slide(hit.get_normal()))
	_flight_elapsed += step
	var height := 0.5 * FLIGHT_GRAVITY * _flight_elapsed * (_flight_duration - _flight_elapsed)
	rig.body.position.y = -roundf(height) / rig.global_scale.y
	if _flight_elapsed >= _flight_duration:
		if is_instance_valid(_launch_vehicle):
			rig.remove_collision_exception_with(_launch_vehicle)
		_launch_vehicle = null
		_flight_duration = 0.0
		rig.velocity = Vector2.ZERO
		rig.collision_mask = 0
		rig.collision_layer = PRONE_LAYER
		rig.z_index = 1


func _show_body(row: int) -> void:
	var pose := 3 if current == Action.HIT else int(_punch)
	rig.body.hframes = 1
	rig.body.vframes = 1
	rig.body.texture = _art.frame(rig, pose, row, _frame)
	rig.body.flip_h = rig.facing == CharacterRig.Facing.LEFT


func _fit_hands(key: Vector4) -> Vector4:
	var width := rig.front_hand_offset.x / 26.0
	var height := absf(rig.front_hand_offset.y) / 20.0
	return key * Vector4(width, height, width, height)


func _physics_process(delta: float) -> void:
	if _dodge_remaining > 0.0:
		if current == Action.IDLE and not fallen() and behavior != Behavior.STUMBLING:
			_dodge_remaining = maxf(0.0, _dodge_remaining - delta)
			var start := rig.global_position
			var remaining := _dodge_goal - start
			var speed := minf(DODGE_SPEED, sqrt(2.0 * DODGE_BRAKING * remaining.length()))
			rig.move_and_collide(remaining.limit_length(_next_speed(speed, delta) * delta))
			var moved := rig.global_position - start
			if not moved.is_zero_approx():
				rig.facing = Contact.walking_facing(moved, rig.facing)
			advance_gait(moved.length(), delta, true)
			return
		_dodge_remaining = 0.0
	if counter_phase == CounterPhase.OPENING_PUNCH:
		if not is_instance_valid(_opponent) or not _opponent.exposed_to_attack() or _attention <= 0:
			counter_phase = CounterPhase.NONE
		elif current != Action.IDLE:
			advance(delta)
			return
		else:
			if behavior != Behavior.POLICE_DUTY:
				_attention -= delta
			_advance_counter_melee(Contact.target_position(_opponent) - rig.global_position, delta)
			return
	if counter_phase == CounterPhase.DRAW_DELAY:
		if current != Action.IDLE:
			advance(delta)
		else:
			_counter_draw_left -= delta
			if _counter_draw_left <= 0.0:
				counter_phase = CounterPhase.GUN
		return
	if behavior == Behavior.POLICE_DUTY:
		advance(delta)
		return
	if fallen():
		if _fall_time < FALL_DURATION or _flight_duration > 0.0:
			if _flight_duration > 0.0:
				_advance_flight(delta)
			_fall_time = minf(FALL_DURATION, _fall_time + delta)
			_draw_fall()
			if _fall_time >= FALL_DURATION and _flight_duration == 0.0:
				_fit_prone_shape()
		if behavior == Behavior.DEAD:
			set_physics_process(_fall_time < FALL_DURATION or _flight_duration > 0.0)
		else:
			_wake_in -= delta
			if _wake_in <= 0.0 and _flight_duration == 0.0:
				_wake_up()
		return
	if behavior == Behavior.STUMBLING:
		_advance_stumble(delta)
		return
	if _remembers_player and not _shot_panic and not (force_melee_counter and behavior == Behavior.COUNTER):
		_sight_check_in -= delta
		if _sight_check_in <= 0.0:
			_sight_check_in = 0.2
			_watch_for_player()
		if behavior == Behavior.CALM:
			return
	var acting := current != Action.IDLE
	advance(delta)
	if acting:
		return
	if behavior == Behavior.RETURNING:
		_return_home(delta)
		return
	_attention -= delta
	var sees_opponent := is_instance_valid(_opponent) and _opponent.exposed_to_attack()
	if _attention <= 0 or (not _shot_panic and not sees_opponent):
		_shot_panic = false
		_lower_flee_hands()
		behavior = Behavior.RETURNING
		return
	var toward := _shot_origin - rig.global_position if _shot_panic else Contact.target_position(_opponent) - rig.global_position
	if _shot_panic and sees_opponent:
		var to_player := _opponent.global_position - rig.global_position
		if to_player.length_squared() < toward.length_squared():
			toward = to_player
	if behavior == Behavior.STARTLED:
		_startle_time -= delta
		if _startle_time <= 0:
			behavior = Behavior.FLEE
		return
	if behavior == Behavior.WATCHING:
		if not toward.is_zero_approx():
			rig.facing = Contact.facing(toward)
		return
	if behavior == Behavior.WARY:
		if toward.length() < NOTICE_RADIUS-15:
			_step(-toward, 23.0, delta)
			rig.facing = Contact.facing(toward)
		else:
			rig.advance_walk(0)
		return
	if behavior == Behavior.FLEE:
		if toward.length() > _panic_distance:
			rig.advance_walk(0)
		else:
			var away := Vector2.RIGHT if toward.is_zero_approx() else -toward
			var moved := _step(away, _escape_speed if _shot_panic else 102.0, delta, true)
			if _shot_panic:
				_stumble_after -= moved
				if _stumble_after <= 0:
					_stumble_after = INF
					behavior = Behavior.STUMBLING
					_stumble_elapsed = 0.0
					_fall_side = signf(away.x) if absf(away.x) > 0.01 else _route_side
					_begin_fall(false)
					return
		_raise_flee_hands(delta)
		return
	if not force_melee_counter and toward.length() > 210:
		behavior = Behavior.RETURNING
		return
	_advance_counter_melee(toward, delta)


func _advance_counter_melee(toward: Vector2, delta: float) -> void:
	if not toward.is_zero_approx():
		rig.facing = Contact.facing(toward)
	if Contact.distance_to_target(rig, _opponent) == INF:
		walk_to(rig.global_position + toward, 74.0, delta, _opponent, true)
		return
	rig.advance_walk(0)
	_recover = maxf(0, _recover - delta)
	if _recover == 0:
		play(Action.MELEE)
		if counter_phase == CounterPhase.OPENING_PUNCH:
			return
		var taps := _rng.randi_range(0, 2)
		for i in taps:
			queue_punch()
		_recover = _rng.randf_range(0.48, 0.88)


func _raise_flee_hands(delta: float) -> void:
	_flee_lift = minf(1.0, _flee_lift + delta / 0.12)
	var lift := smoothstep(0.0, 1.0, _flee_lift)
	var profile := rig.facing in [CharacterRig.Facing.RIGHT, CharacterRig.Facing.LEFT]
	var left_on_right := rig.facing == CharacterRig.Facing.FRONT
	var spread := clampf(rig.front_hand_offset.x * 0.72, 19.0, 27.0)
	var height := rig.front_hand_offset.y * 2.4 - 16.0
	var swing := 0.0
	if rig.body.hframes == CharacterRig.ARM_SWING.size():
		swing = CharacterRig.ARM_SWING[rig.body.frame_coords.x]
	for which: CharacterRig.Hand in [CharacterRig.Hand.LEFT, CharacterRig.Hand.RIGHT]:
		var left := which == CharacterRig.Hand.LEFT
		var side := 1.0 if left == left_on_right else -1.0
		var behind := profile and (left == (rig.facing == CharacterRig.Facing.RIGHT))
		var raised := Vector2(side * spread, height + side * swing * 2.0)
		if profile:
			raised.x *= 0.82
			raised.y -= 4.0 if behind else 0.0
		if lift < 1.0:
			rig.rest_hand(which)
			raised = rig.hands[which].position.lerp(raised, lift)
		rig.pose_hand(which, raised.snapped(Vector2(2, 2)), 0, behind)


func _lower_flee_hands() -> void:
	if _flee_lift > 0:
		_flee_lift = 0.0
		rig.rest_hand(CharacterRig.Hand.LEFT)
		rig.rest_hand(CharacterRig.Hand.RIGHT)


func _counter_contact(_punch_kind: int) -> void:
	var opening := counter_phase == CounterPhase.OPENING_PUNCH
	if opening:
		counter_phase = CounterPhase.DRAW_DELAY
		_counter_draw_left = COUNTER_DRAW_DELAY
		_attention = 6.0
	if (opening or behavior in [Behavior.COUNTER, Behavior.POLICE_DUTY]) and is_instance_valid(_opponent) and _opponent.exposed_to_attack():
		if Contact.distance_to_target(rig, _opponent) < INF:
			_opponent.play_action_sound(PUNCH_HIT)
			_opponent.melee_hit.emit()


func start_police_duty(player: CharacterRig) -> void:
	_lower_flee_hands()
	_shot_panic = false
	_notice(player)
	behavior = Behavior.POLICE_DUTY
	rig.interacting = true


func end_police_duty(boarding := false) -> void:
	rig.interacting = false
	if behavior == Behavior.POLICE_DUTY:
		_stop_action()
		behavior = Behavior.CALM if boarding else Behavior.RETURNING
		_opponent = null
		if boarding:
			_dodge_remaining = 0.0
			_trail.clear()
			set_physics_process(false)


func can_draw_counter_weapon() -> bool:
	return counter_phase == CounterPhase.NONE or counter_phase == CounterPhase.GUN


func ready_to_engage() -> bool:
	return behavior == Behavior.POLICE_DUTY and can_draw_counter_weapon() and current == Action.IDLE and _dodge_remaining <= 0.0


func patrol_step(destination: Vector2, speed: float, delta: float, engage: bool, target: PhysicsBody2D = null,
		running := false, record_trail := true) -> void:
	if not ready_to_engage():
		return
	_recover = maxf(0, _recover - delta)
	if engage and is_instance_valid(_opponent) and _opponent.exposed_to_attack():
		var offset := Contact.target_position(_opponent) - rig.global_position
		if offset.length_squared() <= Contact.MAX_REACH ** 2:
			rig.facing = Contact.facing(offset)
			if Contact.distance_to_target(rig, _opponent) < INF:
				rig.advance_walk(0)
				if _recover == 0:
					play(Action.MELEE)
					_recover = 1.0
				return
	walk_to(destination, speed, delta, target, running or engage, record_trail)


# Use the last voluntary step, including a sidewalk or patrol step. After a pause
# start at walking pace again, independently of impact and ejection velocity.
func _next_speed(target: float, delta: float) -> float:
	var previous := FIRST_STEP_SPEED
	if Engine.get_physics_frames() - _last_stride_tick <= 1 and _stride_speed > 0.0:
		previous = _stride_speed
	return minf(target, previous + RUN_ACCELERATION * delta)


func advance_gait(distance: float, delta: float, running := false) -> void:
	_stride_speed = distance / delta
	_last_stride_tick = Engine.get_physics_frames()
	rig.advance_walk(distance, running and _stride_speed >= RUN_GAIT_SPEED)


func walk_to(destination: Vector2, speed: float, delta: float, target: PhysicsBody2D = null,
		running := false, record_trail := true) -> float:
	var step := _path.next_step(rig, destination, delta, target)
	return _step(step, speed, delta, running, record_trail)


func _step(vector: Vector2, speed: float, delta: float, running := false, record_trail := true) -> float:
	var direction := vector.normalized()
	var travel := minf(vector.length(), _next_speed(speed, delta) * delta)
	var before := rig.global_position
	for turn: float in [0.0, 0.65, -0.65, 1.22, -1.22, 1.57, -1.57]:
		var step := direction.rotated(turn*_route_side) * travel
		if not rig.test_move(rig.global_transform,step):
			rig.move_and_collide(step)
			break
	var moved := rig.global_position-before
	if moved.length_squared() > 0.0001:
		rig.facing = Contact.walking_facing(moved, rig.facing)
		if record_trail and not _trail.is_empty() and behavior != Behavior.RETURNING and rig.global_position.distance_to(_trail[-1]) >= 12:
			_trail.append(rig.global_position)
	advance_gait(moved.length(), delta, running)
	return moved.length()


func _return_home(delta: float) -> void:
	var remaining := _trail[-1] - rig.global_position
	if remaining.length() <= 0.5:
		_trail.resize(_trail.size()-1)
		if _trail.is_empty():
			rig.advance_walk(0)
			rig.facing = _home_facing
			behavior = Behavior.CALM
			_opponent = null
			set_physics_process(_remembers_player)
	else:
		walk_to(_trail[-1], 51.0, delta)


func _stop_action() -> void:
	current = Action.IDLE
	_queued = 0
	_grace = 0
	rig.velocity = Vector2.ZERO
	rig.advance_walk(0)
	for hand in rig.hands:
		hand.scale = Vector2.ONE
	rig.rest_hand(CharacterRig.Hand.LEFT)
	rig.rest_hand(CharacterRig.Hand.RIGHT)
	rig.refresh_artwork()


func _knock_out(settled: bool, dead := false) -> void:
	behavior = Behavior.DEAD if dead else Behavior.DOWN
	_wake_in = KNOCKOUT_SECONDS
	_shot_panic = false
	_opponent = null
	_trail.clear()
	_begin_fall(settled)
	if not settled:
		_drop_loot()
		get_tree().call_group(&"wanted_reports", &"on_npc_incapacitated", self)
		knocked_down.emit()
	set_physics_process(not settled or not dead)


func _begin_fall(settled: bool) -> void:
	_flee_lift = 0.0
	_stop_action()
	rig.z_index = 1
	rig.collision_layer = PRONE_LAYER
	rig.collision_mask = 0
	rig.get_node("SunShadow").hide()
	_fall_art = FallArt.new(rig)
	_fall_time = FALL_DURATION if settled else 0.0
	_draw_fall()
	if settled:
		_fit_prone_shape()


func _restore_standing_pose() -> void:
	_feet.shape = _standing_shape
	rig.collision_layer = _standing_layer
	rig.collision_mask = _standing_mask
	rig.z_index = _standing_z
	_shadow.polygon = _standing_shadow
	_core.polygon = _standing_core
	_shadow.scale = _standing_shadow_scale
	_core.scale = _standing_core_scale
	rig.get_node("SunShadow").show()
	_fall_art = null
	_stop_action()


func _advance_stumble(delta: float) -> void:
	var was_falling := _stumble_elapsed < FALL_DURATION
	_stumble_elapsed += delta
	var rising := _stumble_elapsed - FALL_DURATION - STUMBLE_PAUSE
	if rising >= GET_UP_SECONDS:
		_finish_stumble()
		return
	_fall_time = minf(_stumble_elapsed, FALL_DURATION) * (1.0 - maxf(0.0, rising) / GET_UP_SECONDS)
	_draw_fall()
	if was_falling and _stumble_elapsed >= FALL_DURATION:
		_fit_prone_shape()


func _finish_stumble() -> void:
	_restore_standing_pose()
	behavior = Behavior.FLEE


func _wake_up() -> void:
	_restore_standing_pose()
	behavior = Behavior.CALM
	_remembers_player = true
	_sight_check_in = 0.0
	_watch_for_player()


func can_see(player: PhysicsBody2D, radius: float) -> bool:
	if rig.global_position.distance_squared_to(player.global_position) > radius * radius:
		return false
	var rider := player as CharacterRig
	return sight_clear(rig, rider.exposed_mount if rider and rider.exposed_mount else player)


static func sight_clear(observer: PhysicsBody2D, subject: PhysicsBody2D, obstacle_mask := 1) -> bool:
	var excluded: Array[RID] = [observer.get_rid(), subject.get_rid()]
	var sight := PhysicsRayQueryParameters2D.create(observer.global_position, subject.global_position, obstacle_mask, excluded)
	sight.hit_from_inside = true
	var space := observer.get_world_2d().direct_space_state
	var hit := space.intersect_ray(sight)
	while not hit.is_empty() and VehicleCondition.is_cycle(hit.collider):
		excluded.append(hit.rid)
		sight.exclude = excluded
		hit = space.intersect_ray(sight)
	return hit.is_empty()


func _watch_for_player() -> void:
	var player := get_tree().get_first_node_in_group(&"player") as CharacterRig
	if not player or not player.exposed_to_attack() or player.get_world_2d() != rig.get_world_2d():
		return
	if not can_see(player, NOTICE_RADIUS):
		return
	if current == Action.MELEE:
		_stop_action()
	_notice(player)
	behavior = Behavior.FLEE
	_panic_distance = maxf(_panic_distance, 210.0)
	_attention = maxf(_attention, 6.0)


func _draw_fall() -> void:
	_fall_art.draw(rig, _fall_side, _fall_time, behavior == Behavior.DEAD)


# The final shadow follows the reclining silhouette, including its offset from the feet.
func _fit_prone_shape() -> void:
	var shadow: Polygon2D = rig.get_node("ContactShadow")
	var shape := ConvexPolygonShape2D.new()
	shape.set_point_cloud(shadow.transform * shadow.polygon)
	rig.get_node("Feet").shape = shape


func save_condition() -> Dictionary:
	return {"health":health, "cash":carried_cash, "down":fallen(), "dead":behavior == Behavior.DEAD, "side":_fall_side,
			"guaranteed_cash":guaranteed_cash, "loot_dropped":_loot_dropped, "ammo_kind":carried_ammo_kind,
			"wake_in":_wake_in, "remembers_player":_remembers_player,
			"shot_wait":_attention if _shot_panic else 0.0,
			"position":rig.global_position, "facing":int(rig.facing), "vehicle_reaction_time":vehicle_reaction_time}


func restore_condition(condition: Dictionary) -> void:
	health = condition.health
	vehicle_reaction_time = condition.get("vehicle_reaction_time", vehicle_reaction_time)
	_remembers_player = condition.get("remembers_player", false)
	set_physics_process(_remembers_player)
	guaranteed_cash = condition.get("guaranteed_cash", false)
	carried_cash = condition.get("cash", 0 if condition.down else carried_cash)
	_loot_dropped = condition.get("loot_dropped", condition.down or carried_cash == 0)
	carried_ammo_kind = condition.get("ammo_kind", carried_ammo_kind)
	if condition.down:
		rig.facing = condition.facing
		_fall_side = condition.side
		var dead: bool = condition.get("dead", false)
		health = 0 if dead else maxf(1, health)
		_knock_out(true, dead)
		_wake_in = condition.get("wake_in", KNOCKOUT_SECONDS)
