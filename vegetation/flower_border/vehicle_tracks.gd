extends Sprite2D

const Breakage := preload("res://street_props/vehicle_breakage.gd")
@export var pressed_texture: Texture2D
var pressed: Image
var vehicles: Array[VehicleChassis] = []
var tracks := {}
var pixels: Image
var footprint: Rect2


func _ready() -> void:
	footprint = get_rect()
	var area := Area2D.new()
	var foot := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = footprint.size
	foot.shape = shape
	foot.position = footprint.get_center()
	area.collision_layer = 0
	area.monitorable = false
	area.add_child(foot)
	area.body_entered.connect(_enter)
	area.body_exited.connect(_leave)
	add_child(area)
	set_physics_process(false)


func _enter(body: Node2D) -> void:
	if body is VehicleChassis and body.is_in_group(&"drivable_vehicles"):
		vehicles.append(body)
		set_physics_process(true)


func _leave(body: Node2D) -> void:
	vehicles.erase(body)
	set_physics_process(not vehicles.is_empty())


func _physics_process(_delta: float) -> void:
	var changed := false
	for car in vehicles:
		if car.velocity.length_squared() < 4:
			continue
		for wheel in car.wheel_contacts():
			var point := to_local(wheel)-footprint.position
			if not Rect2(Vector2.ZERO,footprint.size).has_point(point):
				continue
			var cell := Vector2i(point/6.0)
			if not tracks.has(cell):
				tracks[cell] = true
				changed = crush(cell) or changed
	if changed:
		texture = ImageTexture.create_from_image(pixels)
		Breakage.remember(self,tracks)


func crush(cell: Vector2i) -> bool:
	if not pixels:
		var size := Vector2i(footprint.size)
		var region := Rect2i(frame_coords*size,size)
		pixels = texture.get_image().get_region(region)
		pressed = pressed_texture.get_image().get_region(region)
		hframes = 1
		vframes = 1
	# The wheel meets the roots on the ground. Replace the flowers above
	# those roots as well, so no blossom floats over a clipped stem.
	var patch := Rect2i(cell*6-Vector2i(2,11),Vector2i(10,21))
	patch = patch.intersection(Rect2i(Vector2i.ZERO,pixels.get_size()))
	pixels.blit_rect(pressed,patch,patch.position)
	return true


func restore_tracks(saved: Dictionary) -> void:
	tracks = saved.duplicate()
	for cell: Vector2i in tracks:
		crush(cell)
	if pixels:
		texture = ImageTexture.create_from_image(pixels)
