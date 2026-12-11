extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Tools := preload("res://ui/desktop_tools/desktop_tools.gd")
var failed := false


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, detail: String) -> void:
	if not ok:
		failed = true
		push_error(detail)


func key(code: Key, physical := KEY_NONE, command := false) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.physical_keycode = physical
	event.meta_pressed = command
	event.pressed = true
	root.push_input(event, true)
	event.pressed = false
	root.push_input(event, true)


func run() -> void:
	var game: Game = load("res://world/IslandGame.tscn").instantiate()
	var path := "user://test_desktop_tools_%d.cfg" % OS.get_process_id()
	game.vehicle_registry.save_path = path
	root.add_child(game)
	current_scene = game
	await physics_frame
	await process_frame
	var panel := game.get_node_or_null("DesktopTools") as Tools
	if "--touch-controls" in OS.get_cmdline_user_args():
		key(KEY_F2)
		key(KEY_K)
		check(panel == null and not paused, "Touch mode excludes the desktop tools")
		await finish(game, path)
		return
	key(KEY_K, KEY_K, true)
	check(not paused, "Command-K stays available to the host")
	key(KEY_NONE, KEY_K)
	check(panel != null and panel.visible and paused, "The physical K key opens the panel")
	key(KEY_K)
	check(not paused, "K closes the panel")
	key(KEY_F2)
	check(panel != null and panel.visible and paused, "F2 opens a modal during gameplay")
	if failed:
		quit(1)
		return
	var card: Control = panel.get_node("Shade/Center/Card")
	await process_frame
	check(root.get_visible_rect().encloses(card.get_global_rect()), "Panel fits viewport")
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--capture="):
			await RenderingServer.frame_post_draw
			var frame := root.get_texture().get_image()
			check(frame.get_size() == Vector2i(2304, 1280), "Native target size")
			check(frame.save_png(argument.trim_prefix("--capture=")) == OK, "Save rendered game frame")
	check(panel.model.item_count == panel.Names.MODELS.size(), "Every named model is selectable")
	var sedan := panel.model.selected
	for i in panel.model.item_count:
		panel._select_model(i)
	panel._select_model(sedan)
	panel.paint.select(4)
	var objects := game.get_node("Objects")
	var before := objects.get_child_count()
	panel.get_node("%Spawn").pressed.emit()
	check(objects.get_child_count() == before + 1, "Spawn on an available road")
	if failed:
		quit(1)
		return
	var car := objects.get_child(-1) as VehicleChassis
	check(car != null and car.has_meta("paint_color") and car.get_meta("paint_color") == 3, "Selected paint applied")
	check(car.global_position.distance_to(game.player.global_position) >= 48, "Spawn clears player")
	panel.get_node("%Spawn").pressed.emit()
	if objects.get_child_count() > before + 1:
		var next := objects.get_child(-1) as VehicleChassis
		check(car.global_position.distance_to(next.global_position) > 16, "Repeated spawn clears parked car")
	else:
		check(panel.status.text == "附近道路无空位", "No space reported")
	panel.cash.text_submitted.emit("12345")
	var saved := ConfigFile.new()
	check(saved.load(path) == OK and saved.get_value("estate", "balance") == 12345, "Cash saved")
	panel.cash.text_submitted.emit("-1")
	panel.cash.text_submitted.emit("9223372036854775808")
	check(game.arsenal.wallet.balance == 12345, "Invalid cash rejected")
	panel.cash.text_submitted.emit("0")
	check(game.arsenal.wallet.balance == 0, "Zero cash accepted")
	panel.get_node("%Stars").item_selected.emit(6)
	check(panel.wanted.level == 6 and panel.wanted.phase == panel.wanted.Phase.SEARCH, "Six-star dispatch")
	panel.get_node("%Stars").item_selected.emit(1)
	check(panel.wanted.level == 1, "Lower the active wanted level")
	panel.wanted.report_bank_alarm(game.player.global_position, 4)
	panel.get_node("%Stars").item_selected.emit(0)
	check(panel.wanted.phase == panel.wanted.Phase.CLEAR and panel.wanted.pending_crimes.is_empty(), "Cancel active and pending police")
	panel.get_node("%Speed").item_selected.emit(2)
	check(game.walk_speed == 4 * panel.base_speed, "Speed multiplier")
	var clock := game._clock
	var time_speed: OptionButton = panel.get_node("%TimeSpeed")
	check(time_speed.get_selected_id() == 1 and clock.time_multiplier == 1.0, "Clock starts at normal speed")
	var fast := time_speed.get_item_index(60)
	time_speed.select(fast)
	time_speed.item_selected.emit(fast)
	var paused_days := clock.elapsed_days
	await process_frame
	check(clock.elapsed_days == paused_days and clock.time_multiplier == 60.0, "Clock stays paused while setting its speed")
	panel.get_node("%Protection").button_pressed = true
	panel.get_node("%Ammo").button_pressed = true
	key(KEY_ESCAPE)
	check(not panel.visible and not paused, "Escape resumes gameplay")
	clock._process(0.1)
	var start_days := clock.elapsed_days
	clock.apply_hour(23.9)
	clock._process(1.0)
	var fast_days := 60.0 / clock.day_seconds
	check(is_equal_approx(clock.elapsed_days - start_days, fast_days), "Elapsed days advance at 60x")
	check(is_equal_approx(clock.hour, fposmod(23.9 + 24.0 * fast_days, 24.0)), "Accelerated clock crosses midnight")
	check(Engine.time_scale == 1.0 and game.walk_speed == 4 * panel.base_speed, "Clock speed is independent of simulation and walking speed")
	game._board_vehicle(car)
	var health := car.condition.health
	car.condition.take_damage(10000)
	check(car.condition.health == health, "Driven vehicle survives damage")
	game._leave_vehicle(game.player.global_position)
	car.condition.take_damage(1)
	check(car.condition.health == health - 1, "Dismounted vehicle takes damage")
	game._equip(game.PISTOL)
	game.arsenal.loaded[game.PISTOL] = 0
	game.arsenal.reserve[Game.Arsenal.Ammo.PISTOL] = 0
	game._try_fire(game.player.global_position + Vector2.RIGHT * 300)
	check(game._shot_cooldown[game.PISTOL] > 0 and game.ammo_label.text == "∞", "Fire from an empty pistol")
	key(KEY_F2)
	check(time_speed.get_selected_id() == 60, "Reopening the panel keeps the selected clock speed")
	clock._process(0.05)
	time_speed.select(0)
	time_speed.item_selected.emit(0)
	var previous_hour := clock.hour
	var previous_days := clock.elapsed_days
	clock._process(0.06)
	check(is_equal_approx(clock.elapsed_days - previous_days, 0.06 / clock.day_seconds), "Restore normal clock speed")
	check(is_equal_approx(clock.hour, previous_hour + (0.05 * 60 + 0.06) * 24 / clock.day_seconds), "Each portion of a clock update uses its selected speed")
	panel.get_node("%Ammo").button_pressed = false
	panel.get_node("%Protection").button_pressed = false
	panel.get_node("%Speed").item_selected.emit(0)
	check(game.walk_speed == panel.base_speed, "Restore normal speed")
	key(KEY_F2)
	game._shot_cooldown[game.PISTOL] = 0
	game._try_fire(game.player.global_position + Vector2.RIGHT * 300)
	check(game._shot_cooldown[game.PISTOL] == 0 and game.ammo_label.text == "0 / 0", "Original ammunition restored")
	paused = true
	key(KEY_F2)
	check(paused and not panel.visible, "Other modal retains pause")
	paused = false
	game.player.global_position = Vector2(-1836, 4716)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	for tick in 400:
		await physics_frame
		if game._store_door():
			break
	var door := game._store_door()
	check(door != null, "Bank entrance loaded")
	if door:
		game._show_shop(door)
		key(KEY_F2)
		check(panel.visible and panel.get_node("%Spawn").disabled, "Indoor tools leave cars outdoors")
		panel.get_node("%Speed").item_selected.emit(1)
		check(game._shop.walk_speed == 2 * panel.base_speed, "Indoor movement multiplier")
		panel.get_node("%Ammo").button_pressed = true
		panel.get_node("%Stars").item_selected.emit(3)
		check(panel.wanted.level == 3 and panel.wanted.shop_report == door.global_position, "Interior police report")
		panel.get_node("%Stars").item_selected.emit(0)
		key(KEY_ESCAPE)
		game._shot_cooldown[game.PISTOL] = 0
		game._shop_weapons().fire(game._shop.visitor.global_position + Vector2.RIGHT * 300)
		check(game._shot_cooldown[game.PISTOL] > 0 and game.arsenal.loaded[game.PISTOL] == 0, "Indoor shot with empty magazine")
		game._show_street()
	if not failed:
		print("Desktop tools passed: %d models and all controls" % panel.model.item_count)
	await finish(game, path)


func finish(game: Game, path: String) -> void:
	game.queue_free()
	await process_frame
	var deadline := Time.get_ticks_msec() + 350
	while Time.get_ticks_msec() < deadline:
		OS.delay_msec(10)
		await process_frame
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(path)
	quit(int(failed))
