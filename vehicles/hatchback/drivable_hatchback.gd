@tool
extends CharacterBody2D

# Clockwise from east in Godot screen coordinates.
const NpcCombat := preload("res://characters/npc_combat.gd")
signal npc_damaged(npc: NpcCombat)
const WALL_RESTITUTION := 0.24
const WALL_FRICTION := 0.28
const GRIP_RECOVERY := 0.22
const REBOUND_RECOVERY := 0.12
const HARD_IMPACT_SPEED := 100.0
const HEAD_ON_ALIGNMENT := 0.8
const CONTACT_GRACE := 0.12
const BOARDING_DISTANCE := 21.0
const SECTOR := TAU / 8.0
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
@export var body_extents: Array[Vector2] = [Vector2(36, 23), Vector2(34, 35), Vector2(21, 33),
	Vector2(34, 35), Vector2(36, 23), Vector2(34, 35), Vector2(21, 33), Vector2(34, 35)]

@export_range(0.0, 0.5, 0.01) var lateral_settle_time := 0.0
@export var drive_speed := 240.0
@export_range(0.1, 0.95, 0.05) var cruise_speed_ratio := 0.6
@export var acceleration := 352.0
@export var deceleration := 280.0
@export var braking := 656.0
@export var reversal_deceleration := 192.0
@export var turn_deceleration := 160.0
@export_range(0.0, 1.0, 0.05) var u_turn_speed_ratio := 0.70
@export_range(45.0, 360.0, 5.0, "suffix:°/s") var turn_speed := 150.0
## Clockwise steering response for vehicles with a side-mounted load.
@export_range(0.5, 1.5, 0.01) var right_turn_factor := 1.0

var _travel_angle: float
var _grip_time := 0.0
var _rebound_normal := Vector2.ZERO
var _contact_clock := 0.0
var emergency_response := false
# NPC instance ID -> peak closing speed and contact expiry, including time airborne.
var _contacts := {}
var _wheel_distance := 0.0

@onready var driver_view := get_node_or_null("Sprite/DriverView")
@onready var sprite: Sprite2D = $Sprite
@onready var left_headlight: PointLight2D = $LeftHeadlight
@onready var right_headlight: PointLight2D = $RightHeadlight

var speed_ratio: float:
	get:
		return clampf(velocity.length() / maxf(drive_speed, 0.001), 0.0, 1.0)


func _ready() -> void:
	_travel_angle = heading * SECTOR
	# Resolve the remaining motion ourselves after the first swept contact.
	max_slides = 1
	set_collision_mask_value(3, true)
	_apply_heading()


func _apply_heading() -> void:
	sprite.frame_coords.y = heading
	if driver_view and driver_view.is_node_ready() and not Engine.is_editor_hint():
		driver_view.turn(heading)
	$Sprite/Lenses.frame = heading
	left_headlight.position = left_lenses[heading]
	right_headlight.position = right_lenses[heading]
	right_headlight.visible = not single_headlamp
	var axis := (Vector2.from_angle(heading * SECTOR) * GROUND_PROJECTION).normalized()
	left_headlight.rotation = axis.angle()
	right_headlight.rotation = axis.angle()
	$Sprite/SunShadow.update_heading(heading)
	var polygon := PackedVector2Array()
	for corner: Vector2 in ground_outline:
		var point := corner.rotated(heading * SECTOR) * GROUND_PROJECTION
		polygon.append(point)
	$Footprint.polygon = polygon
	# Keep the body behind both painted apertures even on a high-bonnet vehicle.
	var nose := minf(axis.dot(left_headlight.position), axis.dot(right_headlight.position)) - 2.0
	var hull := PackedVector2Array()
	for corner in polygon:
		var point := corner * 0.83
		hull.append(point - axis * maxf(axis.dot(point) - nose, 0.0))
	$BodyOccluder.occluder.polygon = hull


func drive(movement: Vector2, bounds: Rect2, delta: float, full_speed := false) -> void:
	if delta <= 0.0:
		return
	_begin_contact_step(delta)
	var before_input := velocity
	var steering := 0
	if movement.is_zero_approx():
		velocity = velocity.move_toward(Vector2.ZERO, deceleration * delta)
	elif absf(angle_difference(_travel_angle, movement.angle())) >= REVERSAL_ANGLE:
		velocity = velocity.move_toward(Vector2.ZERO, reversal_deceleration * delta)
		if velocity.is_zero_approx():
			# Face the requested direction at rest. Held input accelerates on the next tick.
			var target_angle := movement.angle()
			heading = posmod(roundi(target_angle / SECTOR), 8)
			_travel_angle = target_angle
	else:
		var before_turn := _travel_angle
		_steer_toward(movement.angle(), delta)
		steering = int(signf(angle_difference(before_turn, _travel_angle)))
		var forward := Vector2.from_angle(_travel_angle)
		# Ease speed through ordinary corners as the nose lines up.
		var alignment := clampf(forward.dot(movement.normalized()), -1.0, 1.0)
		var corner_factor := lerpf(u_turn_speed_ratio, 1.0, (alignment + 1.0) * 0.5)
		var speed_limit := drive_speed if full_speed else drive_speed * cruise_speed_ratio
		var throttle_speed := speed_limit * movement.length()
		var target_speed := throttle_speed * corner_factor
		var speed := velocity.length()
		var rate := turn_deceleration if speed > target_speed else acceleration
		var next_speed := move_toward(speed, target_speed, rate * delta)
		# Releasing boost or easing the stick can still slow the car more quickly.
		if speed > throttle_speed:
			next_speed = minf(next_speed, move_toward(speed, throttle_speed, braking * delta))
		if lateral_settle_time > 0.0 and speed > drive_speed * 0.45:
			forward = velocity.normalized().slerp(forward, 1.0 - exp(-delta / lateral_settle_time))
		var target_velocity := forward * next_speed
		if _grip_time > 0.0:
			velocity = velocity.move_toward(target_velocity, acceleration * delta)
		else:
			velocity = target_velocity
	velocity += _rebound_correction(velocity - before_input, movement)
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


func _begin_contact_step(delta: float) -> void:
	_grip_time = maxf(0.0, _grip_time - delta)
	_contact_clock += delta
	for id: int in _contacts.keys():
		if _contact_clock > _contacts[id].y:
			_contacts.erase(id)


func _rebound_correction(velocity_change: Vector2, movement: Vector2) -> Vector2:
	if _grip_time <= GRIP_RECOVERY or movement.dot(_rebound_normal) > 0.001:
		return Vector2.ZERO
	# Let steering and outward drive through while inward acceleration regains grip.
	var recovery := 1.0 - clampf((_grip_time - GRIP_RECOVERY) / REBOUND_RECOVERY, 0.0, 1.0)
	var inward_change := maxf(0.0, -velocity_change.dot(_rebound_normal))
	return _rebound_normal * inward_change * (1.0 - recovery * recovery)


func _wall_velocity(incoming: Vector2, normal: Vector2) -> Vector2:
	var closing := -incoming.dot(normal)
	if closing <= 0.0:
		return incoming
	var tangent := incoming.slide(normal).move_toward(Vector2.ZERO, WALL_FRICTION * closing)
	var rebound := closing * WALL_RESTITUTION if closing > 42.0 else 0.0
	_grip_time = GRIP_RECOVERY
	if closing >= HARD_IMPACT_SPEED and closing >= incoming.length() * HEAD_ON_ALIGNMENT:
		_rebound_normal = normal
		_grip_time += REBOUND_RECOVERY
	return tangent + normal * rebound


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
	return retained


func _move_with_impacts(delta: float, bounds: Rect2, extent: Vector2) -> void:
	var time_left := delta
	for iteration in 4:
		var end := (global_position + velocity * time_left).clamp(bounds.position + extent, bounds.end - extent)
		var motion := end - global_position
		if motion.is_zero_approx():
			return
		var contacts: Array[KinematicCollision2D] = []
		_probe(self, global_transform, motion, contacts, safe_margin)
		var direction := motion.normalized()
		var distance := motion.length()
		if emergency_response and not contacts.is_empty():
			# A pedestrian can step into the swept hull after the driver's lookout.
			var gap := contacts[0].get_travel().dot(direction)
			move_and_collide(direction * clampf(gap - 1.0, 0, distance))
			velocity = Vector2.ZERO
			return
		var ignored: Array[PhysicsBody2D] = []
		for contact in contacts:
			var to_contact := clampf(motion.length() - contact.get_remainder().dot(direction), 0.0, motion.length())
			if to_contact > distance:
				break
			var npc: NpcCombat = contact.get_collider().get_node("Combat")
			var remaining := distance - to_contact
			var retained := _hit_npc(self, npc, contact, velocity, direction * remaining)
			distance = to_contact + remaining * retained
			velocity *= retained
			add_collision_exception_with(npc.rig)
			ignored.append(npc.rig)
		var incoming := velocity
		var wall: KinematicCollision2D
		motion = direction * distance
		if iteration == 0:
			# Keep slide contacts and measured wheel/rider speed available to callers.
			velocity = motion / delta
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
		velocity = _wall_velocity(incoming, wall.get_normal())


# Collect soft contacts in travel order, stopping at the first solid obstacle.
func _probe(body: PhysicsBody2D, from: Transform2D, motion: Vector2,
		contacts: Array[KinematicCollision2D], margin := 0.015) -> KinematicCollision2D:
	var ignored: Array[PhysicsBody2D] = []
	var hit := KinematicCollision2D.new()
	var wall: KinematicCollision2D
	while body.test_move(from, motion, hit, margin, true):
		var actor := hit.get_collider() as CharacterRig
		if not actor or not actor.get_node_or_null("Combat") is NpcCombat:
			wall = hit
			break
		contacts.append(hit)
		body.add_collision_exception_with(actor)
		ignored.append(actor)
		hit = KinematicCollision2D.new()
	for actor in ignored:
		body.remove_collision_exception_with(actor)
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
	_grip_time = 0.0
	_contacts.clear()
	velocity = Vector2.ZERO


func _steer_toward(target_angle: float, delta: float) -> void:
	var rate := turn_speed
	if angle_difference(_travel_angle, target_angle) > 0.0:
		rate *= right_turn_factor
	var angle := rotate_toward(_travel_angle, target_angle, deg_to_rad(rate) * delta)
	if absf(angle_difference(heading * SECTOR, angle)) > SECTOR * 0.5 + TURN_MARGIN:
		heading = posmod(roundi(angle / SECTOR), 8)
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


func can_board(feet: Vector2) -> bool:
	return door_distance(feet) <= BOARDING_DISTANCE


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
