extends Node2D

const FLAMES := preload("res://vehicles/hell_cycle/trail.png")
const SPACING := 8.0
const LIFETIME := 0.80
const MAX_STAMPS := 36
const FRAME := Vector2(40, 40)
const REAR_AXLE := -22.0

@onready var bike := get_parent() as VehicleChassis
var points := PackedVector2Array()
var born := PackedFloat32Array()
var mirrored := PackedByteArray()
var now := 0.0
var carry := 0.0
var previous_center := Vector2.ZERO
var previous_wheel := Vector2.ZERO
var moving := false


func _ready() -> void:
	set_physics_process(false)
	$Visibility.screen_entered.connect(_start)
	$Visibility.screen_exited.connect(_clear)


func _rear_wheel() -> Vector2:
	var axle := Vector2.from_angle(bike.heading * TAU / 8.0) * REAR_AXLE
	return bike.global_position + axle * Vector2(1.0, 0.6)


func _start() -> void:
	previous_center = bike.global_position
	previous_wheel = _rear_wheel()
	set_physics_process(true)


func _clear() -> void:
	set_physics_process(false)
	points.clear()
	born.clear()
	mirrored.clear()
	carry = 0.0
	now = 0.0
	moving = false
	queue_redraw()


func _pop_oldest() -> void:
	points.remove_at(0)
	born.remove_at(0)
	mirrored.remove_at(0)


func _physics_process(delta: float) -> void:
	var wheel := _rear_wheel()
	var travel := bike.global_position - previous_center
	if travel.length() > maxf(40.0, bike.drive_speed * delta * 2.0):
		# Traffic recycling and map changes must not connect two distant locations.
		_clear()
		_start()
		return
	var had_fire := not points.is_empty()
	if had_fire:
		now += delta
	else:
		now = 0.0
	while not points.is_empty() and now - born[0] >= LIFETIME:
		_pop_oldest()
	if travel.length_squared() > 0.00001:
		var path := wheel - previous_wheel
		var length := path.length()
		var along := SPACING - carry if moving else 0.0
		while along <= length and length > 0.0:
			if points.size() == MAX_STAMPS:
				_pop_oldest()
			points.append(previous_wheel.lerp(wheel, along / length))
			born.append(now)
			mirrored.append(int(travel.x < 0.0))
			along += SPACING
		carry = SPACING - (along - length)
		moving = true
	else:
		moving = false
		carry = 0.0
	previous_center = bike.global_position
	previous_wheel = wheel
	if had_fire or not points.is_empty():
		queue_redraw()


func _draw() -> void:
	# Stamps live at their original road positions as the bike moves or changes heading.
	draw_set_transform_matrix(global_transform.affine_inverse())
	for i in points.size():
		var age := (now - born[i]) / LIFETIME
		var stage := mini(3, int(age * 4.0))
		var phase := posmod(floori((now - born[i]) * 9.0) + roundi(born[i] * 19.0), 4)
		var root := points[i]
		var next := root
		if i+1 < points.size():
			next = points[i+1]
		elif moving:
			next = previous_wheel
		if stage < 3 and root.distance_squared_to(next) < SPACING * SPACING * 2.25:
			draw_line(root, next, Color(0.83,0.26,0.10,1.0-age), 2.0)
			draw_line(root, next, Color(1.0,0.64,0.21,1.0-age), 1.0)
		var height := .85 + .22 * sin(root.x*.29 + root.y*.53)
		var area := Rect2(root - Vector2(10,17*height), Vector2(FRAME.x,FRAME.y*height) * 0.5)
		if mirrored[i]:
			area.size.x = -area.size.x
		var opacity := 1.0 - smoothstep(.76, 1.0, age)
		draw_texture_rect_region(FLAMES, area, Rect2(Vector2(phase,stage)*FRAME, FRAME), Color(1,1,1,opacity))
