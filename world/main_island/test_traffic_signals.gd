extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Traffic := Game.Traffic
const SignalHead := Traffic.VehicleSignal
var failed := false


func _initialize() -> void:
	call_deferred("_run")


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _run() -> void:
	var game: Game = load("res://world/IslandGame.tscn").instantiate()
	var traffic: Traffic = game.get_node("Traffic")
	traffic.set_physics_process(false)
	root.add_child(game)
	traffic.set_physics_process(false)
	game.get_node("Pedestrians").set_physics_process(false)
	game.get_node("Pedestrians").set_process(false)
	var layout: Node2D = load("res://world/main_island/TrafficSignals.tscn").instantiate()
	var counts := {}
	for pole in layout.get_children():
		var offset: int = pole.signal_offset
		var bounds := traffic.crosswalks[offset]
		var horizontal := bounds.size.x > bounds.size.y
		var along: Vector2 = pole.position - bounds.get_center()
		var across := along.x if horizontal else along.y
		var width := maxf(bounds.size.x,bounds.size.y)
		check(absf(absf(across) - width/2) <= 18 and absf(across) > width/2, "Pole off the curb")
		check(absf(absf(along.y if horizontal else along.x)-28) < 1, "Pole blocks or misses zebra landing")
		counts[offset] = int(counts.get(offset,0)) + 1
	for offset: int in traffic.crosswalks:
		if offset < 0:
			continue
		check(counts.get(offset,0) == (0 if offset == 0 else 1), "Expected a single pole including the original OldMarket mast")
		var directions := 0
		for candidate in traffic._lanes:
			for gate in candidate.stops:
				if gate.offset == offset:
					directions += 1
		check(directions == 2, "Both traffic directions need a stop before the zebra")
	layout.free()
	var lane: Traffic.Lane
	var center := traffic.crosswalks[31].get_center()
	for candidate in traffic._lanes:
		if not candidate.stops.is_empty() and candidate.stops[0].offset == 31 and candidate.stops[0].forward.y < -.95:
			lane = candidate
			break
	check(lane != null,"RetailCross inbound lane missing")
	if lane:
		var stop := lane.stops[0]
		var at := stop.along-168
		var start := lane.path.sample_baked(at)
		game.player.position = center + Vector2(-200,0)
		game.camera.reset_smoothing()
		game.camera.force_update_scroll()
		game.get_node("SceneryChunks").update_view()
		await physics_frame
		traffic._rng.seed = 819
		var trip := traffic._spawn([lane,at,start])
		check(trip != null,"Could not start the test vehicle")
		if trip:
			trip.park_after = INF
			traffic.signal_time = posmod(SignalHead.WALK_START-stop.offset,SignalHead.CYCLE)
			traffic.signal_second.emit(traffic.signal_time)
			# Both main-road approaches read the same physical head.
			var head := game.get_node("Objects/TrafficSignals/RetailCross2")
			check(head.displayed_phase==SignalHead.GREEN,"Walk signal must hold the driver")
			for i in 420:
				traffic._drive(trip,1.0/60)
			var bumper := lane.path.get_closest_offset(trip.car.position)+traffic._footprint_extent(trip.car,stop.forward)
			check(trip.held_by_signal and trip.car.velocity.length()<0.1 and absf(bumper-stop.along)<6,"Car did not stop at the line, gap %s" % (stop.along-bumper))
			var waiting := trip.car.position
			for i in 120:
				traffic._drive(trip,1.0/60)
			check(waiting.distance_to(trip.car.position)<1,"Car crept through a red")
			traffic.signal_time = posmod(-stop.offset,SignalHead.CYCLE)
			traffic.signal_second.emit(traffic.signal_time)
			check(head.displayed_phase==SignalHead.RED,"Red pedestrian signal must release the driver")
			for i in 180:
				traffic._drive(trip,1.0/60)
			check(waiting.distance_to(trip.car.position)>58 and not trip.held_by_signal,"Green failed to release the car")
			trip.car.position = lane.path.sample_baked(stop.along+28)
			traffic.signal_time = posmod(SignalHead.WALK_START-stop.offset-1, SignalHead.CYCLE)
			traffic.advance_signal_clock()
			check(not traffic.pedestrians_may_enter(stop.offset), "Walk opened under a committed vehicle")
			trip.car.position = waiting
			traffic.advance_signal_clock()
			check(traffic.pedestrians_may_enter(stop.offset), "Crosswalk did not reopen after the car cleared")
			traffic._clearance_delay.clear()
			traffic.signal_time = posmod(-stop.offset,SignalHead.CYCLE)
			trip.lane = lane
			trip.next_stop = 0
			trip.held_by_signal = false
			traffic.signal_time += SignalHead.VEHICLE_AMBER
			trip.car.velocity = stop.forward*80
			var nose := traffic._footprint_extent(trip.car,stop.forward)
			check(is_finite(traffic._signal_distance(trip,stop.along-nose-65)),"A distant amber failed to hold")
			check(is_inf(traffic._signal_distance(trip,stop.along-nose-1)) and trip.next_stop==1,"Late amber trapped a committed car")
	# The old-market zebra is mid-block on two long lanes. Both directions
	# must use the same vehicle phase.
	var market := Vector2(-10016,8640)
	game.player.position = market
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await physics_frame
	var mast := game.get_node("Objects/CommercialDistricts/OldMarket/MarketCrossing")
	var display := mast.get_node("PedestrianSignal")
	var directions := 0
	for candidate in traffic._lanes:
		for gate in candidate.stops:
			if candidate.path.sample_baked(gate.along).distance_to(market)<60:
				directions += 1
				check(gate.offset==mast.signal_offset,"Market lanes disagree with the mast")
	check(directions==2,"The zebra must stop both incoming streams")
	for second in SignalHead.CYCLE:
		traffic.signal_second.emit(second)
		check(display.walk == (mast.displayed_phase==SignalHead.GREEN),"Mast and walk icon disagree")
		check(display.walk==(SignalHead.walk_open(second,0)),"Walk phase lost synchronization")
	var population = game.get_node("Pedestrians")
	var station: Array
	for item in population._nearby_stations(Rect2(market-Vector2(250,250),Vector2(500,500))):
		if not item[0].crossings.is_empty() and item[0].crossings[0][2] == 0:
			station = item
			break
	check(not station.is_empty(), "Old market needs a pedestrian route across its zebra")
	if not station.is_empty():
		var route = station[0]
		var gate: Array = route.crossings[0]
		game.player.position = market + Vector2(70,80)
		await physics_frame
		for direction in [-1,1]:
			var curb: float = gate[0] if direction == 1 else gate[1]
			var at: float = curb - direction * 4
			population._spawn([route, at, route.sample(at)], market)
			var walker = population.active.back()
			walker.direction = direction
			walker.lateral = 0
			walker.idle_in = 100
			walker.speed = 24
			walker.actor.position = route.sample(at)
			traffic.signal_time = 1
			for i in 90:
				population._walk(walker, 1.0/60)
			check(absf(walker.distance-curb)<1 and walker.actor.position.distance_to(route.sample(curb))<1, "Pedestrian failed to wait at curb")
			traffic.signal_time = SignalHead.WALK_START
			for i in 100:
				population._walk(walker, 1.0/60)
			check((walker.distance-curb)*direction > 25, "Green failed to release pedestrian")
			traffic.signal_time = SignalHead.CYCLE-1
			traffic.advance_signal_clock()
			check(SignalHead.vehicle_phase(traffic.crossing_time(traffic.signal_time,0),0)==SignalHead.RED, "Traffic released before pedestrian cleared")
			var far_curb: float = gate[1] if direction == 1 else gate[0]
			for i in 330:
				population._walk(walker, 1.0/60)
			check((walker.distance-far_curb)*direction>0, "Pedestrian stopped in carriageway after signal changed")
			traffic._clearance_delay.clear()
			population.active.erase(walker)
			walker.actor.free()
	game.queue_free()
	await process_frame
	await process_frame
	print("Traffic signals ", "FAIL" if failed else "PASS")
	quit(1 if failed else 0)
