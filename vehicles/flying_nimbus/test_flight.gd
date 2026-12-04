extends SceneTree

const CLOUD := preload("res://vehicles/flying_nimbus/FlyingNimbus.tscn")
const BOUNDS := Rect2(-2048, -2048, 4096, 4096)
const TICK := 1.0 / 60.0
var failures := 0


func _initialize() -> void:
	call_deferred("_run")


func _check(condition: bool, message: String) -> void:
	if not condition:
		push_error(message)
		failures += 1


func _run() -> void:
	var cloud = CLOUD.instantiate()
	root.add_child(cloud)
	await physics_frame
	cloud.heading = 4
	cloud.drive(Vector2.RIGHT, BOUNDS, TICK, true)
	_check(not cloud.combustion_engine and cloud.position.x > 0.0, "Move on the first tick from rest")
	for tick in 4:
		cloud.drive(Vector2.RIGHT, BOUNDS, TICK, true)
	_check(is_equal_approx(cloud.velocity.x, cloud.drive_speed) and cloud.flight_shape == 4,
			"Reach the elongated full-speed pose in five ticks")
	cloud.drive(Vector2.LEFT, BOUNDS, TICK, true)
	_check(cloud.heading == 4 and is_equal_approx(cloud.velocity.x, -cloud.drive_speed),
			"Reverse on the next tick without a turning arc")
	var before_stop: Vector2 = cloud.position
	for tick in 4:
		cloud.drive(Vector2.ZERO, BOUNDS, TICK)
	_check(cloud.velocity.is_zero_approx() and cloud.flight_shape == 0
			and before_stop.distance_to(cloud.position) < 10.0, "Stop and recover the round pose")
	cloud.drive(Vector2(.25, 0), BOUNDS, TICK)
	_check(is_equal_approx(cloud.velocity.x, .25 * cloud.cruise_speed_ratio * cloud.drive_speed),
			"Keep analog low-speed control")
	var wake = cloud.get_node("Wake")
	_check(not wake.positions.is_empty(), "Sprint emits a wake")
	for tick in 27:
		await physics_frame
	_check(wake.positions.is_empty() and not wake.is_physics_processing(), "Old wisps expire at rest")
	_check_wake_turns(wake)
	cloud.free()
	print("Flying Nimbus failures: ", failures)
	quit(int(failures > 0))

func _check_wake_turns(wake) -> void:
	var center := Vector2.ZERO
	var tail := Vector2(-39,-18)
	for i in 18:
		center += Vector2.RIGHT * 7
		wake.trace(center + tail, Vector2.RIGHT, center)
		wake._physics_process(TICK)
	var oldest: Vector2 = wake.positions[0]
	center += Vector2.UP * 7
	var tip := center + Vector2(0, 6)
	wake.trace(tip, Vector2.UP, center)
	_check(wake.starts.count(1) == 1, "A right-angle turn keeps both strands connected")
	_check(wake.positions[0] == oldest and wake.positions[-1] == tip, "Keep old silk fixed and the head attached")
	var largest_bend := 0.0
	for i in range(2,wake.positions.size()):
		var incoming: Vector2 = wake.positions[i-1] - wake.positions[i-2]
		var outgoing: Vector2 = wake.positions[i] - wake.positions[i-1]
		largest_bend = maxf(largest_bend, absf(incoming.angle_to(outgoing)))
	_check(largest_bend < PI/4, "The quarter turn is distributed over the curve")
	center += Vector2.DOWN * 7
	wake.trace(center + Vector2(0,-42), Vector2.DOWN, center)
	_check(wake.starts[-1] == 1, "A full reversal lets the old stroke fade independently")
