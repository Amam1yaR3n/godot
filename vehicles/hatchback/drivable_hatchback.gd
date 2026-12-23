@tool
class_name VehicleChassis
extends CharacterBody2D

# Clockwise from east in Godot screen coordinates.
const PropBreakage := preload("res://street_props/vehicle_breakage.gd")
const PropImpactSounds := preload("res://street_props/prop_impact_sounds.gd")
const NpcCombat := preload("res://characters/npc_combat.gd")
const VisibleDriver := preload("res://vehicles/visible_driver.gd")
const ACTIVE_TRAFFIC := &"active_traffic"
signal npc_damaged(npc: NpcCombat)
signal rider_thrown(launch: Vector2)
const VehicleCondition := preload("res://vehicles/damage/vehicle_condition.gd")
@onready var condition: VehicleCondition = $Condition
enum Upgrade { POWER, BRAKES, STEERING, ARMOR }
const UPGRADE_PRICE_PERCENT := [10, 6, 6, 8]
const SALE_FRACTION := 0.40
const COLLECTOR_BIKE_STOCK_PRICES: Dictionary[String, int] = {
	"ducati_superleggera_v4": 118_000,
	"kawasaki_ninja_h2_carbon": 96_000,
	"mv_agusta_superveloce_1000": 108_000,
	"bmw_r18_transcontinental": 82_000,
}
const MAX_UPGRADE_LEVEL := 3
const SPEED_PERCENT := 5
const ACCEL_PERCENT := 15
const BRAKE_PERCENT := 20
const STEERING_PERCENT := 20
var upgrade_levels := Vector4i.ZERO:
	set(value):
		var old_armor := upgrade_levels[Upgrade.ARMOR]
		upgrade_levels = value.clampi(0, MAX_UPGRADE_LEVEL)
		if is_instance_valid(condition) and old_armor != upgrade_levels[Upgrade.ARMOR]:
			condition.apply_armor(upgrade_levels[Upgrade.ARMOR])
var stored_garage := ""
var power := 1.0

signal hard_impact(direction: Vector2, strength: float)

const WALL_RESTITUTION := 0.28
const WALL_FRICTION := 0.28
const VEHICLE_COLLISION_MASS_EXPONENT := 1.4
const PARKING_IMPACT_SPEED := 40.0
const HARD_IMPACT_SPEED := 85.0
const RIDER_CRASH_SPEED := 110.0
const NPC_CYCLE_RESTITUTION := 0.65
const PLAYER_CYCLE_RESTITUTION := 0.32
const PLAYER_CYCLE_MAX_REBOUND := 64.0
const FULL_IMPACT_SPEED := 245.0
const CAR_CRASH: Array[AudioStream] = [
	preload("res://vehicles/sounds/crash_light.wav"),
	preload("res://vehicles/sounds/crash_medium.wav"),
	preload("res://vehicles/sounds/crash_heavy.wav"),
]
const REARM_DISTANCE := 40.0
const CONTACT_GRACE := 0.12
const BOARDING_DISTANCE := 21.0
const FULL_TANK_DISTANCE := 60000.0 # Map pixels travelled per tank.
const SECTOR := TAU / 8.0
const REVERSE_SPEED := 26.0
const GROUND_PROJECTION := Vector2(1.0, 0.6)
const REVERSAL_ANGLE := PI - SECTOR * 0.5
const TURN_MARGIN := PI / 90.0
# Lens positions in the eight painted frames, in clockwise order from east.
@export var left_lenses: Array[Vector2] = [Vector2(33, -17), Vector2(29, -2), Vector2(12, 8), Vector2(-15, 8),
	Vector2(-33, -4), Vector2(-30, -19), Vector2(-12, -31), Vector2(14, -28)]
@export var right_lenses: Array[Vector2] = [Vector2(33, -4), Vector2(14, 8), Vector2(-13, 8), Vector2(-30, -2),
	Vector2(-33, -17), Vector2(-15, -28), Vector2(12, -31), Vector2(29, -19)]
@export var door_offsets: Array[Vector2] = [Vector2(0, -21), Vector2(19, -16), Vector2(24, 3), Vector2(19, 16),
	Vector2(0, 19), Vector2(-19, 16), Vector2(-24, 3), Vector2(-19, -16)]

# Ground-plane outline in artwork pixels, with the nose pointing east.
@export var ground_outline: Array[Vector2] = [Vector2(-33, -12), Vector2(-29, -16), Vector2(29, -16), Vector2(33, -12),
	Vector2(33, 12), Vector2(29, 16), Vector2(-29, 16), Vector2(-33, 12)]

@export_enum("East", "Southeast", "South", "Southwest", "West", "Northwest", "North", "Northeast")
var heading := 2:
	set(value):
		heading = value
		_travel_angle = heading * SECTOR
		if is_node_ready():
			_apply_heading()

# Door pairs are mirrored around the cabin center measured along the wheelbase.
@export var combustion_engine := true
@export var enclosed_doors := true
@export var single_headlamp := false
@export var cabin_forward := 0.0
@export var wheel_radius := 6.0
@export var wheel_contact_offsets := PackedVector2Array()
@export var body_extents: Array[Vector2] = [Vector2(36, 23), Vector2(34, 35), Vector2(21, 33),
	Vector2(34, 35), Vector2(36, 23), Vector2(34, 35), Vector2(21, 33), Vector2(34, 35)]

@export_range(0.0, 0.5, 0.01) var lateral_settle_time := 0.0
## Relative to a passenger car. Zero estimates weight from the ground footprint.
@export_range(0.0, 10.0, 0.1) var impact_mass := 0.0
@export var drive_speed := 240.0:
	get:
		var limit := drive_speed * (1.0 + upgrade_levels[Upgrade.POWER] * SPEED_PERCENT * 0.01)
		return limit * 0.65 if power < 1.0 else limit
@export_range(0.1, 0.95, 0.05) var cruise_speed_ratio := 0.6
@export var acceleration := 352.0:
	get:
		return acceleration * (1.0 + upgrade_levels[Upgrade.POWER] * ACCEL_PERCENT * 0.01)
@export var deceleration := 280.0
@export var braking := 656.0:
	get:
		return braking * brake_multiplier()
@export var reversal_deceleration := 192.0:
	get:
		return reversal_deceleration * brake_multiplier()
@export var turn_deceleration := 160.0
@export_range(0.0, 1.0, 0.05) var u_turn_speed_ratio := 0.70
@export_range(45.0, 360.0, 5.0, "suffix:°/s") var turn_speed := 150.0:
	get:
		return turn_speed * (1.0 + steering_bonus())
## Clockwise steering response for vehicles with a side-mounted load.
@export_range(0.5, 1.5, 0.01) var right_turn_factor := 1.0

var _travel_angle: float
var _grip_time := 0.0
var _grip_duration := 0.0
var _spin := 0.0
var _wheel_offsets := PackedVector2Array()
var _boarding_radius_squared := 0.0
var _mass := 1.0
var _pre_impact_zoom_speed := -1.0
var _yaw_inertia := 1.0
var _sweep_hit := KinematicCollision2D.new()
# Relative centers at first impact. A rebound into the same surface settles quietly.
var _solid_contacts: Dictionary[int, Vector2] = {}
var _crash_expiry: Dictionary[int, int] = {}
var _skidding := false
var _pushed_bounds := Rect2()
var _last_drive_tick := -1
var _contact_clock := 0.0
var emergency_response := false
var player_driven := false
var fuel_fraction := 1.0
# NPC instance ID -> peak closing speed and contact expiry, including time airborne.
var _contacts := {}
var _wheel_distance := 0.0

var _player_rider_art := {}
@onready var mounted_rig := get_node_or_null("Sprite/DriverView/Driver") as CharacterRig
@onready var driver_view := get_node_or_null("Sprite/DriverView")
@onready var sprite: Sprite2D = $Sprite
@onready var left_headlight: PointLight2D = $LeftHeadlight
@onready var right_headlight: PointLight2D = $RightHeadlight

var speed_ratio: float:
	get:
		return clampf(velocity.length() / maxf(drive_speed, 0.001), 0.0, 1.0)


func upgrade_price(part: Upgrade, level: int) -> int:
	return maxi(1, roundi(condition.insured_value * UPGRADE_PRICE_PERCENT[part] * level * 0.01))


func modified_value() -> int:
	var value := condition.insured_value
	for part in UPGRADE_PRICE_PERCENT.size():
		for level in range(1, upgrade_levels[part] + 1):
			value += upgrade_price(part, level)
	return value


func sale_price() -> int:
	var value := modified_value()
	if COLLECTOR_BIKE_STOCK_PRICES.has(condition.model):
		var upgrades := value - condition.insured_value
		return COLLECTOR_BIKE_STOCK_PRICES[condition.model] + roundi(upgrades * SALE_FRACTION)
	return roundi(value * SALE_FRACTION)


func brake_multiplier() -> float:
	return 1.0 + upgrade_levels[Upgrade.BRAKES] * BRAKE_PERCENT * 0.01


func steering_bonus() -> float:
	return upgrade_levels[Upgrade.STEERING] * STEERING_PERCENT * 0.01


func zoom_speed() -> float:
	return _pre_impact_zoom_speed if _pre_impact_zoom_speed >= 0.0 else velocity.length()


# Ignore collision impulses for framing. Driver input can change the lens at
# the normal driving rate until road speed and framing speed agree again.
func _advance_zoom_speed(road_speed: float, requested_speed: float, speed_step: float) -> void:
	if _pre_impact_zoom_speed < 0.0:
		return
	var goal := clampf(requested_speed, minf(road_speed, _pre_impact_zoom_speed), maxf(road_speed, _pre_impact_zoom_speed))
	_pre_impact_zoom_speed = move_toward(_pre_impact_zoom_speed, goal, speed_step)
	if is_equal_approx(_pre_impact_zoom_speed, road_speed):
		_pre_impact_zoom_speed = -1.0


func _ready() -> void:
	_travel_angle = heading * SECTOR
	# Resolve the remaining motion ourselves after the first swept contact.
	max_slides = 1
	# Controllers run first; only unattended vehicles need a passive movement tick.
	process_physics_priority = 100
	set_physics_process(false)
	var box := Rect2(ground_outline[0], Vector2.ZERO)
	var radius_squared := 0.0
	for corner in ground_outline:
		box = box.expand(corner)
		radius_squared = maxf(radius_squared, corner.length_squared())
	_boarding_radius_squared = pow(sqrt(radius_squared) + BOARDING_DISTANCE, 2)
	if not wheel_contact_offsets.is_empty():
		_wheel_offsets = wheel_contact_offsets
	else:
		for axle: float in [-.62,.62]:
			for side: float in [-.74,.74]:
				_wheel_offsets.append(box.get_center()+box.size*.5*Vector2(axle,side))
	_mass = impact_mass if impact_mass > 0 else clampf(pow(box.get_area() / 2300.0, 1.5), 0.12, 6.0)
	_yaw_inertia = maxf(1.0, (box.size * GROUND_PROJECTION).length_squared() / 12.0)
	if not Engine.is_editor_hint():
		condition.configure(drive_speed, _mass)
		condition.apply_armor(upgrade_levels[Upgrade.ARMOR])
		condition.impaired.connect(_lose_power)
		condition.power_restored.connect(_restore_power)
		condition.destroyed.connect(_on_wrecked)
	set_collision_mask_value(3, true)
	_apply_heading()


func _align_engine_smoke() -> void:
	if not condition.smoke:
		return
	var nose := (left_lenses[heading] + right_lenses[heading]) * 0.5
	var reverse := (heading + 4) % 8
	var opposite := (left_lenses[reverse] + right_lenses[reverse]) * 0.5
	condition.align_smoke(nose, opposite, has_exposed_rider())


func _lose_power() -> void:
	power = 0.55
	_align_engine_smoke()


func _restore_power() -> void:
	power = 1.0


func _on_wrecked() -> void:
	park()
	set_process(false)
	set_physics_process(false)
	show_driver(false)
	left_headlight.hide()
	left_headlight.emission = null
	right_headlight.hide()
	$Sprite/Lenses.hide()
	var flames := get_node_or_null("Sprite/Flames") as CanvasItem
	if flames:
		flames.hide()
	var wind := get_node_or_null("FlightWind")
	if wind:
		wind.set_speed(0.0)


func has_exposed_rider() -> bool:
	return VehicleCondition.is_cycle(self) or is_in_group(&"saddle_vehicles")


func has_targetable_driver() -> bool:
	return condition.invulnerable or VehicleCondition.is_cycle(self)


func rider_ground_position() -> Vector2:
	var seat := driver_view as VisibleDriver
	if seat and seat.saddle != Vector3.ZERO:
		var ground := Vector2(seat.saddle.x, seat.saddle.y).rotated((heading - 2) * SECTOR)
		return to_global(ground * GROUND_PROJECTION)
	return to_global(_cabin_center())


func driver_aim_point() -> Vector2:
	if mounted_rig:
		if driver_view.has_method("aim_point"):
			return driver_view.aim_point()
		return mounted_rig.body.to_global(mounted_rig.aim_center)
	# Driver's seat in ground-plane pixels, projected at window height.
	var seat := Vector3(-6, cabin_forward, 24)
	if condition.model == "optimus_prime":
		seat = Vector3(-9, 29, 37)
	elif condition.model == "batmobile_1989":
		seat = Vector3(0, -10, 21)
	var ground := Vector2(seat.x, seat.y).rotated((heading - 2) * SECTOR)
	return to_global(ground * GROUND_PROJECTION + Vector2.UP * seat.z * 0.8)


func set_driver_look(look: Dictionary) -> void:
	if driver_view.has_method("set_resident"):
		driver_view.set_resident(look)
		return
	# Saddle mounts pose an ordinary character rig. Keep its player art for the next boarding.
	if look.is_empty():
		for key in _player_rider_art:
			mounted_rig.set(key, _player_rider_art[key])
		_player_rider_art.clear()
	else:
		if _player_rider_art.is_empty():
			for key in [&"walk_texture", &"front_texture", &"back_texture", &"side_texture", &"hand_texture",
					&"seated_texture", &"body_offset", &"front_hand_offset", &"side_hand_offset"]:
				_player_rider_art[key] = mounted_rig.get(key)
		preload("res://characters/crowd/wardrobe.gd").apply(mounted_rig, look)
		mounted_rig.seated_texture = null
	mounted_rig.refresh_artwork()
	driver_view.turn(heading)


func driver_fall_position(player: CharacterRig, bounds: Rect2, side: Vector2) -> Vector2:
	if enclosed_doors:
		var exit := exit_position(player, bounds, side)
		if exit.is_finite():
			return exit
	return global_position + side


func wheel_contacts() -> PackedVector2Array:
	var points := PackedVector2Array()
	for offset in _wheel_offsets:
		points.append(to_global(offset.rotated(heading*SECTOR)*GROUND_PROJECTION))
	return points


func footprint_at(direction: int) -> PackedVector2Array:
	var polygon := PackedVector2Array()
	for corner: Vector2 in ground_outline:
		polygon.append(corner.rotated(direction * SECTOR) * GROUND_PROJECTION)
	return polygon


func _apply_heading() -> void:
	sprite.frame_coords.y = heading
	if driver_view and driver_view.is_node_ready() and not Engine.is_editor_hint():
		driver_view.turn(heading)
	$Sprite/Lenses.frame = heading
	left_headlight.position = left_lenses[heading]
	right_headlight.position = right_lenses[heading]
	right_headlight.visible = not single_headlamp and not (not Engine.is_editor_hint() and condition.wrecked)
	var axis := (Vector2.from_angle(heading * SECTOR) * GROUND_PROJECTION).normalized()
	left_headlight.rotation = axis.angle()
	right_headlight.rotation = axis.angle()
	$Sprite/SunShadow.update_heading(heading)
	var polygon := footprint_at(heading)
	$Footprint.polygon = polygon
	if condition and not Engine.is_editor_hint():
		var height := clampf(body_extents[heading].y * 0.55, 9.0, 30.0)
		condition.update_hull(polygon, height)
		_align_engine_smoke()
	# Keep the body behind both painted apertures even on a high-bonnet vehicle.
	var nose := minf(axis.dot(left_headlight.position), axis.dot(right_headlight.position)) - 2.0
	var hull := PackedVector2Array()
	for corner in polygon:
		var point := corner * 0.83
		hull.append(point - axis * maxf(axis.dot(point) - nose, 0.0))
	$BodyOccluder.occluder.polygon = hull


func drive(movement: Vector2, bounds: Rect2, delta: float, full_speed := false) -> void:
	if condition.wrecked or delta <= 0.0:
		return
	_begin_contact_step(delta)
	var grip := _traction()
	if _grip_time > 0.0 and not is_zero_approx(_spin):
		_set_travel_angle(_travel_angle + _spin * delta)
	var steering := 0
	if movement.is_zero_approx():
		velocity = velocity.move_toward(Vector2.ZERO, deceleration * (grip if _skidding else 1.0) * delta)
		_advance_zoom_speed(velocity.length(), 0.0, deceleration * delta)
	elif _grip_time <= 0.0 and absf(angle_difference(_travel_angle, movement.angle())) >= REVERSAL_ANGLE:
		velocity = velocity.move_toward(Vector2.ZERO, reversal_deceleration * delta)
		_advance_zoom_speed(velocity.length(), 0.0, reversal_deceleration * delta)
		if velocity.is_zero_approx():
			# Face the requested direction at rest. Held input accelerates on the next tick.
			var target_angle := movement.angle()
			heading = posmod(roundi(target_angle / SECTOR), 8)
			_travel_angle = target_angle
	else:
		var before_turn := _travel_angle
		_steer_toward(movement.angle(), delta * grip)
		steering = int(signf(angle_difference(before_turn, _travel_angle)))
		var forward := Vector2.from_angle(_travel_angle)
		# Ease speed through ordinary corners as the nose lines up.
		var alignment := clampf(forward.dot(movement.normalized()), -1.0, 1.0)
		var corner_factor := lerpf(u_turn_speed_ratio, 1.0, (alignment + 1.0) * 0.5)
		var speed_limit := drive_speed if full_speed else drive_speed * cruise_speed_ratio
		var throttle_speed := speed_limit * movement.length()
		var target_speed := throttle_speed * corner_factor
		var speed := velocity.length()
		var rate := turn_deceleration if speed > target_speed else acceleration * power
		var next_speed := move_toward(speed, target_speed, rate * delta)
		# Releasing boost or easing the stick can still slow the car more quickly.
		if speed > throttle_speed:
			next_speed = minf(next_speed, move_toward(speed, throttle_speed, braking * delta))
		if lateral_settle_time > 0.0 and speed > drive_speed * 0.45:
			forward = velocity.normalized().slerp(forward, 1.0 - exp(-delta / lateral_settle_time))
		var target_velocity := forward * next_speed
		if _grip_time > 0.0:
			velocity = velocity.move_toward(target_velocity, acceleration * power * grip * delta)
		else:
			velocity = target_velocity
		var zoom_rate := braking if _pre_impact_zoom_speed > throttle_speed else rate
		_advance_zoom_speed(velocity.length(), target_speed, zoom_rate * delta)
	_advance_chassis(bounds, delta, steering)


## Straight reverse maneuver at walking speed, keeping the nose facing forward.
func back_up(bounds: Rect2, remaining: float, delta: float) -> void:
	if condition.wrecked:
		return
	_begin_contact_step(delta)
	var rear := -Vector2.from_angle(_travel_angle)
	var speed := minf(REVERSE_SPEED, minf(remaining / delta, maxf(0, velocity.dot(rear)) + acceleration * power * delta))
	velocity = rear * speed
	_advance_chassis(bounds, delta, 0)


func _advance_chassis(bounds: Rect2, delta: float, steering: int) -> void:
	if velocity.is_zero_approx():
		if driver_view and driver_view.visible:
			driver_view.roll(sprite.frame_coords.x)
		return

	# Keep the visible body inside the same map limits as the walking player.
	var extent := body_extents[heading]
	var next := global_position + velocity * delta
	var limited := next.clamp(bounds.position + extent, bounds.end - extent)
	velocity = (limited - global_position) / delta
	var start := global_position
	_move_with_impacts(delta, bounds, extent)
	var circumference := TAU * wheel_radius
	_wheel_distance = fposmod(_wheel_distance + global_position.distance_to(start), circumference)
	sprite.frame_coords.x = floori(_wheel_distance / circumference * sprite.hframes)
	if driver_view and driver_view.visible:
		driver_view.roll(sprite.frame_coords.x, steering)
	# A blocked axis sheds its speed while the other can still slide along the edge.
	if limited.x != next.x:
		velocity.x = 0.0
	if limited.y != next.y:
		velocity.y = 0.0


func _physics_process(delta: float) -> void:
	if _pushed_bounds.has_area() and _last_drive_tick != Engine.get_physics_frames():
		drive(Vector2.ZERO, _pushed_bounds, delta)
	if velocity.is_zero_approx() or not _pushed_bounds.has_area():
		_pushed_bounds = Rect2()
		set_physics_process(false)


func _begin_contact_step(delta: float) -> void:
	_mark_active()
	_last_drive_tick = Engine.get_physics_frames()
	if _spin != 0.0:
		_spin *= exp(-3.2 * delta)
	_grip_time = maxf(0.0, _grip_time - delta)
	_contact_clock += delta
	if _crash_expiry.is_empty() and _solid_contacts.is_empty() and _contacts.is_empty():
		return
	for id: int in _crash_expiry.keys():
		if _crash_expiry[id] < _last_drive_tick:
			_crash_expiry.erase(id)
	for id: int in _solid_contacts.keys():
		var body := instance_from_id(id) as Node2D if is_instance_id_valid(id) else null
		if not body or (global_position - body.global_position).distance_to(_solid_contacts[id]) > REARM_DISTANCE:
			_solid_contacts.erase(id)
	for id: int in _contacts.keys():
		if _contact_clock > _contacts[id].y:
			_contacts.erase(id)


func _traction() -> float:
	if _grip_time <= 0.0:
		return 1.0
	return lerpf(0.10, 1.0, smoothstep(0.0, 1.0, 1.0 - _grip_time / _grip_duration))


# Project the two touching faces onto the tangent. A flat bumper against a wide
# wall is loaded through its center, even if the solver reports an endpoint.
func _face_span(points: PackedVector2Array, pose: Transform2D, normal: Vector2, tangent: Vector2) -> Vector2:
	var front := -INF
	for point in points:
		front = maxf(front, (pose * point).dot(normal))
	var span := Vector2(INF, -INF)
	for point in points:
		var world := pose * point
		if world.dot(normal) >= front - 1.0:
			var along := world.dot(tangent)
			span = Vector2(minf(span.x, along), maxf(span.y, along))
	return span


func _impact_point(hit: KinematicCollision2D, foot: CollisionPolygon2D) -> Vector2:
	var normal := hit.get_normal()
	var tangent := normal.orthogonal()
	var collider := hit.get_collider_shape()
	var points := PackedVector2Array()
	if collider is CollisionPolygon2D:
		points = collider.polygon
	elif collider is CollisionShape2D and collider.shape is RectangleShape2D:
		var half_size: Vector2 = collider.shape.size * 0.5
		points = PackedVector2Array([-half_size, Vector2(half_size.x, -half_size.y),
				half_size, Vector2(-half_size.x, half_size.y)])
	var point := hit.get_position()
	if not points.is_empty():
		var own := _face_span(foot.polygon, foot.global_transform, -normal, tangent)
		var other := _face_span(points, collider.global_transform, normal, tangent)
		var low := maxf(own.x, other.x)
		var high := minf(own.y, other.y)
		if low <= high:
			point += tangent * ((low + high) * 0.5 - point.dot(tangent))
	return point


func _start_impact(body: Node2D, point: Vector2, kick: Vector2, closing: float, wall: bool) -> void:
	var id := body.get_instance_id()
	if _solid_contacts.has(id):
		return
	_solid_contacts[id] = global_position - body.global_position
	_skidding = wall
	var felt_speed := minf(closing, kick.length() * 1.8)
	var severity := smoothstep(PARKING_IMPACT_SPEED, FULL_IMPACT_SPEED, felt_speed)
	var duration := lerpf(0.10, 0.58, severity)
	_grip_time = maxf(_grip_time, duration)
	_grip_duration = _grip_time
	var lever := point - global_position
	_spin = clampf(_spin + lever.cross(kick) / _yaw_inertia, -4.2, 4.2)
	_emit_impact_kick(kick.normalized(), felt_speed)


func _emit_impact_kick(direction: Vector2, felt_speed: float) -> void:
	if felt_speed > HARD_IMPACT_SPEED:
		hard_impact.emit(direction, smoothstep(HARD_IMPACT_SPEED, FULL_IMPACT_SPEED, felt_speed))


func _mark_active() -> void:
	# Parked vehicles stay in the physics world. Only vehicles that have
	# driven or been pushed can approach someone on a straight road.
	if not is_in_group(ACTIVE_TRAFFIC) and is_in_group(&"drivable_vehicles"):
		add_to_group(ACTIVE_TRAFFIC)


func _receive_push(kick: Vector2, bounds: Rect2) -> void:
	_mark_active()
	_pre_impact_zoom_speed = zoom_speed()
	velocity += kick
	_pushed_bounds = bounds
	set_physics_process(true)


func _new_impact(body: Node2D, other: VehicleChassis) -> bool:
	var tick := Engine.get_physics_frames()
	var id := body.get_instance_id()
	var last: int = _crash_expiry.get(id, -1)
	var expiry := tick + ceili(CONTACT_GRACE * Engine.physics_ticks_per_second)
	_crash_expiry[id] = expiry
	if other:
		last = maxi(last, other._crash_expiry.get(get_instance_id(), -1))
		other._crash_expiry[get_instance_id()] = expiry
	return last < tick


func _play_impact(streams: Array[AudioStream], impact_speed: float, point: Vector2) -> void:
	if impact_speed < 12.0:
		return
	var sound := AudioStreamPlayer2D.new()
	sound.stream = streams[0]
	if impact_speed >= 165.0:
		sound.stream = streams[2]
	elif impact_speed >= 65.0:
		sound.stream = streams[1]
	sound.volume_db = lerpf(-18.0, 0.0, clampf(inverse_lerp(12.0, FULL_IMPACT_SPEED, impact_speed), 0.0, 1.0))
	sound.max_distance = 420.0
	sound.top_level = true
	add_child(sound)
	sound.global_position = point
	sound.finished.connect(sound.queue_free)
	sound.play()


func _resolve_impact(incoming: Vector2, hit: KinematicCollision2D, foot: CollisionPolygon2D, bounds: Rect2) -> Vector2:
	var normal := hit.get_normal()
	var collider := hit.get_collider() as Node2D
	var other := collider as VehicleChassis
	if not other and collider is PhysicsBody2D:
		other = collider.get_parent() as VehicleChassis # Articulated trailer.
	var relative := incoming
	if other:
		relative -= other.velocity
	var closing := -relative.dot(normal)
	if closing <= 0.0:
		return incoming
	_pre_impact_zoom_speed = zoom_speed()
	var breakable := not other and PropBreakage.reacts_to(collider)
	var partner_body := other if other else collider
	if _new_impact(partner_body, other):
		if other:
			var impact_speed := closing * sqrt(2.0 * _mass * other._mass / (_mass + other._mass))
			_play_impact(CAR_CRASH, impact_speed, hit.get_position())
		else:
			var streams := PropImpactSounds.for_contact(collider, hit)
			if not streams.is_empty():
				_play_impact(streams, closing * sqrt(_mass), hit.get_position())
			elif player_driven and is_in_group(&"motorcycles") and PropImpactSounds.is_wall(collider):
				_play_impact(CAR_CRASH, closing, hit.get_position())
		if closing >= 10.0:
			var player_caused := (player_driven and incoming.dot(normal) < 0.0) or (
					other != null and other.player_driven and other.velocity.dot(normal) > 0.0)
			var struck := partner_body.get_node_or_null("Condition") as VehicleCondition
			if struck:
				struck.take_impact(closing, player_caused)
			if not breakable:
				condition.take_impact(closing, player_caused)
			if condition.wrecked:
				return Vector2.ZERO
	# A wreck remains a solid road obstacle.
	if other and (other.condition.wrecked or not other.stored_garage.is_empty()):
		other = null
	var prop := collider as StaticBody2D
	if prop and breakable:
		var struck_shape := hit.get_collider_shape()
		var loss := PropBreakage.try_break(prop, incoming, closing, _mass, hit, _impact_point(hit, foot))
		if loss >= 0.0:
			var cleared_section: bool = (struck_shape is CollisionShape2D
					or struck_shape is CollisionPolygon2D) and struck_shape.disabled
			if loss > 0.0 and (prop.collision_layer == 0 or cleared_section):
				# The same break takes a smaller share of a heavier vehicle's normal speed.
				loss = minf(0.5 * closing, sqrt(closing * loss / _mass))
				_emit_impact_kick(normal, minf(closing, loss * 1.8))
			return incoming + normal * loss
	if closing <= PARKING_IMPACT_SPEED:
		return incoming + normal * closing
	var partner: Node2D = other if other else collider
	var continuing := _solid_contacts.has(partner.get_instance_id())
	if continuing and not other:
		return incoming.slide(normal)
	var point := _impact_point(hit, foot)
	var rebound := WALL_RESTITUTION * smoothstep(PARKING_IMPACT_SPEED, HARD_IMPACT_SPEED, closing)
	var bike: VehicleChassis
	if other:
		var lighter := self if _mass < other._mass else other
		var heavier := other if lighter == self else self
		if lighter.has_exposed_rider() and not heavier.has_exposed_rider() and heavier._mass >= lighter._mass * 1.4:
			bike = lighter
	var rider_crash := bike != null and not bike.condition.invulnerable and not continuing and closing >= RIDER_CRASH_SPEED
	if rider_crash:
		rebound = NPC_CYCLE_RESTITUTION if bike.driver_view and bike.driver_view.visible else 1.0
	var kick := normal * closing * (1.0 if continuing else 1.0 + rebound)
	if other:
		var push: Vector2
		if bike and bike.player_driven:
			# Absorb the closing speed on the vehicle moving into contact.
			# The player's cycle gets a short rebound even when hit from behind.
			var outward := normal if bike == self else -normal
			var cycle_velocity := incoming if bike == self else other.velocity
			var cycle_braking := clampf(-cycle_velocity.dot(outward), 0.0, closing)
			var bounce := 0.0 if continuing else minf(closing * PLAYER_CYCLE_RESTITUTION, PLAYER_CYCLE_MAX_REBOUND)
			var cycle_kick := outward * (cycle_braking + bounce)
			var heavy_kick := -outward * (closing - cycle_braking)
			kick = cycle_kick if bike == self else heavy_kick
			push = heavy_kick if bike == self else cycle_kick
		else:
			# Exaggerate the mass contrast while keeping the same relative rebound speed.
			var mass_ratio := pow(_mass / other._mass, VEHICLE_COLLISION_MASS_EXPONENT)
			kick /= 1.0 + mass_ratio
			push = -kick * mass_ratio
		other._receive_push(push, bounds)
		other._start_impact(self, point, push, closing, false)
	else:
		# A scrape loses some speed along the wall as well as its inward speed.
		kick -= incoming.slide(normal).limit_length(WALL_FRICTION * closing)
	_start_impact(partner, point, normal * kick.dot(normal), closing, not other)
	if rider_crash:
		# Both the striking and the struck cycle must coast once their controller leaves.
		bike._skidding = true
		bike._pushed_bounds = bounds
		bike.set_physics_process(true)
		var outward := normal if bike == self else -normal
		var side := outward.orthogonal()
		if (bike.global_position - point).dot(side) < 0.0:
			side = -side
		var launch := (outward + side * 0.9).normalized() * clampf(closing * 1.4, 180.0, 390.0)
		bike.rider_thrown.emit(launch)
	return incoming + kick


func _hit_npc(body: PhysicsBody2D, npc: NpcCombat, hit: KinematicCollision2D,
		incoming: Vector2, remainder: Vector2) -> float:
	var outward := -hit.get_normal()
	var closing := incoming.length() if npc.fallen() else maxf(0.0, incoming.dot(outward))
	var id := npc.get_instance_id()
	var previous: Vector2 = _contacts.get(id, Vector2.ZERO)
	if npc.fallen() and _contacts.has(id):
		_contacts[id] = Vector2(previous.x, maxf(previous.y, _contact_clock + CONTACT_GRACE))
		return 1.0
	var extra := maxf(0.0, closing - previous.x)
	var loss := 0.08 if npc.fallen() else 0.18
	var retained := 1.0 - loss * extra / maxf(incoming.length(), 0.001)
	var previous_health := npc.health
	var airborne := npc.vehicle_contact(body, incoming, outward, remainder * retained, previous.x)
	if npc.health < previous_health:
		npc_damaged.emit(npc)
	_contacts[id] = Vector2(maxf(previous.x, closing), _contact_clock + airborne + CONTACT_GRACE)
	if retained < 1.0:
		_pre_impact_zoom_speed = zoom_speed()
	return retained


func _move_with_impacts(delta: float, bounds: Rect2, extent: Vector2) -> void:
	var time_left := delta
	for iteration in 4:
		var end := (global_position + velocity * time_left).clamp(bounds.position + extent, bounds.end - extent)
		var motion := end - global_position
		if motion.is_zero_approx():
			return
		var contacts: Array[KinematicCollision2D] = []
		var obstacle := _probe(self, global_transform, motion, contacts, safe_margin)
		var ignored: Array[PhysicsBody2D] = []
		if not contacts.is_empty():
			var direction := motion.normalized()
			var length := motion.length()
			var distance := length
			if emergency_response:
				# A pedestrian can step into the swept hull after the driver's lookout.
				var gap := contacts[0].get_travel().dot(direction)
				move_and_collide(direction * clampf(gap - 1.0, 0, distance))
				velocity = Vector2.ZERO
				return
			for contact in contacts:
				var to_contact := clampf(length - contact.get_remainder().dot(direction), 0.0, length)
				if to_contact > distance:
					break
				var npc: NpcCombat = contact.get_collider().get_node("Combat")
				var remaining := distance - to_contact
				var retained := _hit_npc(self, npc, contact, velocity, direction * remaining)
				distance = to_contact + remaining * retained
				velocity *= retained
				add_collision_exception_with(npc.rig)
				ignored.append(npc.rig)
			motion = direction * distance
		var incoming := velocity
		var wall: KinematicCollision2D
		# A breakable contact needs its unconsumed motion before any automatic slide.
		var can_break := obstacle and PropBreakage.reacts_to(obstacle.get_collider())
		if iteration == 0 and not can_break:
			# Keep slide contacts and measured wheel/rider speed available to callers.
			# Distant traffic can accumulate two steps. move_and_slide integrates
			# one engine tick, so convert the entire swept motion to that tick.
			velocity = motion / get_physics_process_delta_time() if Engine.is_in_physics_frame() else motion / delta
			if move_and_slide():
				wall = get_slide_collision(0)
			velocity = incoming
		else:
			wall = move_and_collide(motion)
		for actor in ignored:
			remove_collision_exception_with(actor)
		if not wall:
			return
		time_left = minf(time_left, wall.get_remainder().length() / maxf(incoming.length(), 0.001))
		velocity = _resolve_impact(incoming, wall, $Footprint, bounds)
		# A struck car moves on its own physics step; do not hit it again in the remainder.
		var solid := wall.get_collider() as StaticBody2D
		if velocity.dot(wall.get_normal()) < 0.0 and (not solid or solid.collision_layer != 0):
			return


# Collect soft contacts in travel order, stopping at the first solid obstacle.
func _probe(body: PhysicsBody2D, from: Transform2D, motion: Vector2,
		contacts: Array[KinematicCollision2D], margin := 0.015) -> KinematicCollision2D:
	var hit := _sweep_hit
	var wall: KinematicCollision2D
	while body.test_move(from, motion, hit, margin, true):
		if hit == _sweep_hit:
			# The caller owns each reported contact through impact callbacks.
			_sweep_hit = KinematicCollision2D.new()
		var actor := hit.get_collider() as CharacterRig
		if not actor or not actor.get_node_or_null("Combat") is NpcCombat:
			wall = hit
			break
		contacts.append(hit)
		body.add_collision_exception_with(actor)
		hit = KinematicCollision2D.new()
	for contact in contacts:
		body.remove_collision_exception_with(contact.get_collider())
	return wall


func show_driver(occupied: bool) -> void:
	var beacon := get_node_or_null("Sprite/Beacon")
	if beacon:
		beacon.set_active(occupied, emergency_response)
	if driver_view:
		driver_view.visible = occupied
		if occupied:
			driver_view.turn(heading)
			driver_view.roll(sprite.frame_coords.x)


func park() -> void:
	if is_in_group(ACTIVE_TRAFFIC):
		remove_from_group(ACTIVE_TRAFFIC)
	_pre_impact_zoom_speed = -1.0
	_pushed_bounds = Rect2()
	_solid_contacts.clear()
	_crash_expiry.clear()
	_spin = 0.0
	_grip_time = 0.0
	_contacts.clear()
	velocity = Vector2.ZERO


func _steer_toward(target_angle: float, delta: float) -> void:
	var rate := turn_speed
	if angle_difference(_travel_angle, target_angle) > 0.0:
		rate *= right_turn_factor
	_set_travel_angle(rotate_toward(_travel_angle, target_angle, deg_to_rad(rate) * delta))


func _set_travel_angle(angle: float) -> void:
	if absf(angle_difference(heading * SECTOR, angle)) > SECTOR * 0.5 + TURN_MARGIN:
		var old_heading := heading
		var old_angle := _travel_angle
		heading = posmod(roundi(angle / SECTOR), 8)
		if _grip_time > 0.0 and test_move(global_transform, Vector2.ZERO, null, 0.015, true):
			heading = old_heading
			_travel_angle = old_angle
			return
	_travel_angle = angle


func door_offset() -> Vector2:
	return _cabin_center() + door_offsets[heading]


func _cabin_center() -> Vector2:
	return Vector2.from_angle(heading * SECTOR) * cabin_forward * Vector2(1.0, 0.6)


func door_distance(feet: Vector2) -> float:
	var door := door_offset()
	var local_feet := to_local(feet)
	var opposite := _cabin_center() - door_offsets[heading]
	return minf(local_feet.distance_to(door), local_feet.distance_to(opposite))


func boarding_distance_squared(feet: Vector2) -> float:
	var local_feet := to_local(feet)
	if local_feet.length_squared() > _boarding_radius_squared or condition.wrecked or has_meta(&"on_tow_duty"):
		return INF
	var outline: PackedVector2Array = $Footprint.polygon
	if Geometry2D.is_point_in_polygon(local_feet, outline):
		return 0.0
	var nearest := INF
	var previous := outline[-1]
	for corner in outline:
		var point := Geometry2D.get_closest_point_to_segment(local_feet, previous, corner)
		nearest = minf(nearest, local_feet.distance_squared_to(point))
		previous = corner
	return nearest if nearest <= BOARDING_DISTANCE * BOARDING_DISTANCE else INF


func can_board(feet: Vector2) -> bool:
	return is_finite(boarding_distance_squared(feet))


func exit_position(player: CharacterBody2D, walk_bounds: Rect2, preferred_side := Vector2.ZERO) -> Vector2:
	var door := door_offset()
	var doors := [door, _cabin_center() - door_offsets[heading]]
	if door_offsets[heading].dot(preferred_side) < 0:
		doors.reverse()
	for offset: Vector2 in doors:
		var pose := player.global_transform
		var point := to_global(offset + (offset - _cabin_center()).normalized() * 6.0)
		pose.origin = point.clamp(walk_bounds.position, walk_bounds.end)
		if not player.test_move(pose, Vector2.ZERO, null, 0.1, true):
			return pose.origin
	return Vector2.INF
