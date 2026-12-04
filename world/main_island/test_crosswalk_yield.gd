extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Population := preload("res://world/main_island/pedestrians.gd")
const Traffic := Game.Traffic
const DT := 1.0 / 60.0
const MARKET := Vector2(-10640, 9440)
var failed := false


func _initialize() -> void:
	call_deferred("_run")


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func approaching(traffic: Traffic, direction: int) -> Traffic.Trip:
	for lane in traffic._lanes:
		var at := lane.path.get_closest_offset(MARKET)
		var point := lane.path.sample_baked(at)
		if point.distance_to(MARKET) > 40 or at < 200:
			continue
		var forward := lane.path.sample_baked(at-8).direction_to(point)
		if forward.x * direction > 0.99:
			var trip := traffic._spawn([lane, at-180, lane.path.sample_baked(at-180)])
			if trip:
				trip.park_after = INF
				trip.car.velocity = forward * trip.cruise
			return trip
	return null


func check_sidewalk_journey(crowd: Population, crossing: Population.Walkway) -> void:
	var entry: Array = crossing.turns[0][0]
	var sidewalk := crowd._routes[int(entry[2])]
	var direction := -int(entry[4])
	var at := float(entry[3]) - 3 * direction
	crowd._spawn([sidewalk, at, sidewalk.sample(at)], MARKET)
	var walker: Population.Walker = crowd.active.back()
	walker.direction = direction
	walker.lateral = 6 * direction
	walker.actor.position = walker.location()
	walker.speed = 30
	walker.idle_in = 90
	crowd._rng.seed = 1  # This passerby chooses the crossing.
	var far_side: Array = crossing.turns[roundi(crossing.length)][0]
	var destination := crowd._routes[int(far_side[2])]
	var entered := false
	for tick in 2100:
		var previous := walker.actor.position
		crowd._walk(walker, DT)
		if walker.actor.position.distance_to(previous) > 1:
			check(false, "Pedestrian jumped when joining a route")
			break
		entered = entered or walker.route == crossing
		if entered and walker.route == destination and not walker.joining:
			break
	check(entered and walker.route == destination and not walker.joining,
			"A resident turns off the sidewalk, crosses the zebra and continues on the far sidewalk")
	crowd.active.erase(walker)
	walker.actor.free()


func check_blocked_signal(game: Game, crowd: Population) -> void:
	var traffic := game.traffic
	var center := traffic.crosswalks[0].get_center()
	game.player.position = center + Vector2(170, 100)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await physics_frame
	var route: Population.Walkway
	for candidate in crowd._routes:
		if not candidate.crossings.is_empty() and candidate.crossings[0][2] == 0:
			route = candidate
			break
	var gate: Array = route.crossings[0]
	var curb: float = gate[0]
	var entry := route.sample(curb)
	var across := entry.direction_to(route.sample(gate[1]))
	var cars: Array[Traffic.Vehicle] = []
	for point: Vector2 in [entry + across * 4, center]:
		var car: Traffic.Vehicle = preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate()
		game.get_node("Objects").add_child(car)
		car.position = point
		car.heading = 0
		var trip := Traffic.Trip.new()
		trip.car = car
		trip.claimed = true
		traffic.trips[car] = trip
		cars.append(car)
	var at := curb - 48
	crowd._spawn([route, at, route.sample(at)], center)
	var walker: Population.Walker = crowd.active.back()
	walker.direction = 1
	walker.lateral = 0
	walker.actor.position = walker.location()
	walker.speed = 30
	walker.idle_in = 100
	traffic.signal_time = 1
	await physics_frame
	for tick in 360:
		crowd._walk(walker, DT)
	check(walker.detour_end >= 0 and (walker.actor.position-entry).dot(across) < 1,
			"Walker waits at the real curb when detouring around a blocked red crossing: %s, curb %s, goal %s" % [walker.actor.position, entry, walker.detour_end])
	traffic.signal_time = Traffic.VehicleSignal.WALK_START - 1
	traffic.advance_signal_clock()
	traffic.advance_signal_clock()
	check(traffic.pedestrians_may_enter(0), "Stationary cars cannot hold the walk phase indefinitely")
	var crossed_outside := false
	var yielded := false
	var follower: Traffic.Vehicle = preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate()
	game.get_node("Objects").add_child(follower)
	var following := Traffic.Trip.new()
	following.car = follower
	for tick in 1200:
		crowd._walk(walker, DT)
		var feet := walker.actor.position
		var half_width := traffic.crosswalks[0].size.x / 2
		if absf(feet.y - center.y) < 30 and absf(feet.x - center.x) > half_width + 5:
			crossed_outside = true
			if not yielded:
				traffic.signal_time = Traffic.VehicleSignal.CYCLE - 1 + traffic._clearance_delay.get(0, 0)
				traffic.advance_signal_clock()
				check(not traffic.pedestrians_may_enter(0) and Traffic.VehicleSignal.vehicle_phase(
						traffic.crossing_time(traffic.signal_time, 0), 0) == Traffic.VehicleSignal.RED,
						"An off-stripe walker can finish crossing while vehicle traffic still has red")
				traffic._refresh_crossing_occupancy()
				follower.heading = 0
				follower.position = feet - Vector2(traffic._footprint_extent(follower, Vector2.RIGHT) + 17, 0)
				follower.velocity = Vector2.RIGHT * 80
				yielded = traffic._yield_at_crossing(following, DT)
				follower.position = center + Vector2(400, 300)
		if walker.distance > float(gate[1]) + 10 and walker.detour_end < 0:
			break
	check(crossed_outside and yielded and walker.distance > float(gate[1]) + 10,
			"Walker passes parked cars off the stripes, receives a yield and reaches the far sidewalk: %s, crossed %s, yielded %s" % [walker.actor.position, crossed_outside, yielded])
	follower.free()
	crowd.active.erase(walker)
	walker.actor.free()
	for car in cars:
		traffic.trips.erase(car)
		car.free()


func _run() -> void:
	var game: Game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	var crowd: Population = game.get_node("Pedestrians")
	var traffic := game.traffic
	crowd.set_physics_process(false)
	traffic.set_physics_process(false)
	traffic._rng.seed = 281
	# Start the clear-crossing case with both sidewalks free of parked display vehicles.
	# The blocked-crossing case places its own traffic below.
	for body in game.get_node("Objects").get_children():
		if body is Traffic.Vehicle and not traffic.trips.has(body) and body.position.distance_to(MARKET) < 360:
			body.position += Vector2(0, -800)
	game.player.global_position = MARKET + Vector2(190, 145)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await physics_frame

	var route: Population.Walkway
	var gate: Array
	var covered := {}
	for bucket: Array in crowd._stations.values():
		for station: Array in bucket:
			for entry: Array in station[0].crossings:
				var id := int(entry[2])
				covered[id] = true
				if traffic.crosswalks[id].get_center() == MARKET:
					route = station[0]
					gate = entry
	check(covered.size() == traffic.crosswalks.size(), "Every painted zebra has a route joining both sidewalks")
	if route:
		check_sidewalk_journey(crowd, route)
	var east := approaching(traffic, 1)
	var west := approaching(traffic, -1)
	if not route or not east or not west:
		push_error("Missing unsignalized market crossing or approaching traffic")
		quit(1)
		return
	var walkers: Array[Population.Walker] = []
	for direction: int in [-1,1]:
		var curb: float = gate[0] if direction > 0 else gate[1]
		var at := curb - direction * 5
		crowd._spawn([route, at, route.sample(at)], MARKET)
		var walker: Population.Walker = crowd.active.back()
		walker.direction = direction
		walker.lateral = 6 * direction
		walker.speed = 28 if direction > 0 else 21
		walker.actor.position = walker.location()
		walker.idle_in = 80
		walkers.append(walker)
	var held_ticks := 0
	var cleared := false
	var bounds := traffic.crosswalks[int(gate[2])]
	for i in 880:
		for walker in walkers:
			crowd._walk(walker, DT)
		traffic._refresh_crossing_occupancy()
		traffic._drive(east, DT)
		traffic._drive(west, DT)
		if traffic._occupied.has(int(gate[2])):
			if east.car.velocity.is_zero_approx() and west.car.velocity.is_zero_approx():
				held_ticks += 1
			check(east.car.position.x + traffic._footprint_extent(east.car,Vector2.RIGHT) <= bounds.position.x
					and west.car.position.x - traffic._footprint_extent(west.car,Vector2.LEFT) >= bounds.end.x,
					"Both bumpers stay out of the occupied crossing")
		elif held_ticks > 0:
			cleared = true
	check(held_ticks > 60 and cleared, "Opposing drivers wait until the last of two pedestrians reaches the sidewalk")
	check(east.car.position.x > bounds.end.x and west.car.position.x < bounds.position.x,
			"Both drivers pass through after the crossing clears")
	await check_blocked_signal(game, crowd)
	game.queue_free()
	await physics_frame
	print("Crosswalk yielding ", "FAIL" if failed else "PASS")
	quit(int(failed))
