extends Node2D

signal gunshot_fired(at: Vector2)
signal crime_committed(severity: int, victims: Array)

const Wallet := preload("res://characters/polo_man/wallet.gd")
const MotorcycleAudio := preload("res://vehicles/dirt_bike/motorcycle_audio.gd")
const PedalAudio := preload("res://vehicles/beach_cruiser/pedal_audio.gd")
const EngineAudio := preload("res://vehicles/hatchback/engine_audio.gd")
const DrivableVehicle := preload("res://vehicles/hatchback/drivable_hatchback.gd")
const PoliceOfficer := preload("res://characters/police/officer.gd")
const MuzzleFlash := preload("res://characters/items/muzzle_flash.gd")
const RECOIL_PX := 5.0  # Local artwork pixels.
const ShotStreak := preload("res://characters/items/shot_streak.gd")
const SpentShell := preload("res://characters/items/spent_shell.gd")
const PISTOL := preload("res://characters/items/sidearm.png")
const REVOLVER := preload("res://characters/items/revolver.png")
const UZI := preload("res://characters/items/uzi.png")
const CARBINE := preload("res://characters/items/carbine.png")
const AK47 := preload("res://characters/items/ak47.png")
const CARBINE_EMPTY := preload("res://characters/items/carbine_empty.png")
const UZI_EMPTY := preload("res://characters/items/uzi_empty.png")
const CARBINE_MAG := preload("res://characters/items/carbine_magazine.png")
const UZI_MAG := preload("res://characters/items/uzi_magazine.png")
# Socket is the seated magazine's top-left relative to the right-hand grip.
# Grab is the left palm in magazine pixels; depth is the number of hidden rows.
const MAGAZINE_ART := {
	PISTOL: {
		"mag": preload("res://characters/items/sidearm_magazine.png"),
		"empty": preload("res://characters/items/sidearm_empty.png"),
		"socket": Vector2(-4, -4), "grab": Vector2(6, 9), "depth": 9,
		"travel": Vector2(-4, 15), "incline": 0.34,
	},
	UZI: {
		"mag": UZI_MAG, "empty": UZI_EMPTY,
		"socket": Vector2(-2, -7), "grab": Vector2(5, 12), "depth": 10,
		"travel": Vector2(0, 15), "incline": 0.22,
	},
	CARBINE: {
		"mag": CARBINE_MAG, "empty": CARBINE_EMPTY,
		"socket": Vector2(8, -10), "grab": Vector2(7, 14), "depth": 6,
		"travel": Vector2(0, 11), "incline": 0.42,
	},
	AK47: {
		"mag": preload("res://characters/items/ak47_magazine.png"),
		"empty": preload("res://characters/items/ak47_empty.png"),
		"socket": Vector2(10, -8), "grab": Vector2(8, 13), "depth": 5,
		"travel": Vector2(3, 14), "incline": 0.42,
	},
}
const CARBINE_SEAT := 0.98
const UZI_SEAT := 0.56
const RIFLE_ART := {
	CARBINE: {"grip": Vector2(20, 13), "forend": Vector2(40, 9), "muzzle": Vector2(63, 6)},
	AK47: {"grip": Vector2(22, 14), "forend": Vector2(48, 9), "muzzle": Vector2(71, 7)},
}
const SHOTGUN := preload("res://characters/items/shotgun.png")
const SHOTGUN_GRIP := Vector2(23, 13)
const PUMP_REST := Vector2(49, 10) - SHOTGUN_GRIP
const PUMP_TRAVEL := 12.0
const PUMP_REAR_STOP := 0.33
const EJECTION_PORT := Vector2(32, 6) - SHOTGUN_GRIP
const PUMP_CYCLE := 0.64
const SHELL_TIME := 0.70
const SHELL_SEAT := 0.48
const SHELL_CLICK := 0.27  # Offset in shotgun_shell.wav.
const PELLET_ANGLES := [-0.14, -0.095, -0.045, 0.0, 0.05, 0.10, 0.145]

const CYLINDER_CAPACITY := 6
const UZI_CAPACITY := 24
const UZI_SHOT_INTERVAL := 0.12
const REVOLVER_SHOT_INTERVAL := 0.4
const SHOT_INTERVALS := {PISTOL: 0.0, REVOLVER: REVOLVER_SHOT_INTERVAL, UZI: UZI_SHOT_INTERVAL, CARBINE: 0.23, SHOTGUN: PUMP_CYCLE, AK47: 0.15}
const RELOAD_DURATION := 1.4
const UZI_RELOAD_DURATION := 1.12

@export var walk_speed := 96.0
@export var run_speed_multiplier := 1.75
@export_range(0, 1) var melee_help_chance := 0.08

const GunContact := preload("res://characters/npc_gun_contact.gd")
const SHOT_DAMAGE := {PISTOL: 22, REVOLVER: 32, UZI: 15, CARBINE: 26, AK47: 29, SHOTGUN: 8}
var _notice_in := 0.0
const AIM_THREAT_SECONDS := 3.0
var _aimed_npc_id := 0
var _aimed_seconds := 0.0

const MeleeContact := preload("res://characters/melee_range.gd")
const AimCursor := preload("res://ui/aim_cursor.gd")
const NpcCombat := preload("res://characters/npc_combat.gd")
const ActionPoses := preload("res://characters/polo_man/action_poses.gd")
const FollowCamera := preload("res://world/follow_camera.gd")
@onready var actions: ActionPoses = $Objects/PoloMan/ActionPoses
@onready var player: CharacterRig = $Objects/PoloMan
@onready var footsteps: AudioStreamPlayer = $Footsteps
@onready var car: DrivableVehicle = $Objects/StarterCar
@onready var ignition: Timer = $VehicleAudio/Ignition
@onready var motorcycle_audio: MotorcycleAudio = $VehicleAudio/MotorcycleAudio
@onready var pedal_audio: PedalAudio = $VehicleAudio/PedalAudio
@onready var engine_audio: EngineAudio = $VehicleAudio/EngineAudio
@onready var engine_start: AudioStreamPlayer = $VehicleAudio/EngineStart
@onready var door_close: AudioStreamPlayer = $VehicleAudio/DoorClose
@onready var door_open: AudioStreamPlayer = $VehicleAudio/DoorOpen
@onready var vehicle_hint: Label = $HUD/VehicleHint
@onready var camera: FollowCamera = $Objects/PoloMan/FollowCamera
@onready var sidearm: Sprite2D = $Sidearm
@onready var shot_sound: AudioStreamPlayer = $Sidearm/ShotSound
@onready var revolver_shot: AudioStreamPlayer = $Sidearm/RevolverShot
@onready var revolver_reload: AudioStreamPlayer = $Sidearm/RevolverReload
@onready var uzi_shot: AudioStreamPlayer = $Sidearm/UziShot
@onready var uzi_reload: AudioStreamPlayer = $Sidearm/UziReload
@onready var carbine_shot: AudioStreamPlayer = $Sidearm/CarbineShot
@onready var ak47_shot: AudioStreamPlayer = $Sidearm/AK47Shot
@onready var ak47_reload: AudioStreamPlayer = $Sidearm/AK47Reload
@onready var carbine_reload: AudioStreamPlayer = $Sidearm/CarbineReload
@onready var pump: Sprite2D = $Sidearm/Pump
@onready var shotgun_shot: AudioStreamPlayer = $Sidearm/ShotgunShot
@onready var shotgun_cycle: AudioStreamPlayer = $Sidearm/ShotgunCycle
@onready var shotgun_shell: AudioStreamPlayer = $Sidearm/ShotgunShell
@onready var loading_gate: Sprite2D = $Sidearm/LoadingGate
@onready var reload_magazine: Sprite2D = $ReloadMagazine
@onready var live_shell: Sprite2D = $LiveShell
@onready var muzzle: MuzzleFlash = $Sidearm/Muzzle
@onready var shot_effects: Node2D = $ShotEffects

const TouchControls := preload("res://ui/touch/touch_controls.gd")
@onready var touch: TouchControls = get_node_or_null("HUD/TouchControls")
@onready var ammo_label: Label = $HUD/RevolverAmmo
@onready var aim_cursor: AimCursor = $HUD/AimCursor

var interaction_text := ""
var _equipped: Texture2D
var _capacity: Dictionary[Texture2D, int] = {PISTOL: 12, REVOLVER: CYLINDER_CAPACITY, UZI: UZI_CAPACITY, CARBINE: 15, SHOTGUN: 6, AK47: 30}
var _rounds: Dictionary[Texture2D, int] = _capacity.duplicate()
var _shot_cooldown: Dictionary[Texture2D, float] = {PISTOL: 0.0, REVOLVER: 0.0, UZI: 0.0, CARBINE: 0.0, SHOTGUN: 0.0, AK47: 0.0}
var _reload_after_pump := false
var _pump_direction := Vector2.RIGHT
var _pump_facing := CharacterRig.Facing.RIGHT
var _reload: Tween
var _reload_sound: AudioStreamPlayer
var _right_start: Vector2
var _left_start: Vector2
var _start_angle: float

var _pullback := 0.0
var _recoil: Tween
var _player_bounds: Rect2
var _map_bounds: Rect2
var _driving := false
var _seated := false
var _standing_z := 0


func _ready() -> void:
	var wallet := player.get_node("Wallet") as Wallet
	wallet.balance_changed.connect(_update_balance)
	_update_balance(wallet.balance)
	actions.strike.connect(_strike_npc)
	player.melee_hit.connect(play_player_hit)
	_set_map_limits()
	sidearm.reparent(player.grip(CharacterRig.Hand.RIGHT), false)
	live_shell.reparent(player.grip(CharacterRig.Hand.LEFT), false)
	reload_magazine.reparent(player.grip(CharacterRig.Hand.LEFT), false)
	_equip(REVOLVER)


func _update_balance(balance: int) -> void:
	$HUD/Cash/Balance.text = "$%d" % balance


func _play_footstep(running: bool) -> void:
	footsteps.volume_db = -21.0 if running else -23.0
	footsteps.play()


func _map_area() -> Rect2:
	var bounds := Rect2()
	for child in $City.get_children():
		var layer := child as TileMapLayer
		if not layer:
			continue
		var used := layer.get_used_rect()
		if not used.has_area():
			continue
		var tile_size := Vector2(layer.tile_set.tile_size)
		var corner := layer.map_to_local(used.position) - tile_size * 0.5
		var area := layer.global_transform * Rect2(corner, Vector2(used.size) * tile_size)
		bounds = bounds.merge(area) if bounds.has_area() else area
	return bounds


func _set_map_limits() -> void:
	var bounds := _map_area()
	_map_bounds = bounds
	camera.limit_left = floori(bounds.position.x)
	camera.limit_top = floori(bounds.position.y)
	camera.limit_right = ceili(bounds.end.x)
	camera.limit_bottom = ceili(bounds.end.y)
	camera.force_update_scroll()

	# The player's origin is at the feet. Keep the whole body in view at the map edges.
	var body := player.body.global_transform * player.body.get_rect()
	_player_bounds = Rect2(bounds.position + player.global_position - body.position, bounds.size - body.size)


func _equip(texture: Texture2D) -> void:
	if texture == _equipped:
		return
	if _reload:
		_end_reload()
	if _two_handed():
		player.rest_hand(CharacterRig.Hand.LEFT)
	if _equipped == SHOTGUN:
		_stow_shotgun()
	if _recoil:
		_recoil.kill()
	_pullback = 0.0
	_equipped = texture
	sidearm.texture = texture
	pump.visible = texture == SHOTGUN
	ammo_label.visible = _capacity.has(texture)
	_update_ammo()
	if texture == SHOTGUN:
		sidearm.offset = -SHOTGUN_GRIP
		muzzle.position = Vector2(73, 5) - SHOTGUN_GRIP
		_resume_shotgun()
	elif RIFLE_ART.has(texture):
		var art: Dictionary = RIFLE_ART[texture]
		sidearm.offset = -art.grip
		muzzle.position = art.muzzle - art.grip
	elif texture == UZI:
		sidearm.offset = Vector2(-14, -15)
		muzzle.position = Vector2(24, -8)
	elif texture == REVOLVER:
		sidearm.offset = Vector2(-5, -11)
		muzzle.position = Vector2(20, -7)
	else:
		sidearm.offset = Vector2(-4, -8)
		muzzle.position = Vector2(16, -5)
	muzzle.clear_flash()


func _two_handed() -> bool:
	return RIFLE_ART.has(_equipped) or _equipped == SHOTGUN


func _stow_shotgun() -> void:
	shotgun_cycle.stop()
	_reload_after_pump = false


func _resume_shotgun() -> void:
	_update_pump()
	if _shot_cooldown[SHOTGUN] > 0.0:
		shotgun_cycle.play(PUMP_CYCLE - _shot_cooldown[SHOTGUN])


func _update_pump() -> void:
	# The rear and front stops coincide with the two clicks in shotgun_cycle.wav.
	var t := PUMP_CYCLE - _shot_cooldown[SHOTGUN]
	var stroke := smoothstep(0.14, PUMP_REAR_STOP, t) - smoothstep(0.41, 0.57, t)
	pump.position = PUMP_REST - Vector2(roundf(PUMP_TRAVEL * stroke), 0)


func _physics_process(delta: float) -> void:
	var acting := actions.current != ActionPoses.Action.IDLE
	actions.advance(delta)
	if not acting and not _driving and not _seated and not _reload and _aim_held():
		_observe_aim(_aim_target(), delta)
	else:
		_reset_aim_threat()
	if acting:
		return
	var movement := Vector2.ZERO
	if touch and touch.move_finger >= 0:
		movement = touch.movement
	elif get_window().has_focus():
		movement = Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if _driving:
		if ignition.is_stopped():
			var previous := car.global_position
			var full_speed := _full_speed()
			car.drive(movement, _map_bounds, delta, full_speed)
			if car.is_in_group(&"motorcycles"):
				var speed := clampf(car.global_position.distance_to(previous) / (car.drive_speed * delta), 0.0, 1.0)
				var throttle := movement.dot(Vector2.from_angle(car.heading * TAU / 8.0))
				motorcycle_audio.update_mix(speed, maxf(0.0, throttle) * (1.0 if full_speed else car.cruise_speed_ratio), delta)
			elif car.combustion_engine:
				engine_audio.update_mix(car.speed_ratio, delta)
			elif car.is_in_group(&"pedal_cycles"):
				# Only travel in the requested direction counts as pedaling.
				var progress := (car.global_position - previous).dot(movement.normalized())
				pedal_audio.set_cadence(progress / (delta * car.drive_speed))
		player.global_position = car.global_position
		return
	if _seated:
		if movement.is_zero_approx():
			return
		_stand_up()
	_update_interaction_hint(_nearest_vehicle())
	if movement.is_zero_approx():
		player.advance_walk(0.0)
		return

	var running := _full_speed()
	var speed := walk_speed * run_speed_multiplier if running else walk_speed
	var previous := player.global_position
	var target := (previous + movement * speed * delta).clamp(_player_bounds.position, _player_bounds.end)
	player.velocity = (target - previous) / delta
	player.move_and_slide()
	if not _aim_held():
		_face_direction(movement)
	player.advance_walk(player.global_position.distance_to(previous), running)


func _update_interaction_hint(near_car: DrivableVehicle) -> void:
	vehicle_hint.visible = near_car != null or _nearest_seat() != null
	_set_hint("上车" if near_car else "坐下")


func _set_hint(action: String, prefix := "") -> void:
	interaction_text = (prefix + action).strip_edges()
	vehicle_hint.text = prefix + "E " + action


func _nearest_vehicle() -> DrivableVehicle:
	var nearest: DrivableVehicle
	var best_distance := INF
	for vehicle: DrivableVehicle in get_tree().get_nodes_in_group(&"drivable_vehicles"):
		var distance := vehicle.door_distance(player.global_position)
		if distance <= DrivableVehicle.BOARDING_DISTANCE and distance < best_distance:
			best_distance = distance
			nearest = vehicle
	return nearest


func _nearest_seat() -> Marker2D:
	var nearest: Marker2D
	var best_distance := 15.0 * 15.0
	for seat: Marker2D in get_tree().get_nodes_in_group(&"planter_seats"):
		var offset := player.global_position - seat.global_position
		var distance := offset.length_squared()
		if distance >= best_distance or offset.dot(seat.global_transform.x) < -2.0:
			continue
		if not player.test_move(player.global_transform, -offset):
			nearest = seat
			best_distance = distance
	return nearest


func _sit_down(seat: Marker2D) -> void:
	if _reload:
		_end_reload()
	if _recoil:
		_recoil.kill()
	_pullback = 0.0
	if _equipped == SHOTGUN:
		_stow_shotgun()
	muzzle.clear_flash()
	sidearm.hide()
	player.rest_hand(CharacterRig.Hand.LEFT)
	player.rest_hand(CharacterRig.Hand.RIGHT)
	_set_aim_cursor(false)
	player.velocity = Vector2.ZERO
	player.global_position = seat.global_position
	_face_direction(seat.global_transform.x)
	_standing_z = player.z_index
	if player.facing != CharacterRig.Facing.FRONT:
		player.z_index += 1
	player.set_seated(true)
	_seated = true
	_set_hint("起身")
	vehicle_hint.show()


func _stand_up() -> void:
	player.set_seated(false)
	player.z_index = _standing_z
	_seated = false
	if _equipped == SHOTGUN:
		_resume_shotgun()


func _toggle_vehicle() -> bool:
	if _driving:
		var exit := car.exit_position(player, _player_bounds)
		if not exit.is_finite():
			return true
		_leave_vehicle(exit)
		return true
	var selected := _nearest_vehicle()
	if not selected:
		return false
	_board_vehicle(selected)
	return true


func _leave_vehicle(exit: Vector2) -> void:
	car.npc_damaged.disconnect(_on_vehicle_damage)
	car.park()
	pedal_audio.set_cadence(0.0)
	ignition.stop()
	engine_start.stop()
	engine_audio.stop()
	motorcycle_audio.stop()
	door_close.stop()
	if car.enclosed_doors:
		door_open.play()
	player.global_position = exit
	player.set_collision_layer_value(2, true)
	player.show()
	ammo_label.visible = _capacity.has(_equipped)
	if _equipped == SHOTGUN:
		_resume_shotgun()
	_set_hint("上车")
	_driving = false
	camera.set_driving(false)
	car.show_driver(false)
	vehicle_hint.show()


func _board_vehicle(selected: DrivableVehicle, running_engine := false) -> void:
	_reset_aim_threat()
	car = selected
	car.npc_damaged.connect(_on_vehicle_damage)
	if _reload:
		_end_reload()
	if _equipped == SHOTGUN:
		_stow_shotgun()
	if _recoil:
		_recoil.kill()
	_pullback = 0.0
	muzzle.clear_flash()
	sidearm.hide()
	player.rest_hand(CharacterRig.Hand.RIGHT)
	player.rest_hand(CharacterRig.Hand.LEFT)
	player.advance_walk(0.0)
	_set_aim_cursor(false)
	player.hide()
	player.set_collision_layer_value(2, false)
	player.global_position = car.global_position
	ammo_label.hide()
	door_open.stop()
	if car.enclosed_doors:
		door_close.play()
	if car.combustion_engine:
		if running_engine:
			_start_vehicle_engine()
		else:
			ignition.start()
			if not car.is_in_group(&"motorcycles"):
				engine_start.play()
	_set_hint("下车")
	if car.has_method("driving_hint"):
		vehicle_hint.text = car.driving_hint()
	_driving = true
	camera.set_driving(true)
	car.show_driver(true)
	vehicle_hint.show()


func _start_vehicle_engine() -> void:
	if car.is_in_group(&"motorcycles"):
		motorcycle_audio.start()
	else:
		engine_audio.start()


func _full_speed() -> bool:
	if touch and touch.move_finger >= 0:
		return touch.movement.length() >= 0.89
	return Input.is_action_pressed("sprint")


func _aim_target() -> Vector2:
	if touch and not touch.aim_direction.is_zero_approx():
		var canvas := player.get_canvas_transform()
		var center := canvas * player.to_global(player.aim_center)
		return canvas.affine_inverse() * (center + touch.aim_direction * 84.0)
	return player.get_global_mouse_position()


func _aim_held() -> bool:
	if touch and not touch.aim_direction.is_zero_approx():
		return true
	return Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and get_window().has_focus()


func _report_attack(victims: Array, severity: int) -> void:
	for npc: NpcCombat in victims:
		if npc.rig is PoliceOfficer:
			severity = 3
			break
	if severity > 0:
		crime_committed.emit(severity, victims)


func _on_vehicle_damage(npc: NpcCombat) -> void:
	_report_attack([npc], 2 if npc.health == 0 else 0)


func _reset_aim_threat() -> void:
	_notice_in = 0.0
	_aimed_npc_id = 0
	_aimed_seconds = 0.0


func _observe_aim(target: Vector2, delta: float) -> void:
	_aimed_seconds += delta
	_notice_in -= delta
	if _notice_in > 0:
		return
	_notice_in = 0.1
	var aimed := GunContact.observe(player, target)
	var id := aimed.get_instance_id() if aimed else 0
	if id != _aimed_npc_id or not aimed:
		_aimed_npc_id = id
		_aimed_seconds = 0.0
	elif _aimed_seconds >= AIM_THREAT_SECONDS:
		crime_committed.emit(1, [aimed])
		_aimed_seconds = 0.0


func _set_aim_cursor(active: bool) -> void:
	if active:
		aim_cursor.global_position = aim_cursor.get_canvas_transform().affine_inverse() * (player.get_canvas_transform() * _aim_target())
		aim_cursor.scale = Vector2.ONE if touch and touch.aim_finger >= 0 else Vector2(2, 2) / get_viewport().get_stretch_transform().get_scale()
	if active == aim_cursor.visible:
		return
	aim_cursor.visible = active
	if not active:
		aim_cursor.clear_hit_result()
	Input.mouse_mode = Input.MOUSE_MODE_HIDDEN if active else Input.MOUSE_MODE_VISIBLE


func _exit_tree() -> void:
	_set_aim_cursor(false)


func _face_direction(direction: Vector2) -> void:
	if direction.is_zero_approx():
		return
	# Equal diagonal components use the side profile.
	var facing: CharacterRig.Facing
	if absf(direction.x) >= absf(direction.y):
		facing = CharacterRig.Facing.LEFT if direction.x < 0 else CharacterRig.Facing.RIGHT
	else:
		facing = CharacterRig.Facing.BACK if direction.y < 0 else CharacterRig.Facing.FRONT
	if player.facing != facing:
		player.facing = facing


func _process(delta: float) -> void:
	var pump_before := _shot_cooldown[SHOTGUN]
	for weapon: Texture2D in _shot_cooldown:
		if weapon == SHOTGUN and (_driving or _seated or _equipped != SHOTGUN):
			continue
		_shot_cooldown[weapon] = maxf(0.0, _shot_cooldown[weapon] - delta)
	if _driving or _seated or actions.current != ActionPoses.Action.IDLE:
		return
	var aiming := _aim_held()
	_set_aim_cursor(aiming)
	if _equipped == SHOTGUN and pump_before > 0.0:
		_update_pump()
		if aiming:
			aim_at(_aim_target())
		else:
			if player.facing != _pump_facing:
				_pump_direction = [Vector2.DOWN, Vector2.UP, Vector2.RIGHT, Vector2.LEFT][player.facing]
			aim_at(player.to_global(player.aim_center + _pump_direction * 100.0))
		var remaining := _shot_cooldown[SHOTGUN]
		var eject_at := PUMP_CYCLE - PUMP_REAR_STOP
		if pump_before > eject_at and remaining <= eject_at:
			var shell := SpentShell.new()
			shell.z_index = player.z_index
			$Objects.add_child(shell)
			shell.eject(sidearm.to_global(EJECTION_PORT), sidearm.global_transform.x.normalized())
		if remaining > 0.0:
			return
	if _capacity.has(_equipped) and (_rounds[_equipped] == 0 or _reload_after_pump) and _shot_cooldown[_equipped] == 0.0:
		_start_reload()
	if _reload:
		return
	if aiming:
		var target := _aim_target()
		aim_at(target)
		if (_equipped == UZI or RIFLE_ART.has(_equipped)) and (Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) or (touch and touch.firing)):
			_try_fire(target)
	elif sidearm.visible:
		if _recoil:
			_recoil.kill()
		_pullback = 0.0
		muzzle.clear_flash()
		sidearm.hide()
		player.rest_hand(CharacterRig.Hand.RIGHT)
		if _two_handed():
			player.rest_hand(CharacterRig.Hand.LEFT)


func aim_at(target: Vector2) -> void:
	var direction := player.to_local(target) - player.aim_center
	_face_direction(direction)
	sidearm.show()
	# Keep the grip below the barrel when aiming across the body.
	if not direction.is_zero_approx():
		sidearm.scale.y = -1.0 if direction.x < 0 else 1.0
	if _two_handed():
		var forward := direction.normalized()
		if forward.is_zero_approx():
			forward = Vector2.RIGHT.rotated(player.grip(CharacterRig.Hand.RIGHT).rotation)
		var shoulder := player.aim_center + Vector2(-16.0 * forward.y, 0)
		var rear := shoulder + forward * (12.0 - _pullback)
		var behind := player.facing == CharacterRig.Facing.BACK
		player.pose_hand(CharacterRig.Hand.RIGHT, rear.round(), forward.angle(), behind)
		var contact: Vector2
		if _equipped == SHOTGUN:
			contact = pump.position
			_pump_direction = forward
			_pump_facing = player.facing
		else:
			var art: Dictionary = RIFLE_ART[_equipped]
			contact = art.forend - art.grip
		var support := player.to_local(sidearm.to_global(contact))
		player.pose_hand(CharacterRig.Hand.LEFT, support.round(), 0.0, behind)
	else:
		player.aim_hand_at(CharacterRig.Hand.RIGHT, target, _pullback)


func _update_ammo() -> void:
	if _capacity.has(_equipped):
		ammo_label.text = "%d / %d" % [_rounds[_equipped], _capacity[_equipped]]


func _start_reload() -> void:
	if not _capacity.has(_equipped) or _rounds[_equipped] == _capacity[_equipped] or _reload:
		return
	if _equipped == SHOTGUN and _shot_cooldown[SHOTGUN] > 0.0:
		_reload_after_pump = true
		return
	_reload_after_pump = false
	if _recoil:
		_recoil.kill()
	_pullback = 0.0
	muzzle.clear_flash()
	if MAGAZINE_ART.has(_equipped):
		_start_magazine_reload()
		return
	if _equipped == SHOTGUN:
		_start_shotgun_reload()
		return
	_capture_reload_pose()
	if not sidearm.visible:
		var facing_left := player.facing == CharacterRig.Facing.LEFT
		sidearm.scale.y = -1.0 if facing_left else 1.0
		_start_angle = PI if facing_left else 0.0
	sidearm.show()
	_pose_reload(0.0)
	_reload_sound = revolver_reload
	_reload_sound.play()
	_reload = create_tween()
	_reload.tween_method(_pose_reload, 0.0, 1.0, RELOAD_DURATION)
	_reload.tween_callback(_finish_reload)


func _capture_reload_pose() -> void:
	_right_start = player.hands[CharacterRig.Hand.RIGHT].position
	_left_start = player.hands[CharacterRig.Hand.LEFT].position
	_start_angle = player.grip(CharacterRig.Hand.RIGHT).rotation


func _pose_reload(t: float) -> void:
	var behind := false
	if _aim_held():
		aim_at(_aim_target())
		player.rest_hand(CharacterRig.Hand.LEFT)
		_capture_reload_pose()
		behind = player.hands[CharacterRig.Hand.RIGHT].show_behind_parent
	# Both hands meet once, then return to their starting pose.
	var reach := 0.5 - 0.5 * cos(TAU * t)
	var tuck := _right_start.lerp(player.aim_center, 0.35) + Vector2(0, 4)
	var support := tuck + Vector2(6, 0).rotated(_start_angle)
	player.pose_hand(CharacterRig.Hand.RIGHT, _right_start.lerp(tuck, reach).round(), _start_angle, behind)
	player.pose_hand(CharacterRig.Hand.LEFT, _left_start.lerp(support, reach).round(), 0.0, behind)


func _prepare_reload_hold() -> void:
	if not sidearm.visible:
		var forward: Vector2 = [Vector2.DOWN, Vector2.UP, Vector2.RIGHT, Vector2.LEFT][player.facing]
		aim_at(player.to_global(player.aim_center + forward * 100.0))
	_capture_reload_pose()


func _start_shotgun_reload() -> void:
	_prepare_reload_hold()
	_reload_sound = shotgun_shell
	_reload = create_tween()
	_reload.tween_method(_pose_shotgun_roll, 0.0, 1.0, 0.23)
	for shell_index in range(_capacity[SHOTGUN] - _rounds[SHOTGUN]):
		_reload.tween_method(_pose_shell_insert, 0.0, SHELL_TIME, SHELL_TIME)
		_reload.parallel().tween_callback(shotgun_shell.play).set_delay(SHELL_SEAT - SHELL_CLICK)
		_reload.parallel().tween_callback(_seat_shell).set_delay(SHELL_SEAT)
	_reload.tween_method(_pose_shotgun_roll, 1.0, 0.0, 0.20)
	_reload.tween_callback(_end_reload)


# Bring the receiver across the body so its underside reads at the gameplay scale.
func _pose_reload_hold(roll: float, incline: float) -> void:
	if _aim_held():
		aim_at(_aim_target())
		if not _two_handed():
			player.rest_hand(CharacterRig.Hand.LEFT)
		_capture_reload_pose()
	var leftward := cos(_start_angle) < -0.05
	match player.facing:
		CharacterRig.Facing.LEFT: leftward = true
		CharacterRig.Facing.RIGHT: leftward = false
	var mirror := -1.0 if leftward else 1.0
	var behind := player.facing == CharacterRig.Facing.BACK
	var chest := Vector2(mirror * (24.0 if behind else 11.0), -27)
	var angle := -incline if not leftward else -PI + incline
	sidearm.scale.y = mirror
	player.pose_hand(CharacterRig.Hand.RIGHT, _right_start.lerp(chest, roll).round(),
			lerp_angle(_start_angle, angle, roll), behind)


func _pose_loading_hold(roll: float) -> void:
	_pose_reload_hold(roll, 0.38)
	loading_gate.visible = roll > 0.12
	loading_gate.frame = roundi(3.0 * roll)
	pump.position = PUMP_REST + Vector2(0, -roundf(2 * roll))


func _reload_pocket() -> Vector2:
	var x := 22.0 if player.facing == CharacterRig.Facing.BACK else 7.0
	return Vector2(x * sidearm.scale.y, -13)


func _pose_shotgun_roll(progress: float) -> void:
	var roll := smoothstep(0.0, 1.0, progress)
	_pose_loading_hold(roll)
	live_shell.hide()
	player.pose_hand(CharacterRig.Hand.LEFT, _left_start.lerp(_reload_pocket(), roll).round(),
			player.grip(CharacterRig.Hand.RIGHT).rotation, player.facing == CharacterRig.Facing.BACK)


func _pose_shell_insert(t: float) -> void:
	_pose_loading_hold(1.0)
	var pocket := _reload_pocket()
	# Fingertips carry the exposed round, then advance as the port masks its nose.
	var mouth := Vector2(14, -4)
	var lined_up := player.to_local(sidearm.to_global(mouth - Vector2(14, 0)))
	var seated := player.to_local(sidearm.to_global(mouth - Vector2(3, 0)))
	var push := smoothstep(0.30, SHELL_SEAT, t)
	var palm := pocket.lerp(lined_up, smoothstep(0.04, 0.30, t)).lerp(seated, push)
	palm = palm.lerp(pocket, smoothstep(SHELL_SEAT + 0.04, SHELL_TIME, t))
	var angle := player.grip(CharacterRig.Hand.RIGHT).rotation
	player.pose_hand(CharacterRig.Hand.LEFT, palm.round(), angle, player.facing == CharacterRig.Facing.BACK)
	var exposed := roundi(live_shell.texture.get_width() * (1.0 - push))
	live_shell.visible = t >= 0.04 and exposed > 0
	live_shell.scale.y = sidearm.scale.y
	live_shell.position = Vector2(3, -2 * sidearm.scale.y)
	live_shell.region_rect = Rect2(0, 0, exposed, live_shell.texture.get_height())


func _start_magazine_reload() -> void:
	_prepare_reload_hold()
	var rifle := RIFLE_ART.has(_equipped)
	reload_magazine.texture = MAGAZINE_ART[_equipped].mag
	match _equipped:
		AK47: _reload_sound = ak47_reload
		CARBINE: _reload_sound = carbine_reload
		_: _reload_sound = uzi_reload
	var duration := RELOAD_DURATION if rifle else UZI_RELOAD_DURATION
	var seat := CARBINE_SEAT if rifle else UZI_SEAT
	_reload_sound.play()
	_reload = create_tween()
	_reload.tween_method(_pose_magazine_reload, 0.0, duration, duration)
	_reload.parallel().tween_callback(_fill_magazine).set_delay(seat)
	_reload.tween_callback(_end_reload)


func _pose_magazine_reload(t: float) -> void:
	var rifle := RIFLE_ART.has(_equipped)
	var art: Dictionary = MAGAZINE_ART[_equipped]
	var release := 0.125 if rifle else 0.155
	var seat := CARBINE_SEAT if rifle else UZI_SEAT
	var duration := RELOAD_DURATION if rifle else UZI_RELOAD_DURATION
	var lift := smoothstep(0.0, release, t) - smoothstep(seat + 0.06, duration, t)
	_pose_reload_hold(lift, art.incline)

	# Magazine top and finger contact are in the gun's and magazine's local pixels.
	var socket: Vector2 = art.socket
	var grab: Vector2 = art.grab
	var depth: int = art.depth
	var home := player.to_local(sidearm.to_global(socket + grab))
	var low := player.to_local(sidearm.to_global(socket + grab + art.travel))
	var pocket := _reload_pocket()
	var phase := clampf((t - release) / (seat - release), 0.0, 1.0)
	var pull := smoothstep(0.0, 0.24, phase)
	var push := smoothstep(0.80, 1.0, phase)
	var palm := home.lerp(low, pull).lerp(pocket, smoothstep(0.24, 0.46, phase))
	palm = palm.lerp(low, smoothstep(0.54, 0.80, phase)).lerp(home, push)
	var angle := player.grip(CharacterRig.Hand.RIGHT).rotation
	var tilt := (smoothstep(0.22, 0.45, phase) - smoothstep(0.55, 0.80, phase)) * sidearm.scale.y
	player.pose_hand(CharacterRig.Hand.LEFT, _left_start.lerp(palm, lift).round(),
			angle + tilt * 0.40, player.facing == CharacterRig.Facing.BACK)

	var detached := t >= release and t < seat
	sidearm.texture = art.empty if detached else _equipped
	reload_magazine.visible = detached and (phase < 0.46 or phase >= 0.54)
	if reload_magazine.visible:
		# Reveal the hidden top on extraction, then mask it again during insertion.
		var hidden_rows := roundi(depth * (1.0 - pull + push))
		var size := reload_magazine.texture.get_size()
		reload_magazine.scale.y = sidearm.scale.y
		reload_magazine.position = Vector2(-grab.x, (hidden_rows - grab.y) * sidearm.scale.y)
		reload_magazine.region_rect = Rect2(0, hidden_rows, size.x, size.y - hidden_rows)


func _fill_magazine() -> void:
	_rounds[_equipped] = _capacity[_equipped]
	_update_ammo()


func _seat_shell() -> void:
	_rounds[SHOTGUN] += 1
	_update_ammo()


func _finish_reload() -> void:
	_fill_magazine()
	_end_reload()


func _end_reload() -> void:
	if MAGAZINE_ART.has(_equipped):
		reload_magazine.hide()
		sidearm.texture = _equipped
	if _equipped == SHOTGUN:
		live_shell.hide()
		loading_gate.hide()
		pump.position = PUMP_REST
	_reload_sound.stop()
	_reload.kill()
	_reload = null
	player.rest_hand(CharacterRig.Hand.LEFT)
	player.rest_hand(CharacterRig.Hand.RIGHT)
	if _aim_held():
		aim_at(_aim_target())
	else:
		sidearm.hide()


func _strike_npc(punch: int) -> void:
	var closest: NpcCombat
	var best := INF
	var residents := GunContact.residents(player)
	for npc in residents:
		if npc.fallen():
			continue
		var distance := MeleeContact.distance_to_target(player, npc.rig)
		if distance < best:
			best = distance
			closest = npc
	if closest:
		closest.take_hit(player, MeleeContact.DAMAGE[punch])
		_alert_melee_witnesses(residents, closest)
		_report_attack([closest], 1)


func _alert_melee_witnesses(residents: Array[NpcCombat], victim: NpcCombat) -> void:
	var witnesses: Array[NpcCombat] = []
	var helper: NpcCombat
	var nearest := INF
	for npc in residents:
		if npc == victim or not npc.can_witness_melee(player):
			continue
		witnesses.append(npc)
		# A continuing combo only renews an existing witness's attention.
		var distance := npc.rig.global_position.distance_squared_to(player.global_position)
		if npc.behavior != NpcCombat.Behavior.WATCHING and distance < nearest:
			nearest = distance
			helper = npc
	if helper and randf() >= melee_help_chance:
		helper = null
	for npc in witnesses:
		npc.notice_melee(player, npc == helper)


func play_player_hit() -> void:
	if not _driving and not _seated:
		player.flash_on_hit()
		_play_action(ActionPoses.Action.HIT)


func _play_action(action: ActionPoses.Action) -> void:
	if _reload:
		_end_reload()
	if _recoil:
		_recoil.kill()
	_pullback = 0.0
	muzzle.clear_flash()
	sidearm.hide()
	_set_aim_cursor(false)
	player.velocity = Vector2.ZERO
	actions.play(action)


func _unhandled_input(event: InputEvent) -> void:
	if OS.is_debug_build() and event.is_action_pressed("preview_player_hit"):
		play_player_hit()
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("melee_attack") and not (_driving or _seated or _reload):
		if actions.current == ActionPoses.Action.MELEE:
			actions.queue_punch()
		elif actions.current == ActionPoses.Action.IDLE:
			_play_action(ActionPoses.Action.MELEE)
		get_viewport().set_input_as_handled()
		return
	if actions.current != ActionPoses.Action.IDLE:
		return
	if event.is_action_pressed("interact_vehicle"):
		if _seated:
			_stand_up()
		elif not _toggle_vehicle():
			var seat := _nearest_seat()
			if seat:
				_sit_down(seat)
		get_viewport().set_input_as_handled()
		return
	if _driving or _seated:
		return
	if event.is_action_pressed("reload_revolver") and _capacity.has(_equipped):
		_start_reload()
		get_viewport().set_input_as_handled()
		return
	var selection: Texture2D
	if event.is_action_pressed("equip_pistol"):
		selection = PISTOL
	elif event.is_action_pressed("equip_revolver"):
		selection = REVOLVER
	elif event.is_action_pressed("equip_uzi"):
		selection = UZI
	elif event.is_action_pressed("equip_carbine"):
		selection = CARBINE
	elif event.is_action_pressed("equip_shotgun"):
		selection = SHOTGUN
	elif event.is_action_pressed("equip_ak47"):
		selection = AK47
	if selection:
		_equip(selection)
		if sidearm.visible:
			aim_at(_aim_target())
		get_viewport().set_input_as_handled()
		return
	var click := event as InputEventMouseButton
	if click == null or not get_window().has_focus():
		return
	if click.button_index != MOUSE_BUTTON_LEFT or not click.pressed:
		return
	if not (click.button_mask & MOUSE_BUTTON_MASK_RIGHT):
		return

	get_viewport().set_input_as_handled()
	_try_fire(get_canvas_transform().affine_inverse() * click.position)


func _try_fire(target: Vector2) -> void:
	if _equipped == SHOTGUN and _reload and _rounds[SHOTGUN] > 0:
		_end_reload()
	if _capacity.has(_equipped):
		if _reload or _shot_cooldown[_equipped] > 0.0 or _rounds[_equipped] == 0:
			return
		_rounds[_equipped] -= 1
		_shot_cooldown[_equipped] = SHOT_INTERVALS[_equipped]
		if _equipped == PISTOL and _rounds[PISTOL] == 0:
			# Let the last flash finish before an empty magazine triggers the reload.
			_shot_cooldown[PISTOL] = MuzzleFlash.END_TIME
		_update_ammo()

	aim_at(target)
	var origin := muzzle.global_position
	var forward := muzzle.global_transform.x.normalized()
	var to_cursor := target - origin
	var direction := to_cursor.normalized() if to_cursor.dot(forward) > 0.0 else forward

	var active := GunContact.residents(player)
	gunshot_fired.emit(player.global_position)
	var hits: Dictionary[NpcCombat,int] = {}
	var angles: Array = PELLET_ANGLES if _equipped == SHOTGUN else [0.0]
	for angle: float in angles:
		var ray := direction.rotated(angle)
		# Include the reach of the raised gun so a close target or wall
		# between the player and the muzzle also stops the shot.
		var reach := maxf(0,(origin-player.to_global(player.aim_center)).dot(ray))
		var start := origin-ray*reach
		var limit := GunContact.clear_length(player,start,ray,_streak_length(origin,ray)+reach)
		var hit := GunContact.trace(active,start,ray,limit)
		if hit.npc:
			hits[hit.npc] = hits.get(hit.npc,0)+int(SHOT_DAMAGE[_equipped])
		if hit.distance > reach:
			_add_streak(origin,ray,hit.distance-reach)
	for npc in active:
		if not hits.has(npc) and npc.rig.global_position.distance_to(player.global_position) <= NpcCombat.SHOT_RADIUS:
			npc.hear_shot(player)
	var knocked_out := false
	var killed := false
	for npc in hits:
		var before := npc.behavior
		npc.take_hit(player, hits[npc], true)
		if npc.behavior != before:
			knocked_out = knocked_out or npc.behavior == NpcCombat.Behavior.DOWN
			killed = killed or npc.behavior == NpcCombat.Behavior.DEAD
	if not hits.is_empty():
		_report_attack(hits.keys(), 2 if killed else 1)
	if killed or knocked_out:
		aim_cursor.show_hit_result(killed)
	muzzle.flash(2.0 if _equipped == UZI else 1.0)
	if _equipped == SHOTGUN:
		shotgun_shot.play()
		shotgun_cycle.play()
	elif _equipped == REVOLVER:
		revolver_shot.play()
	elif _equipped == CARBINE:
		carbine_shot.play()
	elif _equipped == AK47:
		ak47_shot.play()
	elif _equipped == UZI:
		uzi_shot.play()
	else:
		shot_sound.play()
	if _recoil:
		_recoil.kill()
	_recoil = create_tween()
	var kick := 3.0 if _equipped == UZI else RECOIL_PX
	if _equipped == SHOTGUN:
		kick = 9.0
	_recoil.tween_property(self, "_pullback", kick, 0.022)
	_recoil.tween_property(self, "_pullback", 0.0, 0.105).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _streak_length(origin: Vector2, direction: Vector2) -> float:
	# Leave the view even when the cursor is close or the muzzle starts offscreen.
	var canvas := get_canvas_transform()
	var view := get_viewport_rect()
	var far_corner_offset := (canvas * origin - view.get_center()).abs() + view.size * 0.5
	return far_corner_offset.length() / canvas.basis_xform(direction).length() + 1.0


func _add_streak(origin: Vector2, direction: Vector2, length: float) -> void:
	var streak := ShotStreak.new()
	streak.length_px = length
	shot_effects.add_child(streak)
	streak.global_transform = Transform2D(direction.angle(), origin)
