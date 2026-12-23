extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_scenery_chunks.gd.

## Append -- --test-mobile-streaming to cover the interpolated camera on slow devices.
const Budget := preload("res://world/main_island/appearance_budget.gd")
var failed := false

func _initialize() -> void:
	if "--test-mobile-streaming" in OS.get_cmdline_user_args():
		Budget.limited = true
		Engine.physics_ticks_per_second = Budget.LIMITED_PHYSICS_HZ
		physics_interpolation = true
	call_deferred("run")


func check(ok: bool, detail: String) -> void:
	if not ok:
		failed = true
		push_error(detail)


func jump(game, car, point: Vector2) -> void:
	car.position = point
	game.player.position = point
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()


func settle(chunks) -> void:
	for i in 1500:
		if Budget.limited:
			# Fixed-FPS headless steps can run faster than the wall-clock prefetch timer.
			chunks._next_prefetch_us = 0
		await process_frame
		if not chunks._settled_areas.is_empty():
			return
	check(false, "District failed to finish streaming")


func check_region_contents(game, region) -> void:
	var mounted := {}
	for scene in [region.core, load(region.detail_path)]:
		var source: Node = scene.instantiate()
		for group in source.get_children():
			var target: NodePath = group.get_meta(&"target")
			if target.get_name(0) == &"City":
				target = NodePath("City/Terrain/" + str(target.slice(1)))
			var block: Node = game.get_node(target)
			var previous := -1
			for sibling in block.get_children():
				var order: int = sibling.get_meta(&"placement_order")
				check(order > previous, "Duplicate or out-of-order placement under %s" % target)
				previous = order
			for placement in group.get_children():
				var item := block.get_node_or_null(NodePath(placement.name))
				check(item != null, "Placement missing after returning: %s/%s" % [target, placement.name])
				mounted[item] = true
		source.free()
	check(mounted.size() == region.mounted.size(), "Unexpected number of mounted placements")
	for item in region.mounted:
		check(mounted.has(item), "Region tracked the wrong node")


func check_damage_recovery(game, car, parked_car, away: Vector2) -> void:
	const Breakage := preload("res://street_props/vehicle_breakage.gd")
	const LAMP := ^"Objects/StreetScenery/HarborRoad/GooseneckLamp57"
	const BAY := ^"Objects/StreetScenery/BayGardens"
	const SITE := Vector2(-9180, 8620)
	var chunks = game.get_node("SceneryChunks")
	var bay := game.get_node(BAY) as Node2D
	var parked_at: Vector2 = parked_car.position
	jump(game, car, SITE)
	await settle(chunks)
	var lamp := game.get_node(LAMP) as StaticBody2D
	var rope := bay.get_node("QuayRopePanel10") as StaticBody2D
	var velocity := Vector2.UP * 200
	Breakage.try_break(lamp, velocity, 200, 1, null, lamp.global_position)
	# Strike the terminal post at the seam between two streaming cells.
	Breakage.try_break(rope, velocity, 200, 1, null, rope.to_global(Vector2(32, 0)))
	var linked: Dictionary = bay.get_meta(&"repair_links", {})
	check(linked.has(&"QuayRopePanel10") and linked.has(&"QuayRopePanel11"), "Cross-cell rope hit was not linked")
	chunks._process(chunks.REPAIR_DELAY + 1)
	check(lamp.has_node("BrokenTop") and lamp.collision_layer == 0, "Lamp repaired in view")

	jump(game, car, away)
	await settle(chunks)
	check(not game.has_node(LAMP), "Damaged district did not unload")
	var before_pause: float = chunks._play_seconds
	paused = true
	for i in 4:
		await process_frame
	check(chunks._play_seconds == before_pause, "Paused time counted toward repairs")
	paused = false
	chunks._process(chunks.REPAIR_DELAY * 0.6)
	jump(game, car, SITE)
	await settle(chunks)
	check(game.get_node(LAMP).has_node("BrokenTop"), "Quick return repaired the lamp")
	jump(game, car, away)
	await settle(chunks)
	chunks._process(chunks.REPAIR_DELAY * 0.6)
	jump(game, car, SITE)
	await settle(chunks)
	check(game.get_node(LAMP).has_node("BrokenTop"), "Separate absences accumulated")

	parked_car.global_position = bay.get_node("QuayRopePanel11").global_position
	jump(game, car, away)
	await settle(chunks)
	chunks._process(chunks.REPAIR_DELAY + 1)
	jump(game, car, SITE)
	await settle(chunks)
	lamp = game.get_node(LAMP)
	check(not lamp.has_node("BrokenTop") and lamp.get_node("Art").visible and lamp.collision_layer != 0
			and lamp.get_node("Pool").emission == lamp.get_node("Glow"), "Lamp art, light and collision did not recover together")
	for member in ["QuayRopePanel10", "QuayRopePanel11"]:
		check(bay.get_node(member).has_node("FallingPosts"), "Parked car failed to protect " + member)

	parked_car.position = parked_at
	chunks._process(chunks.REPAIR_DELAY + 1)
	check(bay.get_node("QuayRopePanel11").has_node("FallingPosts"), "Moving the car repaired a visible rope")
	jump(game, car, away)
	await settle(chunks)
	chunks._process(chunks.REPAIR_DELAY + 1)
	jump(game, car, SITE)
	await settle(chunks)
	for member in ["QuayRopePanel10", "QuayRopePanel11"]:
		check(not bay.get_node(member).has_node("FallingPosts"), "Vacated rope did not recover: " + member)
	check(not bay.has_meta(&"repair_links"), "Repaired ropes retained their link records")
	lamp = game.get_node(LAMP)
	var query := PhysicsPointQueryParameters2D.new()
	query.position = lamp.global_position
	check(lamp.get_world_2d().direct_space_state.intersect_point(query).any(func(hit): return hit.collider == lamp),
			"Repaired lamp has no physical footing")
	check(Breakage.try_break(lamp, velocity, 200, 1, null, lamp.global_position) > 0 and lamp.has_node("BrokenTop"),
			"Repaired lamp could not be broken again")
	print("Scenery repairs: pause, continuous absence, lamp, parked vehicle and cross-cell ropes checked")


func run() -> void:
	var game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	game.set_physics_process(false)
	game.get_node("Traffic").set_physics_process(false)
	game.get_node("Pedestrians").set_physics_process(false)
	var chunks = game.get_node("SceneryChunks")
	if Budget.limited:
		chunks._mobile = true
	var home: Vector2 = game.player.position
	var shop_path := NodePath("Objects/CommercialDistricts/CapeRetailWalk/WalkupCoffeeFront")
	check(not game.has_node(shop_path), "A distant shop was instantiated at startup")

	var yard_car := game.find_children("YardCoralSedan*", "CharacterBody2D", true, false)[0] as CharacterBody2D
	yard_car.position = home + Vector2(-30, 120)
	var parked := yard_car.position
	var car = preload("res://vehicles/midengine_supercar/MidengineSupercar.tscn").instantiate()
	game.get_node("Objects").add_child(car)
	game.car = car
	game._driving = true
	# Exercise sustained top speed across several cell boundaries independently
	# of random traffic and the shapes of the streets in this test corridor.
	car.collision_mask = 0
	car.global_position = Vector2(-11000, 9000)
	car.heading = 0
	game.player.position = car.position
	game.camera.vehicle = car
	game.camera.reset_smoothing()
	var top_speed := 0.0
	var max_regions := 0
	var hz := Engine.physics_ticks_per_second
	for i in roundi(640.0 * hz / 60.0):
		await physics_frame
		var view := root.canvas_transform.affine_inverse() * root.get_visible_rect()
		for key: Rect2i in chunks._regions(chunks._cell_rect(view)):
			check(chunks.active.has(key), "Visible region missing at %s" % car.position)
			var region = chunks.regions[key]
			if region.core_job:
				for group in region.core_job.cell.get_children():
					var coverage: Rect2 = group.get_meta(&"coverage")
					for item in group.get_children():
						var bounds: Rect2 = item.get_meta(&"placement_bounds", coverage)
						check(not bounds.intersects(view), "Visible placement %s pending at %s" % [item.name, car.position])
		max_regions = maxi(max_regions, chunks.active.size())
		car.drive(Vector2.RIGHT, game._map_bounds, 1.0 / hz, true)
		game.player.position = car.position
		top_speed = maxf(top_speed, car.velocity.length())
	check(top_speed >= car.drive_speed - 1, "The run did not reach the car's top speed")
	var expected_zoom: float = game.camera.target_zoom() if Budget.limited else game.camera.FAST_ZOOM
	check(is_equal_approx(game.camera.zoom.x, expected_zoom), "Camera did not settle at top-speed framing")
	check(max_regions < chunks.regions.size() / 2, "Most of the island was active on a single route")

	# Snap to a different district and back. The shop and its collision must
	# appear together, then be released, while the moved vehicle retains its state.
	var destination := Vector2(770, 4700)
	var floor_path := ^"City/Terrain/CommercialPaving/CapeRetailWalk/CoffeeApron"
	var flowers := ^"Objects/IslandMeadows/CivicFieldSunshineMimosa1"
	jump(game, car, destination)
	var apron := game.get_node_or_null(floor_path) as TileMapLayer
	check(apron != null and not apron.get_used_cells().is_empty(), "Missing floor on the jump frame")
	check(not game.has_node(flowers), "Distant decorations blocked the jump frame")
	var shop: Node = game.get_node_or_null(shop_path)
	check(shop != null, "Shop missing after jumping to a distant district")
	if shop:
		await physics_frame
		var foot := shop.get_node("Footprint/CoffeeBar") as CollisionPolygon2D
		var center := Vector2.ZERO
		for vertex in foot.polygon:
			center += vertex
		var query := PhysicsPointQueryParameters2D.new()
		query.position = foot.to_global(center / foot.polygon.size())
		var hits := foot.get_world_2d().direct_space_state.intersect_point(query)
		check(hits.any(func(hit): return hit.collider == foot.get_parent()),
				"The shop collider did not enter the physics world")
	# Reverse while decoration reads are outstanding, then while some nodes
	# have already been retired. Both cases must restore the authored order.
	jump(game, car, home)
	await process_frame
	jump(game, car, destination)
	await settle(chunks)
	check(game.has_node(flowers), "Flowers never arrived")
	var key := Rect2i(0, 4, 1, 1)
	var region = chunks.regions[key]
	jump(game, car, home)
	chunks._unload(key, Time.get_ticks_usec())
	check(region.retiring and not region.mounted.is_empty(), "Partial retirement was not exercised")
	jump(game, car, destination)
	check(game.has_node(floor_path) and game.has_node(shop_path), "Missing priority placement on return")
	await settle(chunks)
	check_region_contents(game, region)
	jump(game, car, home)
	await settle(chunks)
	check(not game.has_node(shop_path), "The district was retained after returning home")
	check(is_instance_valid(yard_car) and yard_car.position == parked, "A moved car reset on revisiting its block")
	print("Top speed %.0f, camera %.2fx, peak %d/%d regions" % [
			top_speed, game.camera.zoom.x, max_regions, chunks.regions.size()])
	await check_damage_recovery(game, car, yard_car, destination)
	# A teleport can land between two mobile prefetch slices.
	chunks._mobile = true
	chunks._next_prefetch_us = Time.get_ticks_usec() + 50000
	jump(game, car, destination)
	check(game.has_node(shop_path) and game.has_node(floor_path), "Mobile prefetch delayed visible geometry on arrival")
	game.queue_free()
	for i in 4:
		await process_frame
	quit(int(failed))
