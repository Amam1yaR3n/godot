@tool
extends "res://vehicles/hatchback/drivable_hatchback.gd"

const DEPTH := Vector2(1.0, 0.6)
@export var hitch_distance := 21.5
@export var drawbar_length := 32.0
@export var reverse_speed := 54.0
@export var max_articulation := 66.0

var _signed_speed := 0.0
var _stepping := false
var _skid := Vector2.ZERO
@onready var trailer := $Trailer

func _ready() -> void:
	super()
	trailer.set_collision_mask_value(3, true)
	add_collision_exception_with(trailer)
	trailer.add_collision_exception_with(self)
	_align_trailer()

func _hitch_at(center: Vector2, angle: float) -> Vector2:
	return center - Vector2.from_angle(angle) * hitch_distance * DEPTH

func _align_trailer() -> void:
	var angle := heading * SECTOR
	var hitch := _hitch_at(global_position, angle)
	trailer.set_pose(hitch - Vector2.from_angle(angle) * drawbar_length * DEPTH, angle, hitch, hitch, 0)
	_sort_trailer()

func _apply_heading() -> void:
	super()
	if is_instance_valid(trailer) and not _stepping:
		_align_trailer()

func _sort_trailer() -> void:
	trailer.show_behind_parent = trailer.global_position.y < global_position.y
	# Draw the trailer behind or ahead of the tractor at equal scene depth.
	var index := 0 if trailer.show_behind_parent else get_child_count() - 1
	if trailer.get_index() != index and not Engine.is_editor_hint():
		move_child(trailer, index)

func park() -> void:
	super()
	_signed_speed = 0
	_skid = Vector2.ZERO

func _receive_push(kick: Vector2, bounds: Rect2) -> void:
	super(kick, bounds)
	_skid += kick

func drive(movement: Vector2, bounds: Rect2, delta: float, full_speed := false) -> void:
	if condition.wrecked or delta <= 0.0:
		return
	_begin_contact_step(delta)
	var grip := _traction()
	var drag := deceleration * (grip if _skidding else 1.0)
	_skid = _skid.move_toward(Vector2.ZERO, drag * delta)
	var reverse := not movement.is_zero_approx() and absf(angle_difference(_travel_angle, movement.angle())) > PI * 0.60
	var target := drive_speed if full_speed else drive_speed * cruise_speed_ratio
	if reverse:
		target = -reverse_speed * power
	target *= movement.length()
	var rate := acceleration * power * grip
	if movement.is_zero_approx():
		rate = drag
	elif _signed_speed * target < 0:
		rate = braking * grip
	_signed_speed = move_toward(_signed_speed, target, rate * delta)
	var forward := Vector2.from_angle(_travel_angle) * DEPTH
	_advance_zoom_speed((forward * _signed_speed + _skid).length(), absf(target) * forward.length(), rate * delta)
	if is_zero_approx(_signed_speed) and _skid.is_zero_approx():
		velocity = Vector2.ZERO
		return
	# Substeps also check the changing outlines when either body crosses an art sector.
	var steps := maxi(1, ceili((absf(_signed_speed) + _skid.length()) * delta / 2.0))
	for tick in steps:
		if not _advance(movement, reverse, bounds, delta / steps):
			break
	velocity = Vector2.from_angle(_travel_angle) * DEPTH * _signed_speed + _skid

func _advance(input: Vector2, reverse: bool, bounds: Rect2, step: float) -> bool:
	var angle := _travel_angle + (_spin * step if _grip_time > 0.0 else 0.0)
	var distance := _signed_speed * step
	if not input.is_zero_approx():
		var target_angle := input.angle() + (PI if reverse else 0.0)
		var turn := deg_to_rad(turn_speed) * step * _traction() * minf(1.0, absf(_signed_speed) / 44.0)
		angle = rotate_toward(angle, target_angle, turn)
	var center := global_position + Vector2.from_angle(lerp_angle(_travel_angle, angle, 0.5)) * distance * DEPTH + _skid * step
	var axle: Vector2 = trailer.global_position
	var hitch := _hitch_at(center, angle)
	var axle_to_hitch := (hitch - axle) / DEPTH
	var yaw := axle_to_hitch.angle()
	var articulation := absf(angle_difference(angle, yaw))
	if articulation > deg_to_rad(max_articulation) and articulation >= absf(angle_difference(_travel_angle, trailer.yaw)):
		park()
		return false
	var next_axle := hitch - Vector2.from_angle(yaw) * drawbar_length * DEPTH
	var old_center := global_position
	var old_angle := _travel_angle
	var old_yaw: float = trailer.yaw
	var old_heading := heading
	var next_heading := posmod(roundi(angle / SECTOR), 8)
	var extent := body_extents[next_heading]
	var within := bounds.grow_individual(-extent.x, -extent.y, -extent.x, -extent.y)
	if not within.has_point(center):
		park()
		return false
	# Validate both bodies before committing either translation.
	_stepping = true
	if heading != next_heading:
		heading = next_heading
	var contacts: Array[KinematicCollision2D] = []
	var front_motion := center - old_center
	var rear_motion := next_axle - axle
	var wall := _probe(self, global_transform, front_motion, contacts)
	var front_count := contacts.size()
	var wall_motion := front_motion
	var foot: CollisionPolygon2D = $Footprint
	var blocked := wall != null
	var painted_hitch := _hitch_at(center, next_heading * SECTOR)
	trailer.set_pose(next_axle, yaw, hitch, painted_hitch, 0)
	for point: Vector2 in trailer.get_node("Footprint").polygon:
		if not bounds.has_point(next_axle + point):
			blocked = true
	var from: Transform2D = trailer.global_transform
	from.origin = axle
	if not blocked:
		wall = _probe(trailer, from, rear_motion, contacts)
		wall_motion = rear_motion
		foot = trailer.get_node("Footprint")
		blocked = wall != null
	if blocked:
		if heading != old_heading:
			heading = old_heading
		_travel_angle = old_angle
		trailer.set_pose(axle, old_yaw, _hitch_at(old_center, old_angle), _hitch_at(old_center, old_heading * SECTOR), 0)
		if wall:
			var incoming := wall_motion / step
			var response := front_motion / step + _resolve_impact(incoming, wall, foot, bounds) - incoming
			if condition.wrecked:
				_stepping = false
				return false
			var forward := Vector2.from_angle(old_angle) * DEPTH
			_signed_speed = response.dot(forward) / forward.length_squared()
			_skid = response - forward * _signed_speed
		else:
			park()
	else:
		for i in contacts.size():
			var hit := contacts[i]
			var npc: NpcCombat = hit.get_collider().get_node("Combat")
			var motion := front_motion if i < front_count else rear_motion
			var body: PhysicsBody2D = self if i < front_count else trailer
			var retained := _hit_npc(body, npc, hit, motion / step, hit.get_remainder())
			_signed_speed *= retained
			_skid *= retained
		global_position = center
		_travel_angle = angle
		trailer.set_pose(next_axle, yaw, hitch, painted_hitch, signf(distance) * ((next_axle - axle) / DEPTH).length())
		_wheel_distance = fposmod(_wheel_distance + distance, TAU * wheel_radius)
		sprite.frame_coords.x = floori(_wheel_distance / (TAU * wheel_radius) * sprite.hframes)
		_sort_trailer()
	_stepping = false
	return not blocked
