extends Node2D

const CLERK := preload("res://characters/coffee_clerk/CoffeeClerk.tscn")
const Vehicle := preload("res://vehicles/hatchback/drivable_hatchback.gd")
const DURATION := 10.0

@onready var island = $Island
@onready var corner: Node2D = $Island/Objects/CommercialDistricts/CapeRetailWalk/CapeMartCorner
@onready var lamp = corner.get_node("../WaveBannerLamp/Lamp")
@onready var car: Vehicle = island.car
var walker: CharacterRig
var elapsed := 0.0
var held := false
var street_on := true
var beams_on := true


func _ready() -> void:
	get_window().content_scale_size = Vector2i(384, 224)
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP
	get_window().content_scale_stretch = Window.CONTENT_SCALE_STRETCH_INTEGER
	island.set_process(false)
	island.set_physics_process(false)
	island.set_process_unhandled_input(false)
	island.get_node("Pedestrians").set_physics_process(false)
	island.get_node("Traffic").set_physics_process(false)
	island.get_node("HUD").hide()
	island.get_node("StreetEvening").day_seconds = 0
	island.get_node("StreetEvening").apply_hour(22)
	island.player.hide()
	walker = CLERK.instantiate()
	island.get_node("Objects").add_child(walker)
	walker.get_node("Stroll").set_physics_process(false)
	$Camera.global_position = corner.global_position + Vector2(8, 22)
	$Camera.make_current()
	car.drive_speed = 53
	car.turn_speed = 72
	_reset()


func _reset() -> void:
	elapsed = 0.0
	car.park()
	car.global_position = corner.global_position + Vector2(151, 116)
	car.heading = 4
	walker.global_position = corner.global_position + Vector2(-66, 42)
	walker.facing = CharacterRig.Facing.RIGHT
	walker.advance_walk(0)
	_apply_lights()


func _apply_lights() -> void:
	lamp.set_strength(float(street_on))
	var headlight := smoothstep(.55, 1.05, elapsed) if beams_on else 0.0
	car.left_headlight.set_strength(headlight)
	car.right_headlight.set_strength(headlight)


func _physics_process(delta: float) -> void:
	if held:
		return
	elapsed += delta
	if elapsed >= DURATION:
		_reset()
		return
	var direction := Vector2.ZERO
	if elapsed < 1.92:
		direction = Vector2.LEFT
	elif elapsed < 2.64:
		direction = Vector2(-1, -1).normalized()
	car.drive(direction, Rect2(corner.global_position - Vector2(300, 200), Vector2(600, 400)), delta)
	var step := 16.0 * delta if elapsed > 2.65 and elapsed < 9.55 else 0.0
	if step > 0:
		var start := walker.position
		walker.move_and_collide(Vector2(step, 0))
		walker.advance_walk(walker.position.distance_to(start))
	else:
		walker.advance_walk(0)
	_apply_lights()


func _unhandled_key_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_SPACE: held = not held
			KEY_1: street_on = not street_on
			KEY_2: beams_on = not beams_on
			KEY_R: _reset()
		_apply_lights()
