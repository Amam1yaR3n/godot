extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_sunmart_interior.gd.

const Game := preload("res://world/main_island/island_game.gd")
var game: Game
var failed := false


func _initialize() -> void:
	call_deferred("_run")


func check(ok: bool, message: String) -> bool:
	if not ok:
		push_error(message)
		failed = true
	return ok


func frames(count: int) -> void:
	for i in count:
		await physics_frame


func finish_crossing() -> void:
	for tick in 60:
		if not paused:
			return
		await physics_frame
	check(false, "Door transition must restore controls")


func finger(position: Vector2, pressed: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.position = position
	event.pressed = pressed
	root.push_input(event, true)


func tap(position: Vector2) -> void:
	finger(position, true)
	finger(position, false)


func walk(direction: Vector2, ticks: int) -> void:
	var origin := game.touch._move_center()
	finger(origin, true)
	var drag := InputEventScreenDrag.new()
	drag.position = origin + direction * (game.touch.SPRINT_RADIUS + 1)
	root.push_input(drag, true)
	await frames(ticks)
	finger(drag.position, false)
	await frames(2)


func visit(frontage: Vector2) -> void:
	# Each fixed-length route assumes a rested runner.
	var vitals := game.vitals
	var rate := vitals.EXHAUSTED_RECOVERY if vitals.exhausted else vitals.STAMINA_RECOVERY
	await frames(ceili((vitals.RECOVERY_DELAY + (vitals.stamina_cap - vitals.stamina) / rate) * 60) + 1)
	game.player.global_position = frontage + Vector2(0, 45)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	for i in 400:
		await physics_frame
		if game._store_door():
			break
	var door := game._store_door()
	if not check(door != null and not door.interior_scene.is_empty(), "Missing SUNMART street door"):
		return
	await frames(2)
	if not door.opened:
		tap(game.touch._context_center())
		await frames(25)
	if not check(door.progress == 1.0 and game._shop == null, "Door must open before crossing"):
		return
	await walk(Vector2.UP, 9)
	await finish_crossing()
	if not check(game._shop != null, "Walk through the open door"):
		return
	check(game._shop.vitals == game.vitals and game.get_node("HUD/Vitals").is_visible_in_tree(), "Street and shop share the player's vitals")
	var visitor := game._shop.visitor
	var return_point := game.player.global_position
	tap(game.minimap.get_rect().get_center())
	check(not paused and not game.minimap.expanded, "Hidden map must ignore touch during visit")
	if door.get_parent().name == &"CornerMart1":
		check(game._shop.scene_file_path.ends_with("/ExchangeMart.tscn"), "Exchange Street loads its commuter shop")
		await visit_exchange_aisles(visitor)
	else:
		check(game._shop.scene_file_path.ends_with("/SunmartInterior.tscn"), "The other SUNMART addresses load the standard shop")
		await visit_standard_aisles(visitor)
	await finish_crossing()
	check(game._shop == null and game.can_process() and game.minimap.visible, "Restore street and controls on exit")
	check(game.player.global_position.distance_to(return_point) < 36, "Return to the same storefront")


func visit_standard_aisles(visitor: CharacterRig) -> void:
	await walk_touch_to(visitor, Vector2(200, 188))
	await walk_touch_to(visitor, Vector2(94, 188))
	await walk_touch_to(visitor, Vector2(94, 132))
	await walk(Vector2.UP, 25)
	check(absf(visitor.position.y - 125.5) < 1, "Front of counter must stop the visitor")
	await walk_touch_to(visitor, Vector2(94, 188))
	await walk_touch_to(visitor, Vector2(202, 188))
	await walk_touch_to(visitor, Vector2(202, 112))
	await walk_touch_to(visitor, Vector2(274, 112))
	await walk(Vector2.UP, 20)
	check(absf(visitor.position.y - 92.5) < 1 and visitor.position.x > 250, "Reach the cooler around the gondola")
	await walk(Vector2.DOWN, 35)
	check(absf(visitor.position.y - 146.5) < 1, "Gondola back must block feet")
	await walk_touch_to(visitor, Vector2(274, 113))
	await walk_touch_to(visitor, Vector2(202, 113))
	await walk_touch_to(visitor, Vector2(202, 207))
	await walk(Vector2.DOWN, 45)


func walk_touch_to(visitor: CharacterRig, destination: Vector2) -> void:
	var origin := game.touch._move_center()
	finger(origin, true)
	for tick in 180:
		var offset := destination - visitor.position
		if offset.length() < 2:
			break
		var drag := InputEventScreenDrag.new()
		drag.position = origin + offset.normalized() * (game.touch.RADIUS * 0.8)
		root.push_input(drag, true)
		await physics_frame
	finger(origin, false)
	await frames(2)
	check(visitor.position.distance_to(destination) < 3, "Touch walk to %s ended at %s" % [destination, visitor.position])


func visit_exchange_aisles(visitor: CharacterRig) -> void:
	await walk_touch_to(visitor, Vector2(186, 188))
	await walk_touch_to(visitor, Vector2(138, 165))
	await walk_touch_to(visitor, Vector2(83, 157))
	await walk_touch_to(visitor, Vector2(74, 121))
	check(visitor.test_move(visitor.global_transform, Vector2(0,-28)), "Reach the cold case on the west wall")
	await walk_touch_to(visitor, Vector2(117, 112))
	await walk_touch_to(visitor, Vector2(163, 114))
	check(visitor.test_move(visitor.global_transform, Vector2(0,23)), "The central shelf blocks feet")
	await walk_touch_to(visitor, Vector2(220, 112))
	await walk_touch_to(visitor, Vector2(220, 160))
	await walk_touch_to(visitor, Vector2(290, 168))
	check(visitor.test_move(visitor.global_transform, Vector2(0,-25)), "Reach the east checkout counter")
	await walk_touch_to(visitor, Vector2(244, 180))
	await walk_touch_to(visitor, Vector2(205, 217))
	await walk(Vector2.DOWN, 42)


func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.get_node("Pedestrians").population_seed = 130
	root.add_child(game)
	current_scene = game
	await frames(3)
	tap(game.touch._move_center())
	var wallet := game.player.get_node("Wallet") as Game.Wallet
	var cash := wallet.balance
	for frontage in [Vector2(-2209, 3788), Vector2(-1125, 4506), Vector2(-244, 4708), Vector2(-244, 4708)]:
		await visit(frontage)
		if failed:
			break
	check(wallet.balance == cash, "Wallet persists through visits")
	game.queue_free()
	await process_frame
	# The mixer runs in wall time even when headless physics runs uncapped.
	var mixer_deadline := Time.get_ticks_msec() + 350
	while Time.get_ticks_msec() < mixer_deadline:
		OS.delay_msec(10)
		await process_frame
	if not failed:
		print("SUNMART touch entry, counter, cold case, shelf, exit and repeat visit passed")
	quit(1 if failed else 0)
