extends SceneTree

const RIGS := [
	preload("res://vehicles/harbor_tug/HarborTug.tscn"),
	preload("res://vehicles/boat_tow/BoatTow.tscn"),
	preload("res://vehicles/optimus_prime/OptimusConvoy.tscn"),
]
const BOUNDS := Rect2(-1000, -1000, 2000, 2000)
const START := Vector2(100, 100)
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	for scene: PackedScene in RIGS:
		var car = scene.instantiate()
		root.add_child(car)
		await _check_rig(car)
		car.queue_free()
		await process_frame
	print("Towing failures: ", failures)
	quit(int(failures > 0))

func _check(ok: bool, car: Node, message: String) -> void:
	if not ok:
		push_error("%s: %s" % [car.name, message])
		failures += 1

func _reset(car) -> void:
	car.park()
	car.global_position = START
	car.heading = 0

func _drive(car, direction: Vector2, ticks: int) -> void:
	for tick in ticks:
		await physics_frame
		car.drive(direction, BOUNDS, 1.0 / 60.0)

func _check_rig(car) -> void:
	_reset(car)
	var trailer = car.trailer
	var first_axle: Vector2 = trailer.global_position
	await _drive(car, Vector2.RIGHT, 24)
	var largest_angle := 0.0
	var max_length_error := 0.0
	for tick in 34:
		await _drive(car, Vector2.DOWN, 1)
		var hitch: Vector2 = car._hitch_at(car.global_position, car._travel_angle)
		var length: float = ((hitch - trailer.global_position) / car.DEPTH).length()
		max_length_error = maxf(max_length_error, absf(length - car.drawbar_length))
		largest_angle = maxf(largest_angle, absf(angle_difference(car._travel_angle, trailer.yaw)))
	_check(max_length_error < 0.02, car, "drawbar length changed through the turn")
	_check(largest_angle > 0.2 and first_axle.distance_to(trailer.global_position) > 10,
			car, "trailer axle must move and turn independently")

	_reset(car)
	await _drive(car, Vector2.LEFT, 36)
	_check(car.heading == 0 and car.global_position.x < START.x - 8
			and trailer.global_position.x < first_axle.x - 8, car, "reverse without a U-turn")
	await _drive(car, Vector2(-1, -1).normalized(), 14)
	var before_correction: float = car._travel_angle
	await _drive(car, Vector2(-1, 1).normalized(), 16)
	_check(before_correction > 0.06 and car._travel_angle < before_correction - 0.08,
			car, "both steering corrections must work in reverse")

	_reset(car)
	var wall := StaticBody2D.new()
	var collider := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(8, 100)
	collider.shape = shape
	wall.add_child(collider)
	root.add_child(wall)
	wall.global_position = first_axle - Vector2(55, 0)
	await _drive(car, Vector2.LEFT, 150)
	_check(trailer.global_position.x > wall.global_position.x + 4 and car.velocity.length() < 1,
			car, "contact at the rear of the trailer must stop the tractor")
	var stopped: Vector2 = car.global_position
	await _drive(car, Vector2.RIGHT, 45)
	_check(car.global_position.x > stopped.x + 10, car, "must be able to pull away from contact")
	wall.queue_free()
