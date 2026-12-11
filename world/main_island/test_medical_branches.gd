extends "res://world/main_island/test_palm_rx.gd"
## Walk in from a public footpath, buy both doses, and leave at the same address.
const PLACES := preload("res://world/main_island/map_places.tres")


func store_frame(directory: String, filename: String) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		check(image.get_size() == Vector2i(2304, 1280), "Native game window")
		check(image.save_png(directory.path_join("art/" + filename + ".png")) == OK, "Write medical branch frame")


func examine(at: Vector2, sidewalk: Vector2, room: String, street_frames: bool) -> void:
	if failed:
		return
	game.player.position = sidewalk
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(75)
	var door: StorefrontDoor
	for candidate: StorefrontDoor in get_nodes_in_group("enterable_doors"):
		if candidate.global_position.distance_to(at) < 2:
			door = candidate
			break
	if not check(door != null and door.interior_scene.ends_with(room + ".tscn"), "Mapped doorway " + room):
		return
	var directory := door.interior_scene.get_base_dir()
	var clock := game.get_node("StreetEvening")
	clock.apply_hour(13)
	if room == "CivicWest":
		await walk(game.player, Vector2(-710, 5585))
	await walk(game.player, at + Vector2(0, 19))
	if door.opened:
		action(&"interact_vehicle")
		await frames(25)
	if street_frames:
		await store_frame(directory, "street_day")
		clock.apply_hour(22)
		await frames(3)
		await store_frame(directory, "street_night")
		clock.apply_hour(13)
	if not door.opened:
		action(&"interact_vehicle")
	await frames(9)
	if street_frames:
		await store_frame(directory, "street_opening")
	await frames(18)
	if street_frames:
		await store_frame(directory, "street_open")
	if not check(door.progress == 1.0 and game._shop == null, "Fully open onto the street"):
		return
	action(&"interact_vehicle")
	await frames(26)
	if not check(door.progress == 0.0, "Door closes again"):
		return
	if street_frames:
		await store_frame(directory, "street_closed_again")
	action(&"interact_vehicle")
	await frames(26)
	await cross_threshold(Vector2.UP, true)
	var shop := game._shop as Game.FoodCounter
	if not check(shop != null and shop.scene_file_path == door.interior_scene, "Enter " + room):
		return
	await store_frame(directory, "branch_in_game")
	var spot := shop.register_area.get_center()
	if room == "CivicWest":
		await walk(shop.visitor, Vector2(shop.exit_point.x, spot.y))
	await walk(shop.visitor, spot)
	for name_and_price: Array in [["治疗药", 14], ["肾上腺素急救笔", 45]]:
		action(&"interact_vehicle")
		if not check(shop.menu.visible and shop.menu.stock.size() == (14 if room == "BeachPalmRx" else 12), "Reach counter " + room):
			return
		await frames(15)
		var wanted: Button
		for choice: Button in shop.menu.choices.get_children():
			if choice.text == name_and_price[0]:
				wanted = choice
		if not check(wanted != null, "Medication available"):
			return
		var cash := shop.wallet.balance
		await select_choice(shop, wanted)
		if not check(not shop.wallet.medicines[0].is_empty() and shop.wallet.balance == cash - int(name_and_price[1]), "Pay once"):
			return
		action(&"medicine_slot_1")
		check(shop.wallet.medicines[0].is_empty(), "Consume one unit on press")

	await walk(shop.visitor, Vector2(shop.exit_point.x, spot.y))
	await cross_threshold(Vector2.DOWN, false)
	if not check(game._shop == null and game.player.global_position.distance_to(at) < 45, "Return to same entrance"):
		return
	print("Verified ", room, " at ", at)


func visit() -> void:
	var marked := 0
	for name in PLACES.place_names:
		if name in ["社区诊所", "海景医院", "棕榈药房"]:
			marked += 1
	check(marked == 5, "Five marked medicine outlets")
	await examine(Vector2(1392,5232), Vector2(1395,5277), "CivicEast", true)
	await examine(Vector2(4533,-1218), Vector2(4518,-1172), "HospitalPharmacy", true)
	await examine(Vector2(4659,-1228), Vector2(4656,-1172), "HospitalPharmacy", false)
	await examine(Vector2(10641,-6265), Vector2(10655,-6253), "BeachPalmRx", true)
	await examine(Vector2(-648,5564), Vector2(-716,5613), "CivicWest", true)


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	var save_path := OS.get_temp_dir().path_join("test_medical_branches_%d.cfg" % OS.get_process_id())
	game.vehicle_registry.save_path = save_path
	game.get_node("Pedestrians").population_seed = 130
	root.add_child(game)
	current_scene = game
	await visit()
	game.queue_free()
	await process_frame
	# Street ambience drains in wall time when headless physics is uncapped.
	var mixer_deadline := Time.get_ticks_msec() + 400
	while Time.get_ticks_msec() < mixer_deadline:
		OS.delay_msec(10)
		await process_frame
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(save_path)
	if not failed:
		print("Medical storefronts, return routes, checkout and single doses passed")
	quit(int(failed))
