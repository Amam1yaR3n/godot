extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_scenery_chunks.gd.

var failed := false

func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, detail: String) -> void:
	if not ok:
		failed = true
		push_error(detail)


func run() -> void:
	var game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	game.set_physics_process(false)
	game.get_node("Traffic").set_physics_process(false)
	game.get_node("Pedestrians").set_physics_process(false)
	var chunks = game.get_node("SceneryChunks")
	var home: Vector2 = game.player.position
	var shop_path := NodePath("Objects/CommercialDistricts/CapeRetailWalk/CornerBooksFront")
	check(not game.has_node(shop_path), "A distant shop was instantiated at startup")

	var yard_car := game.find_children("YardCoralSedan*", "CharacterBody2D", true, false)[0] as CharacterBody2D
	yard_car.position = home + Vector2(-30, 120)
	var parked := yard_car.position
	var car = game.get_node("Objects/MidengineSupercar")
	game.car = car
	game._driving = true
	# Exercise sustained top speed across several cell boundaries independently
	# of random traffic and the shapes of the streets in this test corridor.
	car.collision_mask = 0
	car.global_position = Vector2(-11000, 9000)
	car.heading = 0
	game.player.position = car.position
	game.camera.set_driving(true)
	var zoom_out := InputEventAction.new()
	zoom_out.action = "camera_zoom_out"
	zoom_out.pressed = true
	game.camera._unhandled_input(zoom_out)
	game.camera.reset_smoothing()
	var top_speed := 0.0
	var max_regions := 0
	for i in 640:
		await physics_frame
		var view := root.canvas_transform.affine_inverse() * root.get_visible_rect()
		for key: Rect2i in chunks._regions(chunks._cell_rect(view)):
			check(chunks.active.has(key) and (not chunks._installing or chunks._installing.region != key),
					"Visible region incomplete while driving at %s" % car.position)
		max_regions = maxi(max_regions, chunks.active.size())
		car.drive(Vector2.RIGHT, game._map_bounds, 1.0 / 60, true)
		game.player.position = car.position
		top_speed = maxf(top_speed, car.velocity.length())
	check(top_speed >= car.drive_speed - 1, "The run did not reach the car's top speed")
	check(is_equal_approx(game.camera.zoom.x, 0.25), "Driving camera did not reach its widest zoom")
	check(max_regions < chunks.paths.size() / 2, "Most of the island was active on a single route")

	# Snap to a different district and back. The shop and its collision must
	# appear together, then be released, while the moved vehicle retains its state.
	car.position = Vector2(770, 4700)
	game.player.position = car.position
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	chunks.update_view()
	var shop: Node = game.get_node_or_null(shop_path)
	check(shop != null, "Shop missing after jumping to a distant district")
	if shop:
		await physics_frame
		var foot := shop.get_node("Footprint/Rear") as CollisionPolygon2D
		var center := Vector2.ZERO
		for vertex in foot.polygon:
			center += vertex
		var query := PhysicsPointQueryParameters2D.new()
		query.position = foot.to_global(center / foot.polygon.size())
		var hits := foot.get_world_2d().direct_space_state.intersect_point(query)
		check(hits.any(func(hit): return hit.collider == foot.get_parent()),
				"The shop collider did not enter the physics world")
	car.position = home
	game.player.position = home
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	for i in 150:
		await process_frame
	check(not game.has_node(shop_path), "The district was retained after returning home")
	check(is_instance_valid(yard_car) and yard_car.position == parked, "A moved car reset on revisiting its block")
	print("Top speed %.0f, camera %.2fx, peak %d/%d regions" % [
			top_speed, game.camera.zoom.x, max_regions, chunks.paths.size()])
	game.queue_free()
	for i in 4:
		await process_frame
	quit(int(failed))
