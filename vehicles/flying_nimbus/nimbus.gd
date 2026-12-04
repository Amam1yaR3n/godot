@tool
extends VehicleChassis

@onready var wake := $Wake
@onready var wind := $FlightWind
var flight_shape := 0


func drive(movement: Vector2, bounds: Rect2, delta: float, full_speed := false) -> void:
	if condition.wrecked or delta <= 0.0:
		return
	_begin_contact_step(delta)
	var input := movement.limit_length(1.0)
	var speed_limit := drive_speed if full_speed else drive_speed * cruise_speed_ratio
	var target_speed := input.length() * speed_limit
	var rate := acceleration * power if target_speed > velocity.length() else deceleration * brake_multiplier()
	if input.is_zero_approx():
		velocity = velocity.move_toward(Vector2.ZERO, rate * delta)
	else:
		_set_travel_angle(input.angle())
		var direction := Vector2.from_angle(_travel_angle)
		if _grip_time > 0.0:
			var correction := 1.0 + steering_bonus()
			velocity = velocity.move_toward(direction * target_speed, rate * _traction() * delta * correction)
		else:
			velocity = direction * move_toward(velocity.length(), target_speed, rate * delta)
	_advance_zoom_speed(velocity.length(), target_speed, rate * delta)
	var start := global_position
	_advance_chassis(bounds, delta, 0)
	var actual := start.distance_to(global_position) / delta
	if player_driven:
		wind.set_speed(actual / drive_speed)
	_shape_for(actual)
	if actual > drive_speed * 0.72:
		var tail := Vector2(-32.8 * (1.0 + flight_shape * .05), .7).rotated(heading * SECTOR)
		var tip := global_position + tail * GROUND_PROJECTION + Vector2(0,-17.6)
		wake.trace(tip, (global_position-start).normalized(), global_position)
	else:
		wake.end_stroke()


func park() -> void:
	super()
	if is_node_ready():
		_shape_for(0.0)
		wake.end_stroke()


func _shape_for(speed: float) -> void:
	var shape := clampi(roundi(speed / drive_speed * 4.0), 0, 4)
	if shape == flight_shape:
		return
	flight_shape = shape
	for layer: Sprite2D in [sprite, $Sprite/SunShadow, $Sprite/DriverView/Foreground]:
		var region := layer.region_rect
		region.position.x = region.size.x * shape
		layer.region_rect = region


func wheel_contacts() -> PackedVector2Array:
	return PackedVector2Array()
