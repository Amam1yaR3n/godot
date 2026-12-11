extends SceneTree
## Run with Godot --headless --fixed-fps 60 -s res://world/main_island/test_commercial_access.gd.

var failed := false
var player: CharacterBody2D
var car: CharacterBody2D
var road_bounds: Rect2


func _initialize() -> void:
	call_deferred("run")


func check(condition: bool, detail: String) -> bool:
	if not condition:
		push_error(detail)
		failed = true
	return condition


func walk(label: String, points: PackedVector2Array) -> void:
	player.position = points[0]
	for end in points.slice(1):
		var hit := player.move_and_collide(end - player.position)
		if hit:
			check(false, "%s blocked by %s at %s" % [label, hit.get_collider().get_path(), player.position])
			return


func drive_to(target: Vector2) -> bool:
	for tick in 480:
		await physics_frame
		var remaining := target - car.position
		if remaining.length() < 6.0:
			car.park()
			return true
		var throttle := minf(0.55, remaining.length() / 70.0)
		car.drive(remaining.normalized() * throttle, road_bounds, 1.0 / 60)
	return check(false, "Car stopped at %s on the way to %s" % [car.position, target])


# Follow the specified street or walkway. Search only a narrow corridor around
# each leg so a parked car or planter can be passed without shortcutting the block.
func walk_leg(target: Vector2) -> bool:
	var start := player.position
	var corridor := Rect2(start, Vector2.ZERO).expand(target).grow(56.0)
	var previous := {Vector2i.ZERO: Vector2i.ZERO}
	var queue: Array[Vector2i] = [Vector2i.ZERO]
	var cursor := 0
	while cursor < queue.size():
		var cell := queue[cursor]
		cursor += 1
		var at := start + Vector2(cell) * 12.0
		var pose := Transform2D(0.0, at)
		if at.distance_to(target) <= 17 and not player.test_move(pose, target-at):
			var path := PackedVector2Array([target])
			while cell != Vector2i.ZERO:
				path.append(start + Vector2(cell) * 12.0)
				cell = previous[cell]
			path.reverse()
			for point in path:
				if player.move_and_collide(point-player.position):
					return false
			return true
		for step in [Vector2i.RIGHT,Vector2i.LEFT,Vector2i.DOWN,Vector2i.UP]:
			var next: Vector2i = cell + step
			var motion := Vector2(step) * 12.0
			if previous.has(next) or not corridor.has_point(at+motion) or player.test_move(pose,motion):
				continue
			previous[next] = cell
			queue.append(next)
	return false


func from_parking(game: Node, vehicle: String, route: PackedVector2Array) -> void:
	var parked = game.get_node("Objects/"+vehicle)
	var door: Vector2 = parked.exit_position(player,road_bounds)
	if not check(door != Vector2.INF,"Blocked door at "+vehicle):
		return
	player.position = door
	for point in route:
		if not check(walk_leg(point),"%s walk blocked from %s to %s" % [vehicle,player.position,point]):
			return


func test_inner_courts(game: Node) -> void:
	var opened := 0
	var closed := 0
	for court in game.get_node("Objects/StreetScenery").get_children():
		if not court.has_meta("approach"):
			continue
		var way: PackedVector2Array = court.get_meta("approach").duplicate()
		var gate: Vector2 = court.get_meta("gate")
		var inside: Vector2 = court.get_meta("inside")
		var bounds: PackedFloat32Array = court.get_meta("bounds")
		var public_access: bool = court.get_meta("public_access")
		if public_access:
			way.append(inside)
			opened += 1
		walk(court.name, way)
		if not public_access:
			var hit := player.move_and_collide(inside - player.position, true)
			check(hit != null and hit.get_collider().scene_file_path.ends_with("/GardenGate.tscn"),
				"%s service gate failed to stop the player" % court.name)
			closed += 1
		way.reverse()
		walk(court.name, way)
		# Sweep the entire perimeter, including every panel seam and corner.
		for side in 4:
			var horizontal := side < 2
			var axis := Vector2.RIGHT if horizontal else Vector2.DOWN
			var inward := Vector2.DOWN if horizontal else Vector2.RIGHT
			if side % 2 == 1:
				inward = -inward
			var start := Vector2(bounds[0], bounds[1])
			if side == 1:
				start.y = bounds[3]
			if side == 3:
				start.x = bounds[2]
			var length := bounds[2]-bounds[0] if horizontal else bounds[3]-bounds[1]
			for station in range(0, roundi(length)+1, 8):
				var edge := start + axis * station
				if public_access and horizontal and edge.distance_to(gate) < 30:
					continue
				player.position = edge - inward * 15
				var hit := player.move_and_collide(inward * 30, true)
				if not check(hit != null, "%s has an open boundary at %s" % [court.name,edge]):
					break
	check(opened > 0 and closed > 0, "Expected both public and private back courts")
	print("Verified access and enclosures for %d public and %d private courts" % [opened, closed])


func test_outbuildings(game: Node) -> void:
	var scenery := game.get_node("Objects/StreetScenery")
	var count := 0
	for kind in ["ToolShed", "ServiceCanopy", "BinEnclosure"]:
		var areas := {}
		for building in scenery.find_children(kind + "*", "Node2D", true, false):
			var at: Vector2 = building.global_position
			var inside := at + Vector2.DOWN * 7 if kind == "ToolShed" else at + Vector2.UP * 6
			var outside := at + Vector2.DOWN * 24
			walk(building.name, [outside, inside])
			if kind == "ToolShed":
				var hit := player.move_and_collide(Vector2.UP * 30, true)
				check(hit != null and building.is_ancestor_of(hit.get_collider()), "Missing shed wall at %s" % at)
			walk(building.name, [inside, outside])
			areas[building.get_parent().name] = true
			count += 1
		check(areas.size() > 3, "Missing district coverage for " + kind)
	var shelter := game.get_node("Objects/CommercialDistricts/HeadlandExchange/YardCarport") as Node2D
	var bay := shelter.global_position + Vector2.UP * 16
	car.park()
	car.heading = 6
	car.position = bay + Vector2.DOWN * 52
	check(car.move_and_collide(bay - car.position) == null, "Blocked customer carport entry")
	check(car.exit_position(player, road_bounds) != Vector2.INF, "Blocked customer carport door")
	check(car.move_and_collide(Vector2.DOWN * 52) == null, "Blocked customer carport exit")
	print("Verified %d accessory building approaches and the covered customer parking bay" % count)


func test_streets(game: Node) -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		return
	var routes: Array = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	for route in routes:
		var points: Array = route[1]
		car.park()
		car.position = Vector2(points[0][0], points[0][1])
		for xy in points.slice(1):
			var target := Vector2(xy[0], xy[1])
			var travel := target - car.position
			car.heading = posmod(roundi(travel.angle() / (PI / 4.0)), 8)
			var hit := car.move_and_collide(travel)
			if hit:
				check(false,"%s blocked at %s by %s" % [route[0],car.position,hit.get_collider().get_path()])
				break
	if args.size() > 1:
		var walks: Array = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
		for route in walks:
			var steps := PackedVector2Array()
			for xy in route[1]:
				steps.append(Vector2(xy[0], xy[1]))
			walk(route[0], steps)
			steps.reverse()
			walk(route[0], steps)
		print("Walked %d public path directions" % (walks.size() * 2))
	test_inner_courts(game)
	test_outbuildings(game)
	var fleet := 0
	for parked in game.get_node("Objects").get_children():
		if parked == car or not parked.has_method("exit_position"):
			continue
		fleet += 1
		check(parked.exit_position(player,road_bounds) != Vector2.INF, "No open door at %s" % parked.name)
	print("Swept %d road directions and checked %d parked vehicles" % [routes.size(),fleet])


func run() -> void:
	var game = load("res://world/main_island/FullIsland.tscn").instantiate()
	var save_path := "user://test_commercial_access_%d.cfg" % OS.get_process_id()
	game.vehicle_registry.save_path = save_path
	# This sweep measures permanent obstacles, including every parked vehicle.
	game.parking_vacancy_ratio = 0.0
	game.get_node("Traffic").process_mode = Node.PROCESS_MODE_DISABLED
	game.get_node("Pedestrians").process_mode = Node.PROCESS_MODE_DISABLED
	root.add_child(game)
	current_scene = game
	for tick in 5:
		await physics_frame
	game.set_physics_process(false)
	player = game.get_node("Objects/PoloMan")
	car = preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate()
	game.get_node("Objects").add_child(car)
	road_bounds = game._map_area()
	walk("Market crossing", [Vector2(-10016, 8568), Vector2(-10016, 8699), Vector2(-9888, 8699)])
	walk("Bus and cycle transfer", [Vector2(-9785, 8580), Vector2(-9701, 8580),
		Vector2(-9688, 8545), Vector2(-9494, 8545), Vector2(-9494, 8568), Vector2(-9358, 8568)])
	# Follow the public paving from each street to the working shop entrance.
	walk("Slipway watch shop", [Vector2(-15424, 10779), Vector2(-15424, 10494),
		Vector2(-15612, 10494), Vector2(-15612, 10481)])
	walk("Nacre gallery entrance", [Vector2(10782, -5015), Vector2(10782, -4949),
		Vector2(10579, -4949), Vector2(10579, -4960)])
	walk("Beach Street pharmacy", [Vector2(10600, -6238), Vector2(10641, -6238),
		Vector2(10641, -6260)])
	walk("Seaside boardwalk", [Vector2(11160, -4947), Vector2(11160, -4710), Vector2(11018, -4710),
		Vector2(11018, -4491), Vector2(11036, -4491)])
	walk("Exchange crossing", [Vector2(-1862, 3902), Vector2(-1866, 3902),
		Vector2(-1866, 4028), Vector2(-1870, 4097), Vector2(-1870, 4322)])

	# From the garage forecourt, use the open end of the parking row. Walk
	# both wings of the raised mall terrace before returning through its posts.
	var mall: Node2D = game.get_node("Objects/CommercialDistricts/HeadlandExchange/TerraceMallFront")
	var entry := mall.global_position
	walk("Mall terrace", [Vector2(-2100, 4364), Vector2(-2100, 4427),
		Vector2(entry.x, 4427), entry + Vector2(0, 164),
		entry + Vector2(0, -33), entry + Vector2(-104, -33), entry + Vector2(104, -33),
		entry + Vector2(0, -33), entry + Vector2(0, 126)])
	player.position = entry + Vector2(-80, 135)
	car.position = entry + Vector2(0, 188)
	car.heading = 6
	# Let physics register the rotated hull at the new site before the sweep.
	for tick in 2:
		await physics_frame
	var stair_hit := car.move_and_collide(Vector2(0, -144), true)
	check(stair_hit != null and stair_hit.get_collider() == mall.get_node("Footprint"),
		"Car could reach the mall stair")

	var books: Node2D = game.get_node("Objects/CommercialDistricts/CapeRetailWalk/CornerBooksFront")
	var stair := books.global_position
	walk("Bookshop reading terrace", [stair + Vector2(78,80), stair + Vector2(78,-53),
		stair + Vector2(32,-53), stair + Vector2(48,-30), stair + Vector2(32,-53),
		stair + Vector2(78,-53), stair + Vector2(78,80)])

	var gym: Node2D = game.get_node("Objects/CommercialDistricts/CapeRetailWalk/UpstairsGymFront")
	var gym_pos := gym.global_position
	walk("Coffee bar and gym stair", [Vector2(798, 4745), Vector2(798, 4792),
		Vector2(gym_pos.x + 88, 4792), gym_pos + Vector2(88, -75),
		gym_pos + Vector2(88, 68)])

	walk("Residential footway", [Vector2(1096, 4792), Vector2(1096, 4948),
		Vector2(1468, 4948), Vector2(1468, 4940)])
	walk("Rental court", [Vector2(1760, 4962), Vector2(1760, 4864)])
	for door_x in [2077, 2159, 2241, 2323]:
		walk("Townhouse porch", [Vector2(door_x, 4961), Vector2(door_x, 4932)])

	walk("Stage court", [Vector2(-13220, 8628), Vector2(-13615, 8628), Vector2(-13615, 8566)])
	for deck_x in [-13679, -13277]:
		walk("Aquarium viewing deck", [Vector2(deck_x, 8228), Vector2(deck_x, 8148)])
	walk("Aquarium ticket court", [Vector2(-13478, 8238), Vector2(-13478, 8156)])

	var ferry: Node2D = game.get_node("Objects/CommercialDistricts/QuayWaterfront/FerryTerminalFront")
	var quay := ferry.global_position
	walk("Quay to boarding float", [Vector2(-13323, 7974), quay + Vector2(-90, 60),
		quay + Vector2(-90, 2), quay + Vector2(-249, 2), quay + Vector2(-249, 18)])
	var water_hit := player.move_and_collide(Vector2(0, 48), true)
	check(water_hit != null, "Boarding float had an open edge into the water")
	walk("Boarding float return", [quay + Vector2(-249, 2), quay + Vector2(-90, 2),
		quay + Vector2(-90, 60)])

	walk("Beach street to open waterline", [Vector2(11488,-5294), Vector2(11488,-4900),
		Vector2(11488,-4540), Vector2(11488,-4260), Vector2(11488,-2900)])
	await physics_frame
	await physics_frame
	# Walk past the lagoon loungers to the waterline at the southern end of the shopping district.
	walk("Main beach to the bay", [Vector2(11488,-2900), Vector2(11512,-2852), Vector2(11488,363),
		Vector2(11540,1580), Vector2(11540,1740), Vector2(11488,1900)])
	var beach_edge := player.move_and_collide(Vector2(0,80), true)
	check(beach_edge != null and beach_edge.get_collider() == game.get_node("City/Waterline"),
		"Main beach should end at the bay waterline")

	# The second access runs from Strand Road past the volleyball courts.
	walk("Surf shop boardwalk to east beach", [Vector2(12672,-5344),
		Vector2(12672,-4352), Vector2(12672,-2450)])

	walk("Northern sand to the east waterline", [Vector2(14688,-8032), Vector2(14960,-8032)])
	await physics_frame
	await physics_frame
	var north_edge := player.move_and_collide(Vector2(100,0), true)
	check(north_edge != null and north_edge.get_collider() == game.get_node("City/Waterline"),
		"Northern beach should meet the waterline")

	from_parking(game,"BeachCruiser",[Vector2(11978,-5298),Vector2(11944,-5238),Vector2(11692,-5238),Vector2(11526,-5240),
		Vector2(11488,-5120),Vector2(11488,-4920),Vector2(11488,-4260),Vector2(11488,-2900)])
	from_parking(game,"StretchLimo",[Vector2(1220,4520),Vector2(1096,4520),Vector2(1096,4792),
		Vector2(gym_pos.x+88,4792),gym_pos+Vector2(88,-75)])
	from_parking(game,"MarinaCart",[Vector2(-11540,7867),Vector2(-12160,7913),
		Vector2(-12354,7975),Vector2(-12354,8304),Vector2(-13140,8304),Vector2(-13140,8026),
		Vector2(-13305,8026),quay+Vector2(-90,60),quay+Vector2(-90,2),quay+Vector2(-249,2)])
	from_parking(game,"IslandBus",[Vector2(-11600,8084),Vector2(-10980,8010),
		Vector2(-10880,8180),Vector2(-10880,8370),Vector2(-10750,8568),Vector2(-10016,8568)])
	var vehicle_routes := [
		[Vector2(-2420, 4482), Vector2(-2420, 4852), Vector2(-900, 4852)],
		[Vector2(-2420, 4862), Vector2(-2420, 5202), Vector2(-900, 5202)],
		[Vector2(1102, 5372), Vector2(1102, 5014), Vector2(2434, 5014), Vector2(2434, 4480)],
		[Vector2(-13234, 7910), Vector2(-13234, 7978), Vector2(-13116, 7978),
		 Vector2(-13116, 8670), Vector2(-12384, 8670)],
		[Vector2(-13116, 8304), Vector2(-12384, 8304)]
	]
	for route in vehicle_routes:
		car.park()
		car.position = route[0]
		for target in route.slice(1):
			var travel: Vector2 = target - car.position
			car.heading = posmod(roundi(travel.angle() / (PI / 4.0)), 8)
			var hit := car.move_and_collide(travel)
			if hit:
				check(false, "District road to %s blocked at %s by %s" % [
					target, car.position, hit.get_collider().get_path()])
				break

	for bay_x in [-2345, -2283]:
		car.park()
		car.position = Vector2(-2422, 3968)
		car.heading = 2
		if not await drive_to(Vector2(-2422, 4172)) or not await drive_to(Vector2(bay_x, 4180)):
			continue
		var stopped := false
		for tick in 170:
			await physics_frame
			var input := (Vector2(bay_x, 4083) - car.position).normalized() * 0.55
			car.drive(input, road_bounds, 1.0 / 60)
			for j in car.get_slide_collision_count():
				var collider := car.get_slide_collision(j).get_collider()
				if collider.scene_file_path.ends_with("WheelStop.tscn"):
					stopped = true
			if stopped:
				break
		check(stopped, "Could not park at charger %s" % bay_x)
		check(car.exit_position(player, road_bounds) != Vector2.INF, "Blocked car door at charger %s" % bay_x)

	game.arsenal.wallet.collect(game.vehicle_registry.next_garage_price())
	check(game.vehicle_registry.buy_garage("WaveGarageBack"), "Purchase the garage before testing its passage")
	car.park()
	car.position = Vector2(-1900, 3968)
	car.heading = 2
	for target in [Vector2(-1900, 4392), Vector2(-2100, 4404), Vector2(-2100, 4369)]:
		if not await drive_to(target):
			quit(1)
			return
	game._board_vehicle(car, true)
	player.position = car.position
	for tick in 50:
		await physics_frame
	var gate = game.get_node("Objects/WaveGarageBack/RollerDoor")
	check(gate.get_node("Barrier").disabled, "Garage barrier stayed closed")
	await drive_to(Vector2(-2100, 4327))
	test_streets(game)
	game.free()
	DirAccess.remove_absolute(save_path)
	quit(int(failed))
