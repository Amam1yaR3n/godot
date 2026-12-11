extends "res://world/main_island/test_customs_shop.gd"

const PLACES := preload("res://world/main_island/map_places.tres")
const BRANCHES := {
	"harbor": ["环岛公路", Vector2(-12314, 9221), 190.0],
	"lagoon": ["林苑巷", Vector2(6179, -411), 126.0],
	"central": ["图书馆大道", Vector2(1962, 3330), 240.0],
	"ridge": ["山脊路", Vector2(7633, -6877), 128.0],
}
const ART := "res://buildings/apex_customs/art/"


func photo(key: String, state: String) -> void:
	if "--capture" not in OS.get_cmdline_user_args():
		return
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	check(frame.get_size() == Vector2i(2304, 1280), "Native game viewport")
	check(frame.save_png(ART + key + "_" + state + ".png") == OK, "Save " + state)


func focus_player(at: Vector2) -> void:
	game.player.global_position = at
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(65)


func interact() -> void:
	var event := InputEventAction.new()
	event.action = &"interact_vehicle"
	event.pressed = true
	root.push_input(event, true)


func visit_branch(key: String) -> void:
	var row: Array = BRANCHES[key]
	var origin: Vector2 = row[1]
	door_position = origin + Vector2(-43, 29)
	approach_distance = row[2]
	var mapped := false
	for i in PLACES.locations.size():
		if PLACES.place_names[i] == "巅峰汽车改装" and PLACES.place_areas[i] == row[0]:
			var loc: Vector3 = PLACES.locations[i]
			mapped = mapped or Vector2(loc.x, loc.y) == door_position
	check(mapped, key + " map points to the shutter")
	var clock := game.get_node("StreetEvening")
	clock.apply_hour(13)
	await focus_player(origin + Vector2(0, 35))
	await photo(key, "day")
	clock.apply_hour(22)
	await frames(6)
	await photo(key, "night")
	clock.apply_hour(13)
	await focus_player(origin + Vector2(76, 42))
	var door := game._store_door()
	check(door != null and door.name == "ApexEntrance", key + " reception reachable")
	if door:
		interact()
		await frames(7)
		check(door.progress > 0 and door.progress < 1, "Reception opens")
		await photo(key, "opening")
		await frames(30)
		check(door.progress == 1, "Reception door fully open")
		await photo(key, "open")
		interact()
		await frames(28)
		check(door.progress == 0, "Reception closes")
	var car := await arrive(Sedan)
	game.arsenal.wallet.collect(12000)
	await frames(16)
	var balance := game.arsenal.wallet.balance
	tap(game.customs_shop.buttons[0])
	check(car.upgrade_levels[0] == 1 and game.arsenal.wallet.balance == balance-900, "Purchase at " + key)
	await photo(key, "service")
	await depart(car)
	game._leave_vehicle(door_position + Vector2(60, 24))
	car.queue_free()
	await frames(2)
	var long_vehicle := await arrive(Convoy)
	await depart(long_vehicle)
	game._leave_vehicle(door_position + Vector2(60, 24))
	long_vehicle.queue_free()
	await frames(2)
	print("Checked Apex ", key)


func run() -> void:
	start_game()
	check(PLACES.place_names.count("巅峰汽车改装") == 5, "Five functional customs markers")
	var selected := OS.get_cmdline_user_args()
	for key: String in BRANCHES:
		if selected.has(key) or not BRANCHES.keys().any(func(k): return selected.has(k)):
			await visit_branch(key)
	game.queue_free()
	await process_frame
	var deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < deadline:
		OS.delay_msec(10)
		await process_frame
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(save_path)
	quit(int(failed))
