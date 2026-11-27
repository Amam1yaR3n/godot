extends Node2D

const Vehicle := preload("res://vehicles/hatchback/drivable_hatchback.gd")
# Existing travel lane, taxi approach and residential road in IslandGame.
const ROUTES := [
	[Vector2(-9960,8616), Vector2(-10480,8616)],
	[Vector2(-13110,8122), Vector2(-13110,8006), Vector2(-13142,7976),
		Vector2(-13203,7976), Vector2(-13237,7952), Vector2(-13237,7926)],
	[Vector2(1510,5008), Vector2(2100,5008)],
]
const VEHICLES := ["StarterCar", "IslandTaxi", "FamilyMinivan"]
const CAMERA_OFFSETS := [Vector2(-42,-90), Vector2(-90,-52), Vector2(45,-97)]
const SHOT_SECONDS := 9.0

@onready var island = $Island
@onready var clock = $Island/StreetEvening
var shot := 0
var elapsed := 0.0
var waypoint := 1
var car: Vehicle


func _ready() -> void:
	# The review uses the same vehicle controller, traffic, pedestrian spawner and clock.
	island.set_process(false)
	island.set_physics_process(false)
	island.set_process_unhandled_input(false)
	island.get_node("HUD").hide()
	island.player.hide()
	island.player.collision_layer = 0
	island.player.collision_mask = 0
	clock.day_seconds = 0
	$Camera.make_current()
	start_shot(0)


func start_shot(index: int) -> void:
	if car:
		car.park()
		car.show_driver(false)
	shot = index
	elapsed = 0.
	waypoint = 1
	car = island.get_node("Objects/" + VEHICLES[index])
	car.global_position = ROUTES[index][0]
	var toward: Vector2 = ROUTES[index][1] - car.global_position
	car.heading = posmod(roundi(toward.angle() / (PI / 4.)), 8)
	car.show_driver(true)
	clock.apply_hour(15.5)
	_follow()


func _physics_process(delta: float) -> void:
	elapsed += delta
	if elapsed >= SHOT_SECONDS:
		start_shot((shot + 1) % ROUTES.size())
		return
	if elapsed <= 3.85:
		clock.apply_hour(lerpf(15.5, 21.5, smoothstep(.5, 3.8, elapsed)))
	elif waypoint < ROUTES[shot].size():
		var target: Vector2 = ROUTES[shot][waypoint]
		if car.global_position.distance_to(target) < 9.0:
			waypoint += 1
		var direction := car.global_position.direction_to(target)
		car.drive(direction * .63, island._map_bounds, delta)
	else:
		car.drive(Vector2.ZERO, island._map_bounds, delta)
	_follow()


func _follow() -> void:
	island.player.global_position = car.global_position
	$Camera.global_position = (car.global_position + CAMERA_OFFSETS[shot]).round()
