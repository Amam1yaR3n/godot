extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_pedestrians.gd.

const Looks := preload("res://characters/crowd/resident_appearance.gd")
var game: Node2D
var population
var previous := {}
var previous_customers := {}
var failed := false


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, detail: String) -> void:
	if not ok:
		push_error(detail)
		failed = true


func observe(frames: int, initial := false) -> void:
	for tick in frames:
		await physics_frame
		var view := root.get_canvas_transform().affine_inverse() * root.get_visible_rect()
		var current := {}
		var customers := {}
		for door: Vector2 in population._customers:
			var walker = population._customers[door]
			customers[walker.actor.get_instance_id()] = door
		for w in population.active:
			var id: int = w.actor.get_instance_id()
			current[id] = w.actor.position
			if not initial and not previous.has(id) and view.grow(32).has_point(w.actor.position):
				if previous_customers.has(id) and w.actor.position.distance_to(previous_customers[id]) < 12:
					continue
				var exited_car := false
				for trip in game.traffic.trips.values():
					if trip.parked_by_npc and trip.driver_seed == w.appearance_seed and trip.car.door_distance(w.actor.position) < 24:
						exited_car = true
						break
				check(exited_car, "Pedestrian appeared on camera away from their parked car")
		for id in previous:
			if not current.has(id):
				var entered_shop: bool = customers.has(id) and customers[id].distance_to(previous[id]) < 12
				check(entered_shop or not view.grow(32).has_point(previous[id]), "Pedestrian disappeared on camera away from a door")
		check(current.size() <= population.MAX_ACTIVE, "Active pedestrian limit exceeded")
		previous = current
		previous_customers = customers


func relocate(point: Vector2) -> void:
	game.player.position = point
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()


func check_police_wardrobe() -> void:
	const Officer := preload("res://characters/police/officer.gd")
	const Scene := preload("res://characters/police/lean/LeanOfficer.tscn")
	var originals: Array[PackedByteArray] = []
	for build in Officer.BUILDS:
		originals.append(build.parts.get_image().get_data())
	var first := PackedByteArray()
	for appearance_seed: int in [2, 5, 2]:
		var officer: Officer = Scene.instantiate()
		officer.appearance_seed = appearance_seed
		game.add_child(officer)
		var walk := officer.walk_texture.get_image().get_data()
		if first.is_empty():
			first = walk
		else:
			check((walk == first) == (appearance_seed == 2), "Officer appearance changed across spawns")
		officer.free()
	for index in Officer.BUILDS.size():
		check(Officer.BUILDS[index].parts.get_image().get_data() == originals[index],
				"Spawning an officer modified a shared uniform or portrait")


func check_beach_wardrobe() -> void:
	var stations := {}
	for bucket: Array in population._stations.values():
		for station: Array in bucket:
			stations[station[0].district] = station
	var water_styles := {}
	var casual_beach := false
	for district: String in ["beach", "shore", "street", "shops"]:
		check(stations.has(district), "Missing station type "+district)
		if not stations.has(district):
			continue
		var station: Array = stations[district]
		for i in (48 if district == "beach" else 12):
			population._spawn(station, station[2])
			var w = population.active.pop_back()
			var look: Dictionary = w.actor.look
			check(look == population.appearance.resolve(w.appearance_seed, district == "beach"), "Appearance changed on activation")
			if look.has("swimwear"):
				check(district == "beach", "Swimwear generated outside the beach")
				water_styles[look.swimwear] = true
			elif district == "beach":
				casual_beach = true
			w.actor.free()
	check(water_styles.size() == Looks.Swimwear.size() and casual_beach, "Beach assortment incomplete")


func reactivate(walker) -> void:
	walker.actor.free()
	population._activate(walker)
	population.active.erase(walker)


func check_consumption(walker, paused: bool) -> void:
	# An unobstructed route isolates the interaction from collisions and route-end pauses.
	var route = population.Walkway.new()
	route.points = PackedVector2Array([Vector2(20000, 0), Vector2(20400, 0)])
	route.distances = PackedFloat64Array([0, 400])
	route.length = 400
	walker.route = route
	walker.distance = 200
	walker.direction = 1
	walker.actor.position = walker.location()
	walker.pause = 3.0 if paused else 0.0
	walker.idle_in = 100.0
	var item = walker.carried_item
	for attempt in 64:
		walker.next_use_in = 0.0
		population._update_item(walker, 1.0 / 60.0)
		if item.consuming:
			break
	check(item.consuming, "Idle and walking residents can start consuming their item")
	var start: Vector2 = walker.actor.position
	var raised := false
	for tick in 60:
		population._walk(walker, 1.0 / 60.0)
		population._update_item(walker, 1.0 / 60.0)
		if not walker.carried_item:
			break
		if walker.actor.hands[CharacterRig.Hand.RIGHT].position.y <= -30:
			raised = true
	var moved := start.distance_to(walker.actor.position)
	check(raised and item.is_queued_for_deletion() and walker.carried_item == null, "Resident must raise and consume the item")
	check(moved < 0.01 if paused else moved > 8.0, "Eating or drinking changed the resident's walking state")
	reactivate(walker)
	check(walker.carried_item == null, "Consumed item respawned")


func check_carried_items() -> void:
	var carriers := 0
	var seen := {}
	var checked_drop := false
	var station: Array = population._stations.values()[0][0]
	population._rng.seed = 2711
	for i in 500:
		population._spawn(station, station[2])
		var walker = population.active.pop_back()
		var item = walker.carried_item
		if is_instance_valid(item):
			carriers += 1
			var original: String = item.item_name
			if not seen.has(original):
				check(not item.visible and item.held_sprite.get_parent() == walker.actor.grip(CharacterRig.Hand.RIGHT),
						"Resident item must be held on the right grip")
				reactivate(walker)
				item = walker.carried_item
				check(item.item_name == original, "Returning resident changed their item")
				if item.shows_clock:
					var combat = walker.actor.get_node("Combat")
					combat._knock_out(true)
					population._update_item(walker)
					check(item == walker.carried_item and not item.visible and not item.held_sprite.visible, "Phone dropped on knockout")
					walker.condition = combat.save_condition()
					reactivate(walker)
					check(walker.carried_item.item_name == original and not walker.carried_item.held_sprite.visible,
							"Returning unconscious resident lost or exposed their phone")
				else:
					check_consumption(walker, seen.size() % 2 == 0)
				seen[original] = true
			elif not checked_drop and not item.shows_clock:
				walker.actor.get_node("Combat")._knock_out(true)
				population._update_item(walker)
				check(item.visible and item.get_parent() == game.get_node("Objects") and item.global_scale.is_equal_approx(Vector2.ONE),
						"A dropped consumable must remain pickable at its original scale")
				reactivate(walker)
				check(walker.carried_item == null, "Dropped consumable respawned")
				item.free()
				checked_drop = true
		walker.actor.free()
	check(checked_drop and seen.size() == population.ITEMS.size(), "Ambient item variety")
	check(carriers >= 25 and carriers <= 75, "Carrier frequency outside expected range for 500 residents: %d" % carriers)


func run() -> void:
	var locks := Looks.new()
	var rolled := locks.resolve(13)
	locks.body_shape = "market_child"
	var locked := locks.resolve(13)
	check(Looks.CATALOG.data.parts[locked.body_shape].id == "market_child", "Body lock ignored")
	check(rolled.hair_style == locked.hair_style and rolled.skin_color == locked.skin_color,
			"Locking one component rerolled other components")
	game = load("res://world/IslandGame.tscn").instantiate()
	population = game.get_node("Pedestrians")
	population.population_seed = 1803
	game.get_node("Traffic")._rng.seed = 1952
	root.add_child(game)
	check(game.get_node("Objects").get_children().all(func(node): return not node.is_in_group("everyday_items")), "Preplaced street items")
	await observe(15, true)
	check(population.active.size() >= 4, "Empty starting street")
	if population.active.is_empty():
		quit(1)
		return
	var home: Vector2 = game.player.position
	var held = population.active[0]
	held.actor.interacting = true
	relocate(Vector2(-10045,8550))
	await observe(280)
	check(population.active.has(held), "Interacting pedestrian recycled")
	held.actor.interacting = false
	var retired: Dictionary = {}
	for w in population.sleeping:
		retired[w.appearance_seed] = w.look.duplicate()
	check(not retired.is_empty(), "Distant pedestrians stayed active")
	# Place a remembered resident just outside the actual camera, inside the refill area.
	var view: Rect2 = root.get_canvas_transform().affine_inverse() * root.get_visible_rect()
	var revisit := home
	for w in population.sleeping:
		if population._clear(w.location()):
			revisit = w.location()
			break
	relocate(revisit + Vector2(view.size.x * 0.5 + 150, 0))
	await observe(25)
	for i in 200:
		game.player.position.x -= 3.25
		await observe(1)
	var restored := 0
	for w in population.active:
		if retired.has(w.appearance_seed):
			check(w.actor.look == retired[w.appearance_seed], "Returning pedestrian changed appearance")
			restored += 1
	check(restored > 0, "No previous pedestrians returned")
	relocate(Vector2(10000,0))
	await observe(230)
	var before_expiry: Array = population.sleeping.duplicate()
	population._elapsed += population.MEMORY_SECONDS + 1
	await observe(25)
	for walker in before_expiry:
		check(not population.sleeping.has(walker), "Expired residents still held in memory")
	for walker in population.sleeping:
		check(population._elapsed - walker.slept_at <= population.MEMORY_SECONDS, "Newly retired resident has an expired timestamp")
	relocate(home)
	game._equip(game.PISTOL)
	game._try_fire(home + Vector2.UP * 100)
	var before_shot: Array = population.active.duplicate()
	await observe(120)
	for walker in population.active:
		check(before_shot.has(walker) or not population._near_gunfire(walker.actor.position), "Gunfire prevents local refills")
	population._elapsed += population.Combat.SHOT_QUIET_SECONDS - 3.0
	game._try_fire(home + Vector2.RIGHT * 100)
	population._elapsed += 5.0
	await observe(30)
	check(population._near_gunfire(home), "A second shot postpones local refills")
	for walker in population.active:
		check(before_shot.has(walker) or not population._near_gunfire(walker.actor.position), "Local refills stay suspended after a second shot")
	check(not population._near_gunfire(home + Vector2(1800, 0)), "Distant streets remain eligible for spawning")
	population._elapsed += population.Combat.SHOT_QUIET_SECONDS
	await observe(100)
	check(not population.active.is_empty(), "Pedestrians gradually return after quiet")
	check_police_wardrobe()
	check_beach_wardrobe()
	check_carried_items()
	if not failed:
		print("Pedestrian appearance, visibility, recovery and expiry passed.")
	quit(1 if failed else 0)
