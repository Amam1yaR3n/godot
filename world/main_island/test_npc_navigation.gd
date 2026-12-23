extends SceneTree

const Pedestrians := preload("res://world/main_island/pedestrians.gd")
const Traffic := preload("res://world/main_island/traffic.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const DT := 1.0 / 60.0

class TestWorld extends Node2D:
	var _shop: Node2D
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
	var car: Traffic.Vehicle = (load(Traffic.CRUISER_PATH) as PackedScene).instantiate()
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
	await check_tow_access()
	await check_vehicle_dodge(Pedestrians.ResidentScene)
	await check_vehicle_dodge(Pedestrians.OfficerScene)
	await check_dodge_at_speed(false, 0.70, false)
	await check_dodge_at_speed(true, 0.46, false)
	await check_dodge_at_speed(true, 0.70, true)
	await check_group_dodge()
	await check_meeting(true, false)
	await check_meeting(false, true)
	await check_meeting(true, true, true)
	await check_player_priority(false, false)
	await check_player_priority(true, false)
	await check_player_priority(true, true)
	await check_player_priority(false, true)
	await check_stalled_junction()
	await check_three_car_gridlock(Sedan, Sedan, Sedan)
	await check_three_car_gridlock(preload("res://vehicles/ferrari_f40/FerrariF40.tscn"),
			preload("res://vehicles/lamborghini_countach/LamborghiniCountach.tscn"), preload("res://vehicles/delivery_van/DeliveryVan.tscn"))
	await check_blocked_reverse()
	await check_conflicting_junction_turn()
	await check_breakaway_detour(false)
	await check_breakaway_detour(true)
	await check_blocked_lane_detour()
	await check_narrow_passage(false)
	await check_narrow_passage(true)
	await check_close_prop_runup()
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
	# The slower walker hands its actual stride to the avoidance controller.
	await physics_frame
	var before_dodge := leader.actor.position
	var combat: Pedestrians.Combat = leader.actor.get_node("Combat")
	check(combat.dodge_vehicle(Vector2.UP * 40, Vector2.DOWN * 40, Vector2.RIGHT, 1.0),
			"The walking resident has room to step aside")
	await physics_frame
	var first_dodge_speed := before_dodge.distance_to(leader.actor.position) / DT
	check(first_dodge_speed > leader.speed and first_dodge_speed < leader.speed + 4,
			"A slow walker accelerates from its own pace on the first evasive step")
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

	# The parked row covers even the furthest point in the local rejoin scan.
	var sidewalk := Pedestrians.Walkway.new()
	sidewalk.points = PackedVector2Array([Vector2(800, -900), Vector2(1600, -900)])
	sidewalk.length = 800
	sidewalk.distances = PackedFloat64Array([0, 800])
	var along := walker(sidewalk, 10, 1)
	var fence := solid_barrier(sidewalk.sample(290), Vector2(490, 42))
	var left_walk := false
	for tick in 1800:
		pedestrians._walk(along, DT)
		left_walk = left_walk or absf(along.actor.position.y + 900) > 22
		if along.distance > 610 and along.detour_end < 0:
			break
	check(left_walk and along.distance > 610 and absf(along.actor.position.y + 900) < 2 and along.direction == 1,
			"Pedestrian follows open ground past a long blocked sidewalk and rejoins ahead: %s" % along.actor.position)
	along.actor.free()
	fence.free()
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


func check_vehicle_dodge(pedestrian_scene: PackedScene) -> void:
	var detector := preload("res://world/vehicle_avoidance.gd").new()
	scene.add_child(detector)
	var car := Sedan.instantiate()
	car.heading = 0
	scene.add_child(car)
	var resident: CharacterRig = pedestrian_scene.instantiate()
	if resident.has_node("Stroll"):
		resident.get_node("Stroll").process_mode = Node.PROCESS_MODE_DISABLED
	var start := Vector2(208, -3)
	resident.position = start
	scene.add_child(resident)
	var bystander := Pedestrians.ResidentScene.instantiate()
	var bystander_start := Vector2(start.x, 76)
	bystander.position = bystander_start
	scene.add_child(bystander)
	var combat: Pedestrians.Combat = resident.get_node("Combat")
	combat.vehicle_reaction_time = 0.52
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
		for i in 38:
			await physics_frame
		check(resident.position == start, "Parked, retreating and crawling cars do not trigger a dodge")
	# Replacing a brief threat with another approaching car starts a fresh reaction.
	var passing := Sedan.instantiate()
	passing.heading = 0
	passing.position = Vector2(55, 0)
	scene.add_child(passing)
	passing.velocity = Vector2.RIGHT * passing.drive_speed
	for i in 16:
		await physics_frame
	check(resident.position == start and not combat.busy(), "A brief approach leaves the pedestrian on their route")
	passing.free()
	car.velocity = Vector2.RIGHT * car.drive_speed * car.cruise_speed_ratio
	var ran := false
	var cleared := false
	var previous := resident.position
	var first_speed := 0.0
	var peak_speed := 0.0
	for i in 210:
		await physics_frame
		car.drive(Vector2.RIGHT, scene._map_bounds, DT)
		var speed := resident.position.distance_to(previous) / DT
		previous = resident.position
		if speed > 0.0 and first_speed == 0.0:
			first_speed = speed
			var reaction := (i + 1) * DT
			check(reaction >= combat.vehicle_reaction_time and reaction <= combat.vehicle_reaction_time + 0.15,
					"The pedestrian waits for their own reaction time before stepping aside")
			check(not resident._running, "The first evasive step uses the walking gait")
		peak_speed = maxf(peak_speed, speed)
		ran = ran or resident._running
		if car.position.x < start.x - 32 and resident.position.y > 20:
			cleared = true
	check(first_speed > 0.0 and first_speed < 36 and peak_speed > first_speed + 24 and peak_speed < 90,
			"The resident builds up speed from a walk to a moderate evasive run")
	check(ran and cleared and combat.health == health, "Resident runs to the open side before the bumper arrives")
	check(bystander.position == bystander_start, "Passing traffic does not alarm pedestrians outside its path")
	check(not combat.busy() and resident.position.distance_to(start) < 1, "Resident resumes the original route after the car passes")
	detector.free()
	barrier.free()
	car.free()
	resident.free()
	bystander.free()


func check_dodge_at_speed(full_speed: bool, reaction: float, expect_hit: bool) -> void:
	var detector := preload("res://world/vehicle_avoidance.gd").new()
	scene.add_child(detector)
	var car := Sedan.instantiate()
	car.heading = 0
	car.velocity = Vector2.RIGHT * car.drive_speed * (1.0 if full_speed else car.cruise_speed_ratio)
	scene.add_child(car)
	var resident := Pedestrians.ResidentScene.instantiate()
	resident.position = Vector2(540, -3)
	scene.add_child(resident)
	var combat := resident.get_node("Combat") as Pedestrians.Combat
	combat.vehicle_reaction_time = reaction
	var health := combat.health
	for i in 270:
		await physics_frame
		car.drive(Vector2.RIGHT, scene._map_bounds, DT, full_speed)
		if car.position.x > 600:
			break
	check(car.position.x > 600 and (combat.health < health) == expect_hit,
			"Sedan pass at full_speed=%s, reaction=%.2f, expected hit=%s" % [full_speed, reaction, expect_hit])
	detector.free()
	resident.free()
	car.free()


func check_group_dodge() -> void:
	var detector := preload("res://world/vehicle_avoidance.gd").new()
	scene.add_child(detector)
	var car := Sedan.instantiate()
	car.heading = 0
	car.velocity = Vector2.RIGHT * car.drive_speed
	scene.add_child(car)
	var residents: Array[CharacterRig] = []
	var first_steps: Dictionary[CharacterRig, int] = {}
	seed(7531)
	for i in 6:
		var resident: CharacterRig = Pedestrians.ResidentScene.instantiate()
		resident.position = Vector2(190 + 17 * i, -3)
		scene.add_child(resident)
		residents.append(resident)
	for tick in 46:
		await physics_frame
		car.drive(Vector2.RIGHT, scene._map_bounds, DT, true)
		for resident in residents:
			if not first_steps.has(resident) and absf(resident.position.y + 3) > 0.01:
				first_steps[resident] = tick
				var combat := resident.get_node("Combat") as Pedestrians.Combat
				check(absf(tick * DT - combat.vehicle_reaction_time) <= 2 * DT,
						"Each pedestrian steps aside on their own reaction deadline")
				check(not resident._running, "Each pedestrian begins dodging at a walk")
	var ticks := first_steps.values()
	check(ticks.size() == residents.size() and ticks.max() - ticks.min() >= 5,
			"Pedestrians facing the same car start on different physics frames")
	for resident in residents:
		resident.free()
	car.free()
	detector.free()


func meeting_trip(traffic: Traffic, sign_x: float) -> Traffic.Trip:
	var trip := Traffic.Trip.new()
	trip.car = Sedan.instantiate()
	trip.car.heading = 0 if sign_x > 0 else 4
	trip.car.position = Vector2(-140 * sign_x, 0)
	trip.cruise = 82
	trip.car.velocity = Vector2.RIGHT * sign_x * trip.cruise
	scene.add_child(trip.car)
	trip.lane = Traffic.Lane.new()
	trip.lane.path.add_point(Vector2(-950 * sign_x, 0))
	trip.lane.junction = Vector2(950 * sign_x, 0)
	trip.lane.path.add_point(trip.lane.junction)
	trip.lane.length = 1900
	trip.lane.road_edges = Vector2(-12, 12)
	traffic.trips[trip.car] = trip
	return trip


func check_meeting(both_ai: bool, block_right: bool, block_left := false) -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var east := meeting_trip(traffic, 1)
	var west := meeting_trip(traffic, -1)
	east.driver_seed = 75
	west.driver_seed = 75
	if both_ai and not block_right:
		west.car.position.y = 50
		await physics_frame
		check(not traffic._find_oncoming(east), "Oncoming cars in separate lanes keep their course")
		west.car.position.y = 0
		west.car.velocity = Vector2.RIGHT * 40
		await physics_frame
		check(not traffic._find_oncoming(east), "A slower car ahead is handled by normal following")
		west.car.velocity = Vector2.LEFT * west.cruise
	if not both_ai:
		traffic.trips.erase(west.car) # A player car is also visible to the driver.
	var barrier := StaticBody2D.new()
	var opposite_barrier: StaticBody2D
	if block_right:
		var collider := CollisionShape2D.new()
		var shape := RectangleShape2D.new()
		shape.size = Vector2(750, 14)
		collider.shape = shape
		barrier.add_child(collider)
		barrier.position.y = 31
		scene.add_child(barrier)
		if block_left:
			opposite_barrier = barrier.duplicate()
			opposite_barrier.position.y = -31
			scene.add_child(opposite_barrier)
	var east_offset := 0.0
	var west_offset := 0.0
	var first_turn := -1
	var speed_before_turn := east.car.velocity.length()
	var peak_turn := 0.0
	var peak_return_turn := 0.0
	var merging_time := 0.0
	var hit := false
	for tick in (650 if block_left else 340):
		await physics_frame
		if block_left and tick == 200:
			check(first_turn < 0 and not hit and east.car.position.x < west.car.position.x and east.car.velocity.length() < 6,
					"Traffic brakes when neither side has room")
			opposite_barrier.free()
			barrier.free()
		var heading_before := east.car._travel_angle
		traffic._drive(east, DT)
		if both_ai:
			traffic._drive(west, DT)
		else:
			west.car.drive(Vector2.LEFT * west.cruise / (west.car.drive_speed * west.car.cruise_speed_ratio), scene._map_bounds, DT)
		if east.passing_path and first_turn < 0:
			first_turn = tick
		elif first_turn < 0:
			speed_before_turn = east.car.velocity.length()
		var turn_rate := absf(angle_difference(heading_before, east.car._travel_angle)) / DT
		peak_turn = maxf(peak_turn, turn_rate)
		if east.car.position.x > west.car.position.x:
			peak_return_turn = maxf(peak_return_turn, turn_rate)
			if absf(east.car.position.y) > 2 and east.car.velocity.y * east.car.position.y < -10:
				merging_time += DT
		east_offset = maxf(east_offset, -east.car.position.y if block_right else east.car.position.y)
		west_offset = maxf(west_offset, -west.car.position.y)
		hit = hit or east.car.get_slide_collision_count() > 0 or west.car.get_slide_collision_count() > 0
	if block_left:
		check(first_turn >= 200, "Waiting drivers find a path after the passage reopens")
	else:
		check(first_turn >= 18 and first_turn < 50, "Drivers react to a sustained head-on threat")
		check(speed_before_turn < 0.85 * east.cruise, "Drivers ease off before steering out")
		check(peak_turn < deg_to_rad(95) and peak_return_turn < deg_to_rad(55) and merging_time > 1.4,
				"The car eases around the obstacle and settles into its lane without a steering snap")
		check(east_offset > 20 and (not both_ai or west_offset > 20), "Oncoming traffic passes beyond the lane on clear ground")
	check(not hit and east.car.position.x > west.car.position.x + 150, "Opposing cars pass without contact")
	check(absf(east.car.position.y) < 3 and absf(west.car.position.y) < 3, "Traffic returns to the original lane")
	if is_instance_valid(barrier):
		barrier.free()
	east.car.free()
	west.car.free()
	traffic.free()


func check_player_priority(driving: bool, stopped: bool) -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var trip := meeting_trip(traffic, 1)
	var player: CharacterBody2D = Sedan.instantiate() if driving else preload("res://characters/CharacterRig.tscn").instantiate()
	if player is Traffic.Vehicle:
		player.heading = 2
	scene.add_child(player)
	player.position = Vector2(-30, 0 if stopped else -82)
	traffic._player_body = player
	var speed := 0.0 if stopped else 72.0
	var yielded := false
	var touched := false
	for tick in 420:
		await physics_frame
		player.position.y += speed * DT
		traffic._player_motion = Vector2.DOWN * speed
		traffic._drive(trip, DT)
		yielded = yielded or trip.yielding_to_pedestrian or trip.passing_path != null or trip.bypass != null
		touched = touched or trip.car._solid_contacts.has(player.get_instance_id()) or trip.car.test_move(
				trip.car.global_transform, Vector2.ZERO, null, 0.08, true)
		if trip.car.position.x > 104:
			break
	check(yielded and not touched and trip.car.position.x > 104,
			"NPC yields to the player then proceeds (driving %s, stopped %s)" % [driving, stopped])
	player.free()
	trip.car.free()
	traffic.free()


func check_breakaway_detour(hard_left: bool) -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var trip := meeting_trip(traffic, 1)
	var blocker := Sedan.instantiate()
	blocker.position = Vector2(30, 0)
	blocker.heading = 4
	scene.add_child(blocker)
	traffic._player_body = blocker
	var drum: StaticBody2D = preload("res://street_props/old_street/ConstructionDrum.tscn").instantiate()
	drum.position = Vector2(0, 32)
	scene.add_child(drum)
	var wall := solid_barrier(Vector2(0, -32 if hard_left else -140), Vector2(600, 16))
	var touched := false
	var took_detour := false
	for tick in 650:
		await physics_frame
		traffic._drive(trip, DT)
		took_detour = took_detour or trip.passing_path != null or trip.bypass != null
		touched = touched or trip.car._solid_contacts.has(blocker.get_instance_id()) or trip.car._solid_contacts.has(wall.get_instance_id())
		if trip.car.position.x > 150:
			break
	check(took_detour and not touched and trip.car.position.x > 150 and (drum.collision_layer == 0) == hard_left,
			"NPC prefers a clear side and can physically knock down a drum on the only detour (left blocked %s, end %s, drum %s, hit %s)" % [hard_left,trip.car.position,drum.collision_layer,touched])
	trip.car.free()
	blocker.free()
	drum.free()
	wall.free()
	traffic.free()

func check_stalled_junction() -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var trip := meeting_trip(traffic, 1)
	trip.lane.path.set_point_position(1, Vector2.ZERO)
	trip.lane.junction = Vector2.ZERO
	trip.lane.length = trip.lane.path.get_baked_length()
	trip.lane.exits = [0]
	var outgoing := Traffic.Lane.new()
	outgoing.path.add_point(Vector2(8, 14))
	outgoing.junction = Vector2(8, 900)
	outgoing.path.add_point(outgoing.junction)
	outgoing.length = outgoing.path.get_baked_length()
	traffic._lanes.append(outgoing)
	var blocker := Sedan.instantiate()
	blocker.position = Vector2.ZERO
	blocker.heading = 1
	scene.add_child(blocker)
	for tick in 850:
		await physics_frame
		traffic._drive(trip, DT)
		if trip.car.position.y > 180:
			break
	check(trip.lane == outgoing and trip.car.position.y > 180 and absf(trip.car.position.x-8) < 12
			and blocker.position.is_equal_approx(Vector2.ZERO), "Car rounds a stalled vehicle at the junction and continues on the outgoing lane: %s" % trip.car.position)
	blocker.free()
	trip.car.free()
	traffic.free()

func junction_trip(traffic: Traffic, position: Vector2, heading: int, end: Vector2, junction: Vector2, model: PackedScene = Sedan) -> Traffic.Trip:
	var trip := Traffic.Trip.new()
	trip.car = model.instantiate()
	trip.cruise = 82.0
	trip.lane = Traffic.Lane.new()
	traffic.trips[trip.car] = trip
	var forward := Vector2.from_angle(heading * PI / 4)
	trip.car.position = position
	trip.car.heading = heading
	scene.add_child(trip.car)
	trip.lane.path.add_point(position - forward * 600.0)
	trip.lane.path.add_point(end)
	trip.lane.length = trip.lane.path.get_baked_length()
	trip.lane.junction = junction
	var outgoing := Traffic.Lane.new()
	outgoing.path.add_point(end + forward * 32.0)
	outgoing.junction = end + forward * 1600.0
	outgoing.path.add_point(outgoing.junction)
	outgoing.length = outgoing.path.get_baked_length()
	trip.lane.exits = [traffic._lanes.size()]
	traffic._lanes.append(outgoing)
	return trip


func check_three_car_gridlock(sports_car: PackedScene, coupe: PackedScene, van_model: PackedScene) -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var junction := Vector2(24, -6)
	var east := junction_trip(traffic, Vector2.ZERO, 0, Vector2(24, 0), junction, sports_car)
	var diagonal := junction_trip(traffic, Vector2(70.5, -9), 3, Vector2(-67, 25), junction, coupe)
	var van := junction_trip(traffic, Vector2(-30, -49), 0, Vector2(45, -49), junction, van_model)
	# Put the bumpers one pixel apart, using the actual models' hulls.
	diagonal.car.position.x = 150.0
	await physics_frame
	var hit := KinematicCollision2D.new()
	var approaching := diagonal.car.test_move(diagonal.car.global_transform, Vector2.LEFT * 160.0, hit)
	check(approaching and hit.get_collider() == east.car, "The angled car approaches the sports car")
	diagonal.car.position += hit.get_travel() + Vector2.RIGHT
	var start_x := diagonal.car.position.x
	var saw_reverse := false
	var van_passed_waiting_pair := false
	var contact := false
	for tick in 1500:
		await physics_frame
		for trip: Traffic.Trip in [east, diagonal, van]:
			traffic._drive(trip, DT)
			contact = contact or not trip.car._solid_contacts.is_empty()
		saw_reverse = saw_reverse or diagonal.car.position.x > start_x + 8 or east.car.position.x < -8
		van_passed_waiting_pair = van_passed_waiting_pair or (van.car.position.x > 0 and east.car.position.x < 6)
		if diagonal.car.position.x < -130 and east.car.position.x > 170 and van.car.position.x > 170:
			break
	check(saw_reverse and van_passed_waiting_pair and not contact, "A driver reverses and the third car starts through a clear lane without hitting the pair")
	check(diagonal.car.position.x < -130 and east.car.position.x > 170 and van.car.position.x > 170, "All three drivers leave the junction")
	for trip: Traffic.Trip in [east, diagonal, van]:
		trip.car.free()
	traffic.free()


func check_blocked_reverse() -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var east := meeting_trip(traffic, 1)
	var west := meeting_trip(traffic, -1)
	east.car.position = Vector2(-36, 0)
	west.car.position = Vector2(36, 0)
	east.car.velocity = Vector2.ZERO
	west.car.velocity = Vector2.ZERO
	var east_wall := solid_barrier(Vector2(-89, 0), Vector2(10, 52))
	var west_wall := solid_barrier(Vector2(89, 0), Vector2(10, 52))
	var waiting := true
	var reversed := false
	var interrupted := false
	var contact := false
	for tick in 600:
		await physics_frame
		if tick == 180:
			# Leave only the lower-ID driver's rear free.
			east_wall.free()
		for trip: Traffic.Trip in [west, east]:
			traffic._drive(trip, DT)
			contact = contact or not trip.car._solid_contacts.is_empty()
		if tick < 180:
			waiting = waiting and east.car.position.x >= -36.1 and west.car.position.x <= 36.1
		elif not reversed and east.car.position.x < -46:
			reversed = true
			east_wall = solid_barrier(east.car.position + Vector2(-58, 0), Vector2(10, 52))
		elif reversed and east.reverse_left <= 0.0:
			interrupted = true
			break
	check(waiting and reversed and interrupted and not contact, "Blocked rears hold; the available driver reverses and stops for a new obstacle")
	if is_instance_valid(east_wall):
		east_wall.free()
	west_wall.free()
	east.car.free()
	west.car.free()
	traffic.free()


func check_conflicting_junction_turn() -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var owner := junction_trip(traffic, Vector2(22, 30), 0, Vector2(75, 30), Vector2.ZERO)
	var waiting := junction_trip(traffic, Vector2(-80, -45), 0, Vector2(-18, -45), Vector2.ZERO)
	var exit_lane := traffic._lanes[waiting.lane.exits[0]]
	exit_lane.path.set_point_position(0, Vector2(22, -4))
	exit_lane.path.set_point_position(1, Vector2(22, 900))
	exit_lane.length = exit_lane.path.get_baked_length()
	await physics_frame
	traffic._enter_junction(owner)
	owner.crossing_idle = 5.0
	check(not traffic._enter_junction(waiting) and owner.crossing == Vector2.ZERO, "A clear approach must still wait if the turn or exit is occupied")
	owner.car.position = Vector2(110, 40)
	await physics_frame
	waiting.junction_probe_in = 0.0
	check(traffic._enter_junction(waiting) and not owner.crossing.is_finite(), "The same turn acquires the stalled reservation when the exit clears")
	owner.car.free()
	waiting.car.free()
	traffic.free()


func solid_barrier(at: Vector2, size: Vector2) -> StaticBody2D:
	var wall := StaticBody2D.new()
	var collision := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = size
	collision.shape = shape
	wall.add_child(collision)
	wall.position = at
	scene.add_child(wall)
	return wall


func check_blocked_lane_detour() -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var trip := meeting_trip(traffic, 1)
	var center := solid_barrier(Vector2(0, -92), Vector2(45, 200))
	var edge := solid_barrier(Vector2(0, 63), Vector2(600, 10))
	var drum := preload("res://street_props/old_street/ConstructionDrum.tscn").instantiate() as StaticBody2D
	drum.position = Vector2(0, 34)
	scene.add_child(drum)
	var backstop := solid_barrier(Vector2(25, 34), Vector2(6, 30))
	await physics_frame
	var probe := trip.car.global_transform
	probe.origin = Vector2(-90, 34)
	var ignored: Array[RID] = []
	check(traffic._detour_blocked(trip.car, probe, Vector2(160, 0), trip.cruise, ignored, 2.0)
			and ignored.has(drum.get_rid()) and drum.collision_layer != 0,
			"Planning sees the solid wall behind a breakable drum and leaves the drum intact")
	backstop.free()
	var hit_wall := false
	var planned := false
	for tick in 670:
		await physics_frame
		traffic._drive(trip, DT)
		planned = planned or (trip.bypass != null and trip.bypass.has_meta(&"breakaway"))
		hit_wall = hit_wall or trip.car._solid_contacts.has(center.get_instance_id()) or trip.car._solid_contacts.has(edge.get_instance_id())
		if trip.car.position.x > 190:
			break
	check(planned and drum.collision_layer == 0 and not hit_wall and trip.car.position.x > 190 and absf(trip.car.position.y) < 8,
			"The lane detour passes the soft barricade and rejoins without striking the walls: %s" % trip.car.position)
	drum.free()
	center.free()
	edge.free()
	trip.car.free()
	traffic.free()

# No side shift fits between these walls. The only exit runs through two
# physical props, the second of which needs more speed than ordinary cruising.
func check_narrow_passage(hard_backstop: bool) -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var trip := meeting_trip(traffic, 1)
	trip.cruise = 65
	trip.car.velocity = Vector2.ZERO
	var upper := solid_barrier(Vector2(0, -19), Vector2(600, 8))
	var lower := solid_barrier(Vector2(0, 19), Vector2(600, 8))
	var drum := preload("res://street_props/old_street/ConstructionDrum.tscn").instantiate() as StaticBody2D
	drum.position = Vector2(-70, 0)
	scene.add_child(drum)
	var post := preload("res://street_props/removable_bollards/RemovablePost.tscn").instantiate() as StaticBody2D
	post.position = Vector2(-9, 0)
	scene.add_child(post)
	var lamp := preload("res://street_props/StreetLamp.tscn").instantiate() as StaticBody2D
	lamp.position = Vector2(60, 0)
	scene.add_child(lamp)
	var wall: StaticBody2D
	if hard_backstop:
		wall = solid_barrier(Vector2(-26, 0), Vector2(6, 30))
	var contacted_wall := false
	for tick in 460:
		await physics_frame
		traffic._drive(trip, DT)
		contacted_wall = contacted_wall or trip.car._solid_contacts.has(upper.get_instance_id()) or trip.car._solid_contacts.has(lower.get_instance_id())
		if trip.car.position.x > 142:
			break
	if hard_backstop:
		check(drum.collision_layer != 0 and post.collision_layer != 0 and trip.car.position.x < drum.position.x,
				"Leave the drum intact when the corridor behind it is sealed")
		wall.free()
	else:
		check(drum.collision_layer == 0 and post.collision_layer == 0 and lamp.collision_layer == 0 and not contacted_wall and trip.car.position.x > 142,
				"From rest NPC must clear the drum, removable post and street lamp and leave the narrow passage: %s, drum %s, post %s" % [trip.car.position, drum.collision_layer, post.collision_layer])
	lamp.free()
	drum.free()
	post.free()
	upper.free()
	lower.free()
	trip.car.free()
	traffic.free()

func check_close_prop_runup() -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var trip := meeting_trip(traffic, 1)
	trip.car.velocity = Vector2.ZERO
	var start := trip.car.position
	var upper := solid_barrier(start + Vector2(0, -19), Vector2(600, 8))
	var lower := solid_barrier(start + Vector2(0, 19), Vector2(600, 8))
	var post := preload("res://street_props/removable_bollards/RemovablePost.tscn").instantiate() as StaticBody2D
	post.position = start + Vector2(42, 0)
	scene.add_child(post)
	var pedestrian := Pedestrians.ResidentScene.instantiate()
	pedestrian.position = start - Vector2(46, 0)
	scene.add_child(pedestrian)
	var backed := 0.0
	for tick in 540:
		await physics_frame
		traffic._drive(trip, DT)
		backed = maxf(backed, start.x - trip.car.position.x)
		if tick == 100:
			check(backed < 1 and post.collision_layer != 0 and pedestrian.position.is_equal_approx(start - Vector2(46, 0)),
					"Driver cannot reverse into a pedestrian to make space")
			pedestrian.free()
		if trip.car.position.x > start.x + 140:
			break
	check(backed > 8 and post.collision_layer == 0 and trip.car.position.x > start.x + 140,
			"Once the rear clears, the stopped driver backs up, breaks the post and continues: backed %s, end %s, post %s" % [backed, trip.car.position, post.collision_layer])
	post.free()
	upper.free()
	lower.free()
	trip.car.free()
	traffic.free()

func check_tow_access() -> void:
	var traffic := Traffic.new()
	traffic._game = scene
	var trip := Traffic.Trip.new()
	trip.car = preload("res://vehicles/flatbed_tow/FlatbedTow.tscn").instantiate()
	trip.car.position = Vector2(-140, 0)
	trip.car.heading = 0
	scene.add_child(trip.car)
	trip.on_tow_duty = true
	traffic.assign_response(trip, Vector2(160, 0))
	var upper := solid_barrier(Vector2(0, -22), Vector2(900, 8))
	var lower := solid_barrier(Vector2(0, 22), Vector2(900, 8))
	var drum := preload("res://street_props/old_street/ConstructionDrum.tscn").instantiate() as StaticBody2D
	scene.add_child(drum)
	for tick in 720:
		await physics_frame
		traffic._drive(trip, DT)
		if trip.car.position.x > 145:
			break
	check(drum.collision_layer == 0 and trip.car.position.x > 145, "A dispatched flatbed physically clears a breakable-only approach: %s" % trip.car.position)
	drum.free()
	upper.free()
	lower.free()
	trip.car.free()
	traffic.free()
