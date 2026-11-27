extends Sprite2D

const Vehicle := preload("res://vehicles/hatchback/drivable_hatchback.gd")
const RING_CENTER := Vector2(0, -14)
const RING_RADIUS := 14.0

var _car: Vehicle


func _ready() -> void:
	texture = preload("res://ui/vehicle_key.png")
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	hframes = texture.get_width() / texture.get_height()
	offset = RING_CENTER


func track(car: Vehicle) -> void:
	_car = car
	frame = 0
	visible = is_instance_valid(car)
	if visible:
		_position_over_car()


func update_struggle(progress: float) -> void:
	frame = 1 + roundi(clampf(progress, 0, 1) * (hframes - 2))


func ring_contains(viewport_point: Vector2) -> bool:
	var local := get_global_transform_with_canvas().affine_inverse() * viewport_point
	return visible and frame > 0 and local.distance_to(RING_CENTER) <= RING_RADIUS


func _position_over_car() -> void:
	var roof := Vector2(0, -_car.body_extents[_car.heading].y - 4)
	position = (_car.get_global_transform_with_canvas() * roof).round()


func _process(_delta: float) -> void:
	if visible:
		if is_instance_valid(_car) and not _car.is_queued_for_deletion():
			_position_over_car()
		else:
			track(null)
