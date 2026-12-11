extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const ART := "res://characters/items/art/"
var game: Game
var failed := false
var shots := 0


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, detail: String) -> void:
	if not ok:
		failed = true
		push_error(detail)


func press(action: StringName) -> void:
	var event := InputMap.action_get_events(action)[0].duplicate() as InputEventKey
	for down in [true, false]:
		event.pressed = down
		root.push_input(event, true)


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	var save_path := "user://gatling_test_%d.cfg" % OS.get_process_id()
	game.vehicle_registry.save_path = save_path
	root.add_child(game)
	current_scene = game
	for i in 240:
		if not game._leaving_hospital:
			break
		await physics_frame
	var inv := game.arsenal
	var gun := game.GATLING
	check(not inv.owned.has(gun) and inv.loaded[gun] == 0, "Gatling starts locked")
	game.vehicle_registry.claim_reward_gatling()
	check(inv.owned.has(gun) and inv.loaded[gun] == inv.GATLING_CAPACITY, "Claim a fully loaded Gatling")
	check(not inv.buy_weapon(gun) and gun not in inv.WEAPONS, "Special weapon stays outside the shop")
	check(not game.has_node("Objects/GatlingPickup"), "No Gatling pickup at player spawn")
	game.get_node("Pedestrians").set_physics_process(false)
	game.traffic.set_physics_process(false)
	if failed:
		quit(1)
		return
	press(&"equip_long_gun")
	check(game._equipped == gun and gun in game.touch._weapons, "Keyboard and touch selection")
	if "--capture" in OS.get_cmdline_user_args():
		await capture()
	game.set_process(false)
	game.touch.aim_direction = Vector2.RIGHT
	game.touch.firing = true
	game.gunshot_fired.connect(func(_at): shots += 1)
	game._touch_fire()
	game._process(0.4)
	check(shots == 0 and inv.loaded[gun] == inv.GATLING_CAPACITY and game.gatling_motor.playing and game._gatling_phase > 0, "Spin before firing consumes no rounds")
	game.touch.firing = false
	game._process(0.01)
	game.touch.firing = true
	game._process(0.6)
	check(shots == 0, "An interrupted warm-up starts over")
	game._process(0.21)
	game._process(0.1)
	check(shots == 2 and inv.loaded[gun] == inv.GATLING_CAPACITY - 2, "Holding fire continues the burst")
	inv.reserve[inv.Ammo.RIFLE] = 17
	press(&"reload_revolver")
	inv.transfer_rounds(gun, 5)
	check(not game._reload and inv.loaded[gun] == inv.GATLING_CAPACITY - 2 and inv.reserve[inv.Ammo.RIFLE] == 17, "Reload and reserve transfer are disabled")
	press(&"equip_short_gun")
	press(&"equip_long_gun")
	game._process(0.4)
	check(shots == 2, "Switching weapons discards spin")
	inv.loaded[gun] = 1
	game._process(0.42)
	game._process(1.0)
	check(shots == 3 and inv.loaded[gun] == 0 and game.ammo_label.text == "0" and not game._reload and not inv.collect_gatling(), "Empty stays empty")
	await check_indoor()
	game.queue_free()
	await process_frame
	var deadline := Time.get_ticks_msec() + 600
	while Time.get_ticks_msec() < deadline:
		OS.delay_msec(10)
		await process_frame
	DirAccess.remove_absolute(save_path)
	print("Gatling checks ", "failed" if failed else "passed")
	quit(1 if failed else 0)


func check_indoor() -> void:
	game.touch.firing = false
	game.touch.aim_direction = Vector2.ZERO
	game.player.position = Vector2(-244, 4753)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	var door: StorefrontDoor
	for i in 400:
		await physics_frame
		door = game._store_door()
		if door:
			break
	check(door != null, "Find the shop entrance")
	if not door:
		return
	game._show_shop(door)
	var shop := game._shop as Game.FoodCounter
	var combat := shop.robbery
	press(&"equip_short_gun")
	check(game._equipped == game.PISTOL, "Indoor short slot selects the pistol")
	press(&"equip_long_gun")
	check(game._equipped == game.GATLING, "Indoor hotkey selects Gatling")
	game._rounds[game.GATLING] = 2
	game.touch.aim_direction = Vector2.RIGHT
	game.touch.firing = true
	combat.advance_weapons(0.4)
	combat.fire(combat.aim_point())
	check(game._rounds[game.GATLING] == 2, "Indoor press cannot skip warm-up")
	combat.advance_weapons(0.41)
	check(game._rounds[game.GATLING] == 1, "Indoor hold fires after warm-up")
	combat.action(&"reload_revolver")
	combat.advance_weapons(0.1)
	combat.advance_weapons(2.0)
	check(combat._reload_time == 0 and game._rounds[game.GATLING] == 0, "Indoor manual and empty reload are disabled")
	game.touch.firing = false
	game._show_street()


func capture() -> void:
	game.player.position = game.get_node("City/PlayerStart").global_position + Vector2(210, 41)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	var crop := Vector2i(340, 330)
	var strip := Image.create_empty(crop.x * 4, crop.y, false, Image.FORMAT_RGB8)
	for i in 4:
		var direction: Vector2 = [Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT, Vector2.UP][i]
		for tick in 30:
			game.touch.aim_direction = direction
			await physics_frame
		await RenderingServer.frame_post_draw
		check(game.sidearm.is_visible_in_tree() and game.muzzle.global_transform.x.normalized().dot(direction) > 0.98, "Capture the equipped weapon in each direction")
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Native game frame")
		if failed:
			return
		if i == 0:
			check(frame.save_png(ART + "gatling_in_game.png") == OK, "Save street frame")
		frame.convert(Image.FORMAT_RGB8)
		var feet := Vector2i(root.get_final_transform() * game.player.get_global_transform_with_canvas().origin)
		strip.blit_rect(frame, Rect2i(feet - crop / 2 - Vector2i(0, 52), crop), Vector2i(i * crop.x, 0))
	check(strip.save_png(ART + "gatling_facings_in_game.png") == OK, "Save native facings")
