extends Sprite2D

const Vehicle := preload("res://vehicles/hatchback/drivable_hatchback.gd")
const RING_CENTER := Vector2(0, -14)
const RING_RADIUS := 14.0
const STEPS := 64
const SUCCESS := STEPS + 2
const FAILURE := STEPS + 3
const TAP_SECONDS := 0.10

var _car: Vehicle
var _press_left := 0.0
var _result_tween: Tween


func _ready() -> void:
	texture = preload("res://ui/vehicle_key.png")
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	hframes = STEPS + 4
	vframes = 2
	offset = RING_CENTER
	set_process(false)


func track(car: Vehicle) -> void:
	if car == _car and frame == 0 and visible == is_instance_valid(car):
		return
	if _result_tween:
		_result_tween.kill()
		_result_tween = null
	_car = car
	_press_left = 0
	frame = 0
	self_modulate.a = 1
	visible = is_instance_valid(car)
	set_process(visible)
	if visible:
		_position_over_car()


func update_struggle(progress: float, tapped := false) -> void:
	if tapped:
		_press_left = TAP_SECONDS
	var step := roundi(clampf(progress, 0, 1) * STEPS)
	frame_coords = Vector2i(1 + step, int(_press_left > 0))


func finish_struggle(won: bool) -> void:
	_press_left = 0
	frame = SUCCESS if won else FAILURE
	_result_tween = create_tween()
	_result_tween.tween_interval(0.14)
	_result_tween.tween_property(self, "self_modulate:a", 0.0, 0.12)
	_result_tween.tween_callback(track.bind(null))


func ring_contains(viewport_point: Vector2) -> bool:
	var local := get_global_transform_with_canvas().affine_inverse() * viewport_point
	return visible and frame_coords.x > 0 and frame_coords.x < SUCCESS and local.distance_to(RING_CENTER) <= RING_RADIUS


func _position_over_car() -> void:
	var roof := Vector2(0, -_car.body_extents[_car.heading].y - 4)
	position = (_car.get_global_transform_with_canvas() * roof).round()


func _process(delta: float) -> void:
	if not is_instance_valid(_car) or _car.is_queued_for_deletion():
		track(null)
		return
	_position_over_car()
	if _press_left > 0:
		_press_left = maxf(0, _press_left - delta)
		if _press_left == 0:
			frame_coords = Vector2i(frame_coords.x, 0)
