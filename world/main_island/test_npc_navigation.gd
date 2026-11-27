extends SceneTree

const Pedestrians := preload("res://world/main_island/pedestrians.gd")
const Traffic := preload("res://world/main_island/traffic.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const DT := 1.0 / 60.0

class TestWorld extends Node2D:
	var _map_bounds := Rect2(-2000, -2000, 4000, 4000)

var scene := TestWorld.new()
var failed := false


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func walker(route: Pedestrians.Walkway, distance: float, direction: int) -> Pedestrians.Walker:
	var w := Pedestrians.Walker.new()
	w.route = route
	w.distance = distance
	w.direction = direction
	w.speed = 28
	w.idle_in = 100
	w.actor = Pedestrians.ResidentScene.instantiate()
	w.actor.position = w.location()
	scene.add_child(w.actor)
	return w


func check_officer_detour(block_first_route: bool) -> void:
	var center := Vector2(-800, -800)
	var target := Pedestrians.ResidentScene.instantiate()
	target.position = center + Vector2(0, -54)
	scene.add_child(target)
	var officer := Pedestrians.OfficerScene.instantiate()
	officer.position = center + Vector2(0, 64)
	scene.add_child(officer)
	var combat: Pedestrians.Combat = officer.get_node("Combat")
	combat.start_police_duty(target)
	var hits := [0]
	target.melee_hit.connect(func(): hits[0] += 1)
	var car := Sedan.instantiate()
	car.heading = 0
	car.position = center
	scene.add_child(car)
	var lateral := 0.0
	var second_car: CharacterBody2D
	for i in 320:
		await physics_frame
		combat.patrol_step(target.position, 150, DT, true, target)
		lateral = maxf(lateral, absf(officer.position.x - center.x))
		if block_first_route and not second_car and lateral > 14:
			second_car = Sedan.instantiate()
			second_car.heading = 0
			second_car.position = center + Vector2(signf(officer.position.x - center.x) * 75, 0)
			scene.add_child(second_car)
		if hits[0] > 0:
			break
	check(lateral > 32 and hits[0] > 0, "Officer must round the parked car and land a punch on the far side")
	if block_first_route:
		check(second_car != null, "Another car enters the original detour")
		if second_car:
			second_car.free()
	officer.free()
	car.free()
	target.free()


func check_emergency_driving() -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var trip := Traffic.Trip.new()
	var car: Traffic.Vehicle = Traffic.Cruiser.instantiate()
	car.heading = 0
	car.position = Vector2(-1000, 600)
	scene.add_child(car)
	car.driver_view.assign_officer(42)
	car.show_driver(true)
	trip.car = car
	var siren: AudioStreamPlayer2D = car.get_node("Sprite/Beacon/Siren")
	check(not siren.playing, "Occupied patrol cars are silent before dispatch")
	var target := Vector2(600, 600)
	traffic.assign_response(trip, target)
	for i in 80:
		await physics_frame
		traffic._drive(trip, DT)
	check(siren.playing and car.velocity.length() >= car.drive_speed - 1, "A response reaches vehicle top speed without a lane")
	var pedestrian := Pedestrians.ResidentScene.instantiate()
	pedestrian.position = car.position + Vector2(210, 0)
	scene.add_child(pedestrian)
	var combat: Pedestrians.Combat = pedestrian.get_node("Combat")
	var health := combat.health
	for i in 180:
		await physics_frame
		traffic._drive(trip, DT)
	check(combat.health == health and car.position.x > pedestrian.position.x + 60,
			"The responding cruiser passes a stationary pedestrian without injuring them")
	traffic.release_response(trip)
	check(not siren.playing, "Ending the response silences an occupied cruiser")
	pedestrian.free()
	car.free()
	traffic.free()


func run() -> void:
	root.add_child(scene)
	await check_emergency_driving()
	await check_vehicle_dodge()
	await check_officer_detour(false)
	await check_officer_detour(true)
	var pedestrians := Pedestrians.new()
	var route := Pedestrians.Walkway.new()
	route.points = PackedVector2Array([Vector2(500, 500), Vector2(800, 800)])
	route.length = route.points[0].distance_to(route.points[1])
	route.distances = PackedFloat64Array([0, route.length])
	var first := walker(route, 50, 1)
	var second := walker(route, 170, -1)
	var switches := 0
	for i in 255:
		await physics_frame
		var before := first.actor.facing
		pedestrians._walk(first, DT)
		pedestrians._walk(second, DT)
		if i < 90 and first.actor.facing != before:
			switches += 1
	check(switches <= 1, "Diagonal walking repeatedly changed facing")
	check(first.distance > 145 and second.distance < 75, "Opposing pedestrians failed to pass")
	first.actor.free()
	second.actor.free()
	var follower := walker(route, 30, 1)
	var leader := walker(route, 60, 1)
	leader.speed = 17
	for i in 440:
		await physics_frame
		pedestrians._walk(follower, DT)
		pedestrians._walk(leader, DT)
	check(follower.distance > leader.distance + 20, "Faster pedestrian failed to overtake")
	var around := walker(route, 20, 1)
	var obstruction := StaticBody2D.new()
	var foot_box := CollisionShape2D.new()
	var foot_shape := RectangleShape2D.new()
	foot_shape.size = Vector2(34, 34)
	foot_box.shape = foot_shape
	obstruction.add_child(foot_box)
	obstruction.position = route.sample(80)
	scene.add_child(obstruction)
	for i in 410:
		await physics_frame
		pedestrians._walk(around, DT)
	check(around.distance > 135, "Pedestrian failed to leave the route and rejoin beyond a solid obstacle")
	around.actor.free()
	obstruction.free()
	pedestrians.free()

	var traffic := Traffic.new()
	traffic._game = scene
	var trip := Traffic.Trip.new()
	trip.car = Sedan.instantiate()
	trip.car.heading = 0
	scene.add_child(trip.car)
	trip.lane = Traffic.Lane.new()
	trip.lane.path.add_point(Vector2.ZERO)
	trip.lane.path.add_point(Vector2(1000, 0))
	trip.lane.junction = Vector2(1025, 0)
	trip.lane.length = 1000
	trip.lane.road_edges = Vector2(-19, 19)
	trip.cruise = 80
	var wall := StaticBody2D.new()
	var box := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(58, 25)
	box.shape = shape
	wall.add_child(box)
	wall.position = Vector2(170, 0)
	scene.add_child(wall)
	var excursion := 0.0
	var touched := false
	for i in 720:
		await physics_frame
		traffic._drive(trip, DT)
		excursion = maxf(excursion, absf(trip.car.position.y))
		touched = touched or trip.car.get_slide_collision_count() > 0
	check(excursion > 24 and not touched, "Car failed to bypass on clear ground beyond both road edges")
	check(trip.car.position.x > 350 and absf(trip.car.position.y) < 3, "Car failed to pass and rejoin its lane")
	# Block the adjoining ground as well as the road, then reopen the route.
	trip.car.position = Vector2.ZERO
	trip.car.heading = 0
	trip.car.park()
	shape.size = Vector2(58, 520)
	for i in 260:
		await physics_frame
		traffic._drive(trip, DT)
	check(trip.stopped > 1 and trip.car.position.x < wall.position.x, "Car failed to wait at a closed road")
	wall.free()
	for i in 180:
		await physics_frame
		traffic._drive(trip, DT)
	check(trip.car.position.x > 260, "Car stayed stopped after the road reopened")
	traffic.free()
	if not failed:
		print("Pedestrian passing, officer detours, diagonal facing and vehicle bypass passed.")
	scene.queue_free()
	for i in 4:
		await physics_frame
	quit(int(failed))


func check_vehicle_dodge() -> void:
	var detector := preload("res://world/vehicle_avoidance.gd").new()
	scene.add_child(detector)
	var car := Sedan.instantiate()
	car.heading = 0
	scene.add_child(car)
	var resident := Pedestrians.ResidentScene.instantiate()
	var start := Vector2(136, -3)
	resident.position = start
	scene.add_child(resident)
	var bystander := Pedestrians.ResidentScene.instantiate()
	bystander.position = Vector2(136, 76)
	scene.add_child(bystander)
	var combat: Pedestrians.Combat = resident.get_node("Combat")
	var health := combat.health
	var barrier := StaticBody2D.new()
	var box := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(60, 6)
	box.shape = shape
	barrier.add_child(box)
	barrier.position = start + Vector2(0, -19)
	scene.add_child(barrier)
	for velocity: Vector2 in [Vector2.ZERO, Vector2.LEFT * 180, Vector2.RIGHT * 24]:
		car.velocity = velocity
		for i in 9:
			await physics_frame
		check(resident.position == start, "Parked, retreating and crawling cars do not trigger a dodge")
	car.velocity = Vector2.RIGHT * 180
	var ran := false
	var cleared := false
	for i in 150:
		await physics_frame
		car.drive(Vector2.RIGHT, scene._map_bounds, DT, true)
		ran = ran or resident._running
		if car.position.x < start.x - 32 and resident.position.y > 20:
			cleared = true
	check(ran and cleared and combat.health == health, "Resident runs to the open side before the bumper arrives")
	check(bystander.position == Vector2(136, 76), "Passing traffic does not alarm pedestrians outside its path")
	check(not combat.busy() and resident.position.distance_to(start) < 1, "Resident resumes the original route after the car passes")
	detector.free()
	barrier.free()
	car.free()
	resident.free()
	bystander.free()
