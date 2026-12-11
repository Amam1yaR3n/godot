extends "res://world/main_island/test_city_bank.gd"

const Branch := preload("res://buildings/city_bank/interior/branch_interior.gd")
const ART := "res://buildings/cove_savings/interior/art/"
# Walk the real collision geometry between the entrance, counter, ATM, safe and vault.
const ROUTES := {
	"bluff": [
		Vector2(439,-1067),
		[Vector2(286,215), Vector2(286,134)],
		[Vector2(286,215), Vector2(349,214)],
		[Vector2(208,210), Vector2(208,72), Vector2(166,60)],
		[Vector2(180,76), Vector2(180,122), Vector2(64,122)],
		[Vector2(64,47)], [Vector2(180,122), Vector2(208,170), Vector2(208,248)]
	],
	"meadow": [
		Vector2(-10010,11312),
		[Vector2(244,150), Vector2(210,138)],
		[Vector2(295,157), Vector2(295,239), Vector2(451,239)],
		[Vector2(295,239), Vector2(311,156), Vector2(305,61)],
		[Vector2(321,71), Vector2(327,154), Vector2(416,154)],
		[Vector2(416,54)], [Vector2(300,154), Vector2(245,182), Vector2(240,248)]
	],
	"highway": [
		Vector2(8871,-6910),
		[Vector2(421,174), Vector2(426,132)],
		[Vector2(461,146), Vector2(461,204), Vector2(500,204)],
		[Vector2(345,206), Vector2(346,144), Vector2(350,99), Vector2(278,81), Vector2(195,62)],
		[Vector2(187,120), Vector2(96,120)],
		[Vector2(96,55), Vector2(114,48)], [Vector2(186,120), Vector2(222,143), Vector2(235,178), Vector2(272,216)]
	],
}


func route(bank: Branch, stops: Array) -> void:
	for destination: Vector2 in stops:
		segment(bank.visitor, destination)


func check_service(bank: Branch, teller: bool) -> void:
	check(bank._context_label() == ("与柜员交谈" if teller else "使用 ATM"), "Branch service prompt")
	if check(bank._interact(), "Use branch service"):
		for child in bank.get_children():
			if child is BANK.Banking:
				check(child.teller == teller and child.wallet == game.arsenal.wallet, "Shared account at correct service")
				child._back()
				await frames(2)
				return
		check(false, "Banking interface opened")


func check_branch(key: String) -> void:
	var plan: Array = ROUTES[key]
	var bank := await enter_bank(plan[0], &"CoveEntrance") as Branch
	if not bank:
		return
	var actor := bank.visitor
	check(bank.scene_file_path.contains("/"+key+"/"), "Correct branch interior")
	segment(actor, bank.exit_point - Vector2(0,78))
	if "--capture" in OS.get_cmdline_user_args():
		game.touch.hide()
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		check(image.get_size() == Vector2i(2304,1280), "Target window resolution")
		check(image.save_png(ART+key+"_in_game.png") == OK, "Save branch view")
		game.touch.show()
	route(bank,plan[1])
	await check_service(bank,true)
	route(bank,plan[2])
	await check_service(bank,false)
	route(bank,plan[3])
	var safe: Sprite2D = bank.get_node("Room/Safe1")
	check(bank.safes.footprints.has(safe) and safe.position.distance_to(actor.position) < 25, "Reach separate safe")
	if key == "highway":
		segment(actor,Vector2(251,62))
		check(bank.safes.footprints.size() == 2, "Highway cash office has two safes")
		segment(actor,Vector2(195,62))
	route(bank,plan[4])
	var threshold := actor.position
	check(actor.test_move(actor.global_transform, Vector2(0,-54)), "Closed vault blocks passage")
	check(bank._context_label() == "开启金库" and bank._interact(), "Open vault from public side")
	await frames(42)
	route(bank,plan[5])
	check(bank._context_label() == "拿取钞捆", "Reach vault shelf")
	segment(actor,threshold)
	check(bank._interact(), "Close vault")
	route(bank,plan[6])
	await walk(Vector2.DOWN,50)
	await finish_crossing()
	check(not game._shop and game.player.global_position.distance_to(plan[0]) < 10, "Return to the same street")
	if key == "bluff":
		await check_street_guard()


func check_street_guard() -> void:
	var door := game._store_door()
	if not check(door != null, "Locate the branch guard at the street exit"):
		return
	var guard: BANK.Security.BankGuard = door.get_node("BranchGuard")
	var post := door.to_global(Vector2(22, 10))
	var moved := false
	var rested := 0
	for tick in 720:
		await physics_frame
		if guard.global_position.distance_to(post) > 16.0:
			moved = true
			if guard.weapon.visible:
				rested += 1
		if rested >= 30:
			break
	check(moved and rested >= 30, "The street guard walks the frontage and pauses away from the original post")

	var start := guard.global_position
	game.player.global_position = start + Vector2(0, 94)
	var barrier := StaticBody2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(34, 12)
	var collider := CollisionShape2D.new()
	collider.shape = shape
	barrier.add_child(collider)
	game.add_child(barrier)
	barrier.global_position = start + Vector2(0, 38)
	await physics_frame
	var wanted = game.get_node("Wanted")
	wanted.set_physics_process(false)
	var shots: Array[Vector2] = []
	var listen := func(origin: Vector2):
		if origin.is_equal_approx(guard.global_position):
			shots.append(origin)
	game.gunshot_fired.connect(listen)
	wanted.level = 1
	var lateral := 0.0
	for tick in 300:
		await physics_frame
		lateral = maxf(lateral, absf(guard.global_position.x - start.x))
		if not shots.is_empty():
			break
	check(lateral > shape.size.x * 0.5 and not shots.is_empty(), "The guard rounds cover before firing")
	game.gunshot_fired.disconnect(listen)
	wanted._clear()
	wanted.set_physics_process(true)
	for tick in 480:
		await physics_frame
		if guard.global_position.distance_to(post) < 1.1 and guard.weapon.visible:
			break
	check(guard.global_position.distance_to(post) < 1.1 and guard.weapon.visible, "The guard walks back to the door and resumes watch")
	barrier.free()


func _run() -> void:
	var wallet_path := "user://test_cove_banks_%d.cfg" % OS.get_process_id()
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = wallet_path
	game.arsenal.ammo_upgrade_path = ""
	game.get_node("Pedestrians").population_seed = 130
	root.add_child(game)
	current_scene = game
	await frames(3)
	tap(game.touch._move_center())
	var branches := ROUTES.keys().filter(func(id): return id in OS.get_cmdline_user_args())
	if branches.is_empty():
		branches = ROUTES.keys()
	for key: String in branches:
		await check_branch(key)
	game.queue_free()
	await process_frame
	# Allow the audio mixer to release the last gunshot during fixed-FPS runs.
	var mixer_deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < mixer_deadline:
		OS.delay_msec(10)
		await process_frame
	if FileAccess.file_exists(wallet_path):
		DirAccess.remove_absolute(wallet_path)
	if not failed:
		print("Cove Savings street thresholds, banking, safe and vault routes passed")
	quit(int(failed))
