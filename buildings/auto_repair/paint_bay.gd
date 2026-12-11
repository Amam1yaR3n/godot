extends "res://buildings/auto_repair/roller_door.gd"

@export var paint_bay: Rect2
@export var deep_bay: Rect2
@export_range(-1, 1) var side_edge := 0
@export var open_bay: Rect2
@onready var workshop: Sprite2D = $"../Workshop"
@onready var booth_roof: Sprite2D = $"../BoothRoof"
@onready var bay_wall: Sprite2D = $"../BayWall"
@onready var booth_wall: Sprite2D = $"../BoothWall"
@onready var backdrop := get_node_or_null("../Interior") as Sprite2D


var closed := false


func _ready() -> void:
	add_to_group(&"paint_shop_doors")
	var hours := get_tree().get_first_node_in_group(&"shop_hours")
	if hours:
		hours.shop_closure_changed.connect(_set_shop_closed)
		if hours.shop_reopening_days.has(global_position):
			_set_shop_closed(global_position, true)


func _set_shop_closed(place: Vector2, value: bool) -> void:
	if place != global_position:
		return
	closed = value
	var entrance := get_node_or_null("../HueEntrance") as StorefrontDoor
	if entrance:
		if closed:
			if entrance.opened:
				entrance.toggle()
			entrance.remove_from_group(&"storefront_doors")
		else:
			entrance.add_to_group(&"storefront_doors")


func _access_allowed() -> bool:
	return not closed


func street_exit() -> Vector2:
	# Step onto the driveway before the shutter starts to close.
	var outward := -paint_bay.get_center()
	var normal := Vector2(signf(outward.x), 0) if side_edge != 0 else Vector2(0, signf(outward.y))
	return to_global(normal * 32.0)


func contains_vehicle(vehicle: VehicleChassis) -> bool:
	if closed:
		return false
	var center := to_local(vehicle.global_position)
	var left_lane := open_bay.has_point(center)
	if not left_lane and not (barrier.disabled and (paint_bay.has_point(center) or deep_bay.has_point(center))):
		return false
	if not _footprint_inside(vehicle.get_node("Footprint"), left_lane):
		return false
	var trailer := vehicle.get_node_or_null("Trailer/Footprint") as CollisionPolygon2D
	return not trailer or _footprint_inside(trailer, left_lane)


func _footprint_inside(footprint: CollisionPolygon2D, left_lane: bool) -> bool:
	var transform_to_bay := global_transform.affine_inverse() * footprint.global_transform
	for vertex in footprint.polygon:
		var point := transform_to_bay * vertex
		if left_lane:
			if not open_bay.has_point(point):
				return false
		elif not (paint_bay.has_point(point) or deep_bay.has_point(point)):
			return false
	return true


func _draw() -> void:
	# In either side elevation only the narrow folded edge faces the camera.
	if side_edge == 0 or opening >= 1.0:
		return
	var height := roundi(58 * (1.0 - opening))
	var top := -30
	var x := 1 if side_edge > 0 else -4
	draw_rect(Rect2(x, top - 56, 3, 56 + height), Color("#526669"))
	draw_rect(Rect2(x + 1, top - 55, 1, 54 + height), Color("#a9b9b3"))
	for row in range(0, height, 5):
		draw_rect(Rect2(x, top + row, 3, 1), Color("#768b89"))


func _player_requests_open(zone: Rect2, point: Vector2) -> bool:
	return zone.has_point(point) or deep_bay.has_point(point)


func _physics_process(delta: float) -> void:
	var previous := opening
	super(delta)
	if previous != opening and not slats:
		queue_redraw()
	if not is_instance_valid(player):
		return
	var point := to_local(player.global_position)
	var inside := paint_bay.has_point(point) or open_bay.has_point(point) or deep_bay.has_point(point)
	var target_alpha := 0.0 if inside else 1.0
	if workshop.self_modulate.a != target_alpha:
		workshop.self_modulate.a = move_toward(workshop.self_modulate.a, target_alpha, delta * 5.0)
		booth_roof.self_modulate.a = workshop.self_modulate.a
		bay_wall.visible = workshop.self_modulate.a < 1.0
		booth_wall.visible = bay_wall.visible
		if backdrop:
			backdrop.self_modulate.a = workshop.self_modulate.a
