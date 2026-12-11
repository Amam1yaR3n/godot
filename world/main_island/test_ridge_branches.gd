extends "res://world/main_island/test_palm_rx.gd"

const PLACES := preload("res://world/main_island/map_places.tres")
const ADDRESSES := {"港湾路": "harbor", "中央大道": "central", "海滩街": "beach"}


func walk(actor: CharacterRig, target: Vector2) -> void:
	game.touch.move_finger = 0
	for tick in 520:
		if actor.position.distance_to(target) <= 2:
			break
		game.touch.movement = actor.position.direction_to(target) * 0.8
		await physics_frame
	game.touch.movement = Vector2.ZERO
	game.touch.move_finger = -1
	if actor.position.distance_to(target) > 2:
		var hit := actor.move_and_collide(actor.position.direction_to(target) * 5, true)
		if hit:
			print("Blocked by ", hit.get_collider().get_path())
	check(actor.position.distance_to(target) <= 2, "Walk to %s, reached %s" % [target, actor.position])


func photo(directory: String, title: String) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Native game window")
		check(frame.save_png(directory.path_join("art/" + title + ".png")) == OK, "Save " + title)


func visit_branch(key: String, at: Vector2) -> void:
	game.player.position = at + Vector2(0, 48)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(90)
	await walk(game.player, at + Vector2(0, 18))
	var door := game._store_door()
	if not check(door != null and door.global_position == at, key + " map marker at functioning door"):
		return
	var directory := door.interior_scene.get_base_dir()
	var clock := game.get_node("StreetEvening")
	clock.apply_hour(13)
	await frames(3)
	await photo(directory, "street_day")
	clock.apply_hour(22)
	await frames(3)
	await photo(directory, "street_night")
	clock.apply_hour(13)
	action(&"interact_vehicle")
	await frames(9)
	check(door.progress > 0 and door.progress < 1, "Door opening")
	await photo(directory, "street_opening")
	await frames(20)
	check(door.progress == 1 and game._shop == null, "Open on street")
	await photo(directory, "street_open")
	action(&"interact_vehicle")
	await frames(25)
	check(door.progress == 0, "Door closes on street")
	await photo(directory, "street_closed")
	action(&"interact_vehicle")
	await frames(25)
	await cross_threshold(Vector2.UP, true)
	var shop := game._shop as Game.GunCounter
	if not check(shop != null and shop.scene_file_path == door.interior_scene and directory.get_file() == key, "Enter branch"):
		return
	await frames(4)
	await photo(directory, "interior")
	var customer_pose := shop.visitor.global_transform
	customer_pose.origin = shop.customer_spot
	var route_hit := KinematicCollision2D.new()
	if shop.visitor.test_move(customer_pose, shop.exit_point - shop.customer_spot, route_hit):
		check(false, "%s customer route blocked by %s at %s" % [key, route_hit.get_collider().get_path(), route_hit.get_position()])
		return
	var counter := shop.counter_area.get_center()
	var shelf := shop.shelf_area.get_center()
	var aisle_y := maxf(shelf.y, counter.y) + 6
	await walk(shop.visitor, Vector2(shop.exit_point.x, counter.y))
	await walk(shop.visitor, counter)
	action(&"interact_vehicle")
	if not check(shop.dialogue.visible and shop.arsenal == game.arsenal, "Shared inventory at counter"):
		return
	shop.dialogue.choices[1].pressed.emit()
	check(shop.menu.visible, "Open workbench")
	shop.menu.dismissed.emit()
	shop.dialogue.navigation.pressed.emit()
	await walk(shop.visitor, Vector2(counter.x, aisle_y))
	await walk(shop.visitor, Vector2(shelf.x, aisle_y))
	await walk(shop.visitor, shelf)
	action(&"interact_vehicle")
	var box := shop.get_node_or_null("WeaponCaseMenu") as Game.GunCounter.CaseMenu
	if not check(box != null and paused, "Open the branch weapon case"):
		return
	box._open_ammo()
	await frames(2)
	if not check(shop.dialogue.visible and shop.dialogue.from_shelf, "Use ammunition shelf"):
		return
	var inventory := game.arsenal
	inventory.reserve[0] -= 1
	var previous := inventory.reserve[0]
	var price := inventory.refill_price(0, inventory.refill_count(0))
	inventory.wallet.collect(price)
	var balance := inventory.wallet.balance
	shop.dialogue.choices[0].pressed.emit()
	shop.dialogue.choices[0].pressed.emit()
	check(inventory.reserve[0] > previous and inventory.wallet.balance == balance - price, "Pay for refill")
	shop.dialogue.navigation.pressed.emit()
	shop.dialogue.navigation.pressed.emit()
	await walk(shop.visitor, Vector2(shelf.x, aisle_y))
	await walk(shop.visitor, Vector2(shop.exit_point.x, aisle_y))
	await cross_threshold(Vector2.DOWN, false)
	check(game._shop == null and game.player.global_position.distance_to(at) < 45, "Return to same address")
	print("Verified Ridge Arms branch ", key, " ", at)


func visit() -> void:
	var selected := ""
	for arg in OS.get_cmdline_user_args():
		if arg in ADDRESSES.values():
			selected = arg
	var addresses := {}
	for i in PLACES.place_names.size():
		if PLACES.place_names[i] != "山脊枪店":
			continue
		var area: String = PLACES.place_areas[i]
		check(not addresses.has(area), "Distinct store address")
		addresses[area] = true
		var key: String = ADDRESSES.get(area, "")
		if key != "" and (selected == "" or selected == key):
			var loc: Vector3 = PLACES.locations[i]
			await visit_branch(key, Vector2(loc.x, loc.y))
			if failed:
				return
	check(addresses.size() == 4 and addresses.has("山脊路"), "Four mapped shops including Ridge Road")
	for area: String in ADDRESSES:
		check(addresses.has(area), "Map marks " + area)



func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	var save_path := "user://ridge_branches_%d.cfg" % OS.get_process_id()
	game.vehicle_registry.save_path = save_path
	game.get_node("Pedestrians").population_seed = 130
	root.add_child(game)
	current_scene = game
	await visit()
	game.queue_free()
	await process_frame
	var mixer_deadline := Time.get_ticks_msec() + 400
	while Time.get_ticks_msec() < mixer_deadline:
		OS.delay_msec(10)
		await process_frame
	DirAccess.remove_absolute(save_path)
	if not failed:
		print("Ridge Arms branch checks passed")
	quit(int(failed))
