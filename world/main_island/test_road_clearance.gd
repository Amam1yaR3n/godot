extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Service := preload("res://world/main_island/road_clearance.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const DT := 1.0 / 60.0
var failed := false


func _initialize() -> void:
	call_deferred("_run")


func check(condition: bool, message: String) -> void:
	if not condition:
		failed = true
		push_error(message)


func _run() -> void:
	await check_callout(false)
	await check_callout(true)
	print("Road clearance ", "FAIL" if failed else "PASS")
	quit(int(failed))


func barrier(objects: Node, at: Vector2, size: Vector2) -> StaticBody2D:
	var body := StaticBody2D.new()
	var collision := CollisionShape2D.new()
	var box := RectangleShape2D.new()
	box.size = size
	collision.shape = box
	body.add_child(collision)
	body.position = at
	objects.add_child(body)
	return body


func enclose(objects: Node, car: Service.Vehicle) -> void:
	var foot: CollisionPolygon2D = car.get_node("Footprint")
	var bounds := Rect2(foot.to_global(foot.polygon[0]), Vector2.ZERO)
	for corner in foot.polygon:
		bounds = bounds.expand(foot.to_global(corner))
	var at := bounds.get_center()
	var extent := bounds.size / 2 + Vector2(8, 8)
	for side: int in [-1, 1]:
		barrier(objects, at + Vector2(extent.x * side, 0), Vector2(6, extent.y * 2 + 6))
		barrier(objects, at + Vector2(0, extent.y * side), Vector2(extent.x * 2 + 6, 6))


func check_callout(gridlocked: bool) -> void:
	var game: Game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	var traffic := game.traffic
	var service: Service = game.get_node("RoadClearance")
	var wanted = game.get_node("Wanted")
	traffic.set_physics_process(false)
	service.set_physics_process(false)
	game.get_node("Pedestrians").set_physics_process(false)
	traffic._rng.seed = 1716
	var lane := traffic._nearest_lane(Vector2(-8300, 9465))
	var start := lane.path.get_closest_point(Vector2(-8300, 9465))
	game.player.position = start + Vector2(36, 72)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	var target: Service.Vehicle = Sedan.instantiate()
	target.heading = 0
	target.position = start
	game.get_node("Objects").add_child(target)
	await physics_frame
	var at := lane.path.get_closest_offset(start) - 83
	var follower := Game.Traffic.Trip.new()
	follower.car = Sedan.instantiate()
	follower.car.position = lane.path.sample_baked(at)
	follower.car.heading = 0
	follower.lane = lane
	follower.cruise = 78
	game.get_node("Objects").add_child(follower.car)
	traffic.trips[follower.car] = follower
	follower.held_by_signal = true
	for i in 95:
		service._sample()
	check(service.counts.is_empty() and not service.truck, "Waiting at a signal does not call the police")
	follower.held_by_signal = false
	follower.yielding_to_pedestrian = true
	service._sample()
	check(service.counts.is_empty(), "Yielding to a pedestrian does not count")
	follower.yielding_to_pedestrian = false
	for i in Service.JAM_SECONDS - 1:
		service._sample()
	check(not service.truck and service.counts.get(target, 0) == 89, "Only a continuous 90-second obstruction qualifies")
	target.position += Vector2.DOWN * 130
	await physics_frame
	service._sample()
	check(service.counts.is_empty(), "Moving the obstruction clears the clock")
	target.position = start
	await physics_frame
	for i in Service.JAM_SECONDS:
		service._sample()
	check(service.truck and service.phase == Service.Phase.APPROACH, "Dispatch the police flatbed")
	if not service.truck:
		quit(1)
		return
	target.position += Vector2.DOWN * 130
	await physics_frame
	service._sample()
	check(not service.truck, "Cancel an approaching service when the road clears")
	for trip: Game.Traffic.Trip in traffic.trips.values():
		if trip != follower:
			traffic.trips.erase(trip.car)
			trip.car.free()
	target.position = start
	game._board_vehicle(target, true)
	await physics_frame
	# Narrow the lane so the normal driver cannot bypass this time.
	var barriers: Array[StaticBody2D] = []
	for side: int in [-1, 1]:
		barriers.append(barrier(game.get_node("Objects"), start + Vector2(-135, 27 * side), Vector2(330, 9)))
	traffic._player_body = target
	for i in 60 * (Service.JAM_SECONDS + 4):
		await physics_frame
		traffic._drive(follower, DT)
		service._physics_process(DT)
		if service.truck:
			break
	if not gridlocked:
		for wall in barriers:
			wall.free()
	var response := service.truck
	if not response:
		push_error("No dispatch for an actual blocked driver: %s, %s" % [follower.car.position,service.counts])
		quit(1)
		return
	var original_landing := service.landing
	if gridlocked:
		enclose(game.get_node("Objects"), response.car)
	var boxed_haul := false
	var officer_seen := false
	var carried := false
	var phases := [service.phase]
	var haul_start := Vector2.ZERO
	var hauled := 0.0
	for i in 6500:
		await physics_frame
		if i % 60 == 0:
			traffic.advance_signal_clock()
		if not response.waiting_for_crew:
			traffic._drive(response, DT)
		service._physics_process(DT)
		if phases.back() != service.phase:
			phases.append(service.phase)
		officer_seen = officer_seen or is_instance_valid(service.officer)
		if service.phase == Service.Phase.HAUL:
			if gridlocked and not boxed_haul:
				boxed_haul = true
				enclose(game.get_node("Objects"), response.car)
				barrier(game.get_node("Objects"), original_landing, Vector2(64, 32))
			if not carried:
				haul_start = target.position
			carried = true
			hauled = maxf(hauled,target.position.distance_to(haul_start))
			traffic._drive(follower, DT)
		if service.phase == Service.Phase.IDLE:
			break
	if gridlocked:
		check(boxed_haul and target.position.distance_to(original_landing) > 50,
				"A trapped flatbed unloads at a different clear curb when the reserved space is occupied")
	for i in 300:
		if follower.car.position.x > start.x:
			break
		await physics_frame
		traffic._drive(follower, DT)
	check(officer_seen and carried and (gridlocked or hauled > 110) and service.phase == Service.Phase.IDLE,
			"Officer and flatbed pick up, haul and unload the car. Phases %s, truck %s, staging %s, cargo %s" % [
			phases,response.car.position,response.response_target,target.position])
	check(not game._driving and game.player.visible and wanted.level == 0 and wanted.pending_crimes.is_empty(), "Safe exit and no wanted report")
	check(target.is_in_group(&"drivable_vehicles") and target.collision_layer != 0 and target.global_position.distance_to(start)>125,
			"The same vehicle is usable again outside the jam")
	var hit := KinematicCollision2D.new()
	var obstacle = hit.get_collider() if follower.car.test_move(follower.car.global_transform, Vector2.RIGHT * 90, hit) else null
	check(follower.car.position.x > start.x, "Waiting traffic resumes (gridlocked %s, follower %s, start %s, truck %s, player %s, front %s)" % [gridlocked, follower.car.position, start, response.car.position, game.player.position, obstacle])
	game.queue_free()
	await physics_frame
