extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_traffic.gd.

const Game := preload("res://world/main_island/island_game.gd")
const Resident := preload("res://characters/crowd/resident.gd")
const Vehicle := preload("res://vehicles/hatchback/drivable_hatchback.gd")

var game: Game
var failed := false


func _initialize() -> void:
	call_deferred("_run")


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func tick(frames: int) -> void:
	for i in frames:
		await physics_frame


func key(pressed: bool, echo := false) -> void:
	var event := InputEventKey.new()
	event.keycode = KEY_E
	event.physical_keycode = KEY_E
	event.pressed = pressed
	event.echo = echo
	root.push_input(event)


func tap() -> void:
	key(true)
	key(false)


func click_at(point: Vector2) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = point
	event.pressed = true
	root.push_input(event, true)
	event.pressed = false
	root.push_input(event, true)


func approach(car: Vehicle) -> void:
	game.player.position = car.exit_position(game.player, game._player_bounds)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()


# Keep exercising the normal weighted spawn when the fleet composition changes.
func seed_traffic_model(scene: PackedScene) -> bool:
	var rng := RandomNumberGenerator.new()
	for value in 100000:
		rng.seed = value
		var index := rng.rand_weighted(Game.Traffic.Fleet._traffic_weights)
		if Game.Traffic.Fleet.MODELS[index][0] == scene.resource_path:
			game.traffic._rng.seed = value
			return true
	check(false, "No traffic seed selects %s" % scene.resource_path)
	return false


func check_cruiser_driver() -> void:
	if not seed_traffic_model(load(Game.Traffic.CRUISER_PATH)):
		return
	var lane = game.traffic._lanes[0]
	var point: Vector2 = lane.path.sample_baked(600)
	if not game.traffic._spawn([lane, 600, point]):
		check(false, "The cruiser could not spawn on the test lane")
		return
	var car: Vehicle = game.traffic.trips.keys().back()
	var cabin := car.driver_view as Game.Traffic.CruiserDriver
	check(cabin != null, "Expected a cruiser from the seeded traffic fleet")
	if not cabin:
		return
	var officer := cabin.officer
	var passenger := cabin.passenger
	var seated := cabin.texture
	var appearance := officer.fall_parts_texture
	approach(car)
	game._board_vehicle(car)
	game._finish_struggle(false)
	check(cabin.officer == officer and cabin.texture == seated, "Lost struggle replaced the police driver")
	await tick(36)
	approach(car)
	game._board_vehicle(car)
	game._finish_struggle(true)
	var walkers: Array = game.get_node("Pedestrians").active.filter(func(w): return w.actor == officer)
	var crimes: Array = game.get_node("Wanted").pending_crimes
	check(crimes.size() == 1 and crimes[0].severity == 2 and crimes[0].delay >= 2.0 and crimes[0].delay <= 4.0,
			"A successful carjacking schedules a single delayed two-star alert")
	check(walkers.size() == 1 and officer.ejecting(), "Cruiser ejected a different NPC")
	check(not walkers.is_empty() and walkers[0].is_officer and walkers[0].appearance_seed == officer.appearance_seed
		and officer.fall_parts_texture == appearance, "Expelled officer lost their identity")
	if passenger:
		check(passenger.is_inside_tree() and passenger.ejecting() and not cabin.passenger, "The passenger also exits the stolen cruiser")
	check(cabin.texture != null and cabin.texture != seated and cabin.officer == null, "Police driver remained inside after transfer")
	game._leave_vehicle(car.exit_position(game.player, game._player_bounds))


func check_special_rider_crashes(truck: Vehicle, at: Vector2) -> void:
	var horse: Vehicle = preload("res://vehicles/red_hare/RedHare.tscn").instantiate()
	horse.heading = 0
	horse.position = at
	game.get_node("Objects").add_child(horse)
	game._board_vehicle(horse)
	truck.park()
	truck.position = at + Vector2(85, 0)
	var before := truck.condition.health
	horse.velocity = Vector2.RIGHT * horse.drive_speed
	for i in 45:
		await physics_frame
		if truck.condition.health < before:
			break
	check(truck.condition.health < before and horse.condition.health == horse.condition.max_health
			and game._driving and game.car == horse and not game.player.ejecting(),
			"Red Hare hits a truck at speed and keeps its player rider")
	if game._driving:
		game._leave_vehicle(horse.exit_position(game.player, game._player_bounds))
	horse.free()

	truck.park()
	var lane := Game.Traffic.Lane.new()
	lane.path.add_point(at + Vector2(0, 125))
	lane.path.add_point(at + Vector2(600, 125))
	lane.length = lane.path.get_baked_length()
	var point := lane.path.sample_baked(0)
	if not seed_traffic_model(preload("res://vehicles/hell_cycle/HellCycle.tscn")):
		return
	var trip := game.traffic._spawn([lane, 0, point])
	check(trip != null and trip.car.condition.model == "hell_cycle", "Random traffic can roll a Hell Cycle")
	if not trip:
		return
	truck.position = point - Vector2(95, 0)
	truck.velocity = Vector2.RIGHT * truck.drive_speed
	before = truck.condition.health
	for i in 50:
		await physics_frame
		truck.drive(Vector2.RIGHT, game._map_bounds, 1.0 / 60.0, true)
		if truck.condition.health < before:
			break
	check(truck.condition.health < before and trip.occupied_by_npc() and trip.car.driver_view.visible,
			"A speeding truck hits the Hell Cycle without ejecting its NPC rider")
	truck.park()
	game.traffic.trips.erase(trip.car)
	trip.car.free()


func check_rider_crashes() -> void:
	game._leave_vehicle(game.car.exit_position(game.player, game._player_bounds))
	game.traffic.set_physics_process(false)
	var origin := game._map_bounds.position + Vector2(500, 500)
	var truck: Vehicle = preload("res://vehicles/tipper_truck/TipperTruck.tscn").instantiate()
	truck.heading = 0
	truck.position = origin
	game.get_node("Objects").add_child(truck)
	var bike: Vehicle = preload("res://vehicles/dirt_bike/DirtBike.tscn").instantiate()
	bike.heading = 0
	bike.position = origin - Vector2(95, 0)
	game.get_node("Objects").add_child(bike)
	game._board_vehicle(bike, true)
	bike.velocity = Vector2.RIGHT * bike.drive_speed
	for i in 45:
		await physics_frame
		if bike.velocity.x < 0:
			break
	check(bike.velocity.x < 0 and game._driving and not game.player.ejecting()
			and game.camera.vehicle == bike and bike.driver_view.visible,
			"The motorcycle rebounds and the player stays in the saddle")
	var impact := bike.position
	await tick(100)
	var rebound := impact.x - bike.position.x
	check(rebound > 2 and rebound < 30 and bike.velocity.is_zero_approx(),
			"The player motorcycle recoils a short distance and settles")
	game._leave_vehicle(bike.exit_position(game.player, game._player_bounds))
	bike.free()
	truck.park()
	var cycle: Vehicle = preload("res://vehicles/beach_cruiser/BeachCruiser.tscn").instantiate()
	cycle.heading = 0
	cycle.position = origin + Vector2(0, 100)
	game.get_node("Objects").add_child(cycle)
	var rear_hit_start := cycle.position
	truck.position = cycle.position - Vector2(105, 0)
	truck.heading = 0
	game._board_vehicle(cycle, true)
	truck.velocity = Vector2.RIGHT * truck.drive_speed
	for i in 70:
		await physics_frame
		truck.drive(Vector2.RIGHT, game._map_bounds, 1.0 / 60.0, true)
		if cycle.velocity.x > 0:
			break
	check(cycle.velocity.x > 0 and game._driving and not game.player.ejecting()
			and game.camera.vehicle == cycle and cycle.driver_view.visible,
			"A rear impact pushes the bicycle and the player stays in the saddle")
	truck.park()
	await tick(100)
	rebound = cycle.position.x - rear_hit_start.x
	check(rebound > 1 and rebound < 30 and cycle.velocity.is_zero_approx(),
			"The stationary player bicycle also recoils without being launched")
	game._leave_vehicle(cycle.exit_position(game.player, game._player_bounds))
	cycle.free()
	await check_special_rider_crashes(truck, origin + Vector2(0, 420))

	var lane := Game.Traffic.Lane.new()
	lane.path = Curve2D.new()
	lane.path.add_point(origin + Vector2(0, 200))
	lane.path.add_point(origin + Vector2(600, 200))
	lane.length = lane.path.get_baked_length()
	game.traffic._rng.seed = 4 # Beach cruiser.
	var trip := game.traffic._spawn([lane, 0.0, lane.path.sample_baked(0)])
	check(trip != null and trip.car.is_in_group(&"pedal_cycles"), "Spawn a cyclist on the test lane")
	if not trip:
		return
	var start := trip.car.position
	truck.position = start - Vector2(90, 0)
	for i in 180:
		await physics_frame
		truck.drive(Vector2.RIGHT * 0.24, game._map_bounds, 1.0 / 60.0, true)
	check(not trip.claimed and trip.car.driver_view.visible and trip.car.position.distance_to(start) < 1.0,
			"A slow bumper contact leaves the cyclist on the saddle")
	truck.position = start - Vector2(110, 0)
	truck.velocity = Vector2.RIGHT * truck.drive_speed
	for i in 80:
		await physics_frame
		truck.drive(Vector2.RIGHT, game._map_bounds, 1.0 / 60.0, true)
		if trip.claimed:
			break
	var riders: Array = game.get_node("Pedestrians").active.filter(func(w): return w.appearance_seed == trip.driver_seed)
	check(riders.size() == 1 and riders[0].actor.ejecting() and not trip.car.driver_view.visible,
			"The struck bicycle releases its own traffic rider exactly once")
	await tick(120)
	var npc_slide := trip.car.position.x - start.x
	check(npc_slide > 100 and npc_slide < 180 and trip.car.velocity.is_zero_approx(),
			"The traffic bicycle is thrown clear with reduced force")
	check(riders.size() == 1 and not riders[0].actor.ejecting(), "The traffic cyclist lands")
	# During a takeover both riders share the same vehicle at impact.
	game.traffic._rng.seed = 11
	var point := lane.path.sample_baked(440)
	var occupied := game.traffic._spawn([lane, 440.0, point])
	check(occupied != null and occupied.car.is_in_group(&"motorcycles"), "Spawn an occupied motorcycle")
	if occupied:
		game._board_vehicle(occupied.car, true)
		truck.position = point - Vector2(78, 0)
		truck.velocity = Vector2.RIGHT * truck.drive_speed
		for i in 30:
			await physics_frame
			truck.drive(Vector2.RIGHT, game._map_bounds, 1.0 / 60.0, true)
			if occupied.claimed:
				break
		var thrown: Array = game.get_node("Pedestrians").active.filter(func(w): return w.appearance_seed == occupied.driver_seed)
		check(thrown.size() == 1 and thrown[0].actor.ejecting(), "The NPC motorcyclist falls during the takeover")
		check(game._struggle == null and occupied.claimed and not occupied.contested and game._driving
				and not game.player.ejecting() and occupied.car.driver_view.visible and game.camera.vehicle == occupied.car,
				"The same impact leaves the player riding the motorcycle")
	truck.free()


func check_nearest_lanes() -> void:
	for point: Vector2 in [Vector2(186, 4503), game.traffic._lanes[0].junction, Vector2(-32000, 24000)]:
		var distances := PackedFloat64Array()
		for lane in game.traffic._lanes:
			distances.append(point.distance_squared_to(lane.path.get_closest_point(point)))
		distances.sort()
		var nearest := game.traffic._nearest_lanes(point, 8)
		check(nearest.size() == 8, "Dispatch considers the eight nearest lanes")
		for i in nearest.size():
			check(point.distance_squared_to(nearest[i].path.get_closest_point(point)) == distances[i],
					"Dispatch lane %d has the same distance as a full survey scan" % i)
		check(game.traffic._nearest_lane(point) == nearest[0], "Single and multi-lane searches agree")


func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.get_node("Traffic")._rng.seed = 1952
	game.get_node("Pedestrians").population_seed = 1803
	root.add_child(game)
	check_nearest_lanes()
	var seen_frames := {}
	var observe_spawn := func(node: Node):
		if (node is Vehicle or node is Resident) and node.get_parent() == game.get_node("Objects"):
			var frame := Engine.get_process_frames()
			check(not seen_frames.has(frame), "Two ambient spawns in the same rendered frame")
			seen_frames[frame] = true
	node_added.connect(observe_spawn)
	await tick(4)
	node_added.disconnect(observe_spawn)
	var starts := {}
	for car: Vehicle in game.traffic.trips:
		starts[car] = car.position
	check(starts.size() >= 2, "Starting street has moving traffic")
	await tick(60)
	var target: Vehicle
	for car: Vehicle in starts:
		if is_instance_valid(car) and car.position.distance_to(starts[car]) > 40:
			target = car
			break
	check(target != null, "Drivers actually advance along the street")
	if not target:
		quit(1)
		return

	approach(target)
	tap()
	var start := target.position
	check(game._driving and not game.player.visible and game._struggle != null, "Boarding starts the struggle inside the car")
	var meter := game._vehicle_key
	check(meter.visible and meter.frame > 0 and game.interaction_text.is_empty(), "The ring takes over during the struggle")
	var roof := target.get_global_transform_with_canvas() * Vector2(0, -target.body_extents[target.heading].y)
	check(meter.position.distance_to(roof) < 6, "The ring follows the contested car's roof")
	var initial := game._progress
	key(true, true)
	key(false)
	click_at(Vector2.ZERO)
	check(game._progress == initial, "Key repeat and clicks away from the ring do not advance it")
	click_at(meter.get_global_transform_with_canvas() * meter.RING_CENTER)
	check(meter.frame_coords.y == 1, "A tap immediately depresses the key")
	check(is_equal_approx(game._progress, initial + game.PROGRESS_PER_TAP), "Clicking the ring adds one step")
	var filled := game._progress
	await tick(12)
	check(meter.frame_coords.y == 0, "Pressed pose releases while the ring keeps draining")
	check(game._progress < filled and game._progress > initial, "Progress continuously drains between presses")
	tap()
	check(game._progress > filled, "A fresh E press adds progress")
	for i in 220:
		if not game._struggle:
			break
		await tick(1)
	check(meter.visible and meter.frame == meter.FAILURE, "Timeout shows the empty ring and failure mark")
	check(not game._driving and game.player.visible and game._struggle == null, "Timeout ejects the player")
	check(not game.traffic.trips[target].claimed, "Failed attempt leaves the driver in control")
	await tick(58)
	check(target.position.distance_to(start) > 20, "NPC drives away after a failed attempt")

	approach(target)
	tap()
	check(game._struggle != null, "The occupied car can be contested again")
	start = target.position
	var driver_seed: int = game.traffic.trips[target].driver_seed
	for i in 8:
		if not game._struggle:
			break
		tap()
		await tick(3)
	check(game._driving and game.traffic.trips[target].claimed and not game._struggle, "Winning transfers control")
	check(meter.visible and meter.frame == meter.SUCCESS, "Winning shows the completed ring")
	check(not meter.ring_contains(meter.get_global_transform_with_canvas() * meter.RING_CENTER), "Result ignores QTE input")
	check(target.position.is_equal_approx(start), "Traffic AI yields the claimed car")
	var expelled
	for walker in game.get_node("Pedestrians").active:
		if walker.appearance_seed == driver_seed:
			expelled = walker.actor
			break
	check(expelled != null, "The driver joins the resident population")
	if expelled:
		var combat = expelled.get_node("Combat")
		var door: Vector2 = expelled.position
		await tick(32)
		check(combat.health == combat.max_health and not combat.fallen(), "Ejection preserves health and consciousness")
		check(expelled.position.distance_to(door) > 4, "The driver is visibly tossed out")

	await tick(32)
	check(not meter.visible and not meter.is_processing(), "Result clears and stops tracking")
	tap()
	check(not game._driving and game.player.visible, "Player can leave the stolen car")
	tap()
	check(game._driving and game._struggle == null, "Reboarding the empty car skips the QTE")
	tap()
	game.player.position += Vector2(2500, 0)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	await tick(220)
	check(not is_instance_valid(target), "Abandoned traffic is recycled outside the camera")
	check(game.traffic.trips.size() <= game.traffic.MAX_MOVING, "Traffic stays bounded after travel")

	await check_cruiser_driver()
	await tick(36)
	var parked: Vehicle = game.get_node("Objects/StarterCar")
	for direction in 8:
		parked.heading = direction
		var outline := parked.footprint_at(direction)
		var previous := outline[-1]
		for corner in outline:
			var middle := (previous + corner) * 0.5
			var outward := (corner - previous).orthogonal().normalized()
			if outward.dot(middle) < 0:
				outward = -outward
			check(parked.can_board(parked.to_global(middle + outward * 20)), "Within reach of every vehicle edge")
			check(not parked.can_board(parked.to_global(middle + outward * 22)), "Outside boarding range")
			previous = corner
	parked.heading = 0
	var rear_x := 0.0
	for corner in parked.ground_outline:
		rear_x = minf(rear_x, corner.x)
	game.player.global_position = parked.to_global(Vector2(rear_x - parked.BOARDING_DISTANCE, 0))
	tap()
	check(game._driving and game.car == parked and game._struggle == null, "Board the parked car from behind its rear bumper")
	await check_rider_crashes()
	if not failed:
		print("Traffic driving, ownership, rider crashes and offscreen recycling passed.")
	game.queue_free()
	await tick(2)
	quit(int(failed))
