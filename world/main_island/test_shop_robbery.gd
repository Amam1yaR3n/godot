extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Wanted := preload("res://world/main_island/wanted.gd")
const Combat := preload("res://characters/npc_combat.gd")
const Till := preload("res://buildings/food_counter/till_state.gd")
var game: Game
var wanted: Wanted
var door: StorefrontDoor
var failed := false


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func frames(count: int) -> void:
	for i in count:
		await physics_frame


func capture(label: String) -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--capture-dir="):
			await RenderingServer.frame_post_draw
			var frame := root.get_texture().get_image()
			check(frame.get_size() == Vector2i(2304, 1280), "Native game window size")
			check(frame.save_png(arg.trim_prefix("--capture-dir=").path_join(label + ".png")) == OK, "Save render")


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	wanted = game.get_node("Wanted")
	var at := Vector2(-244, 4708)
	game.player.position = at + Vector2(0, 45)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	for i in 400:
		await physics_frame
		door = game._store_door()
		if door:
			break
	if not door:
		push_error("Expected Sunmart entrance")
		quit(1)
		return
	for intact in [true, false]:
		for route in ["threat", "knockout", "kill"]:
			await visit(intact, route)
	await verify_late_murder()
	await verify_police()
	await verify_dispatched_cruiser()
	await verify_early_escape()
	game.queue_free()
	await process_frame
	# Headless fixed-rate runs finish before the audio mixer releases its voices.
	var deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < deadline:
		OS.delay_msec(10)
		await process_frame
	if not failed:
		print("Shop robbery: six alarm combinations, both drawers, cash, recovery and police doorway passed")
	quit(1 if failed else 0)


func visit(intact: bool, route: String) -> void:
	# Independent trials begin outside the multi-incident escalation window.
	wanted._elapsed += Wanted.INCIDENT_WINDOW + 1
	game._show_shop(door)
	var shop := game._shop as Game.FoodCounter
	var robbery := shop.robbery
	await frames(1)
	shop.visitor.position = shop.register_area.get_center()
	shop.bubbles._physics_process(0.3)
	check(shop.bubbles.visible and shop.bubbles._speaker == robbery.clerk, "Trading clerk greets the visitor")
	if not intact:
		var target := robbery.camera.global_transform * robbery.camera.get_rect().get_center()
		game._rounds[game._equipped] = 10
		game._shot_cooldown[game._equipped] = 0
		robbery.fire(target)
		check(shop.till.camera_broken and not shop.till.robbed, "A shot at the camera alone breaks it without reporting a robbery")
	if route == "threat":
		var chest := shop.visitor.to_global(shop.visitor.aim_center)
		var clerk_center := robbery.clerk.to_global(robbery.clerk.aim_center)
		game.touch.aim_direction = chest.direction_to(clerk_center)
		robbery.advance(0.0)
		check(shop.till.robbed and game.sidearm.visible, "Aiming at clerk starts robbery")
		check(shop.bubbles.visible and shop.bubbles._urgent, "Alarm replaces the greeting immediately")
	else:
		if route == "knockout" and not intact:
			for point: Vector2 in [Vector2(146, 135), Vector2(146, 94), Vector2(105, 94)]:
				check(shop.visitor.move_and_collide(point - shop.visitor.position) == null, "Walk around the Sunmart counter")
			check(not shop._at_register() and not shop._interact() and not shop.menu.visible, "No purchase from behind the till")
		robbery._hit(robbery.combat, 1000, game.PISTOL if route == "kill" else null)
		check(robbery.combat.behavior == (Combat.Behavior.DEAD if route == "kill" else Combat.Behavior.DOWN), route)
	check(wanted.pending_crimes.size() == 1, "One shop report")
	var delay := 3.0 if intact else 8.0
	check(is_equal_approx(wanted.pending_crimes[0].delay, delay), "Initial delay")
	if intact and route != "threat":
		robbery.break_camera()
	check(is_equal_approx(wanted.pending_crimes[0].delay, delay), "Later destruction preserves deadline")
	if route == "threat":
		await frames(46)
		check(robbery._raised and not shop.till.drawer_open, "Raised hands precede drawer opening")
		if intact:
			await capture("surrender")
		game.touch.aim_direction = Vector2.ZERO
		await frames(50)
		check(shop.till.drawer_open, "Clerk opened till")
	else:
		check(not shop.till.drawer_open, "Fallen clerk leaves drawer closed")
		check(shop._context_label() == "打开收银机", "Show manual opening prompt at either side")
		shop._interact()
		check(shop.till.drawer_open, "Player opens till")
	check(shop._context_label() == "搜刮", "Show cash interaction at either side")
	shop.bubbles.thank_customer()
	check(not shop.bubbles.visible and not shop.bubbles.is_physics_processing(), "Robbed clerk stops shop chatter")
	var balance := shop.wallet.balance
	for tap in 3:
		if tap == 0:
			shop._touch_action(&"interact_vehicle")
		else:
			var event := InputEventAction.new()
			event.action = &"interact_vehicle"
			event.pressed = true
			root.push_input(event, true)
	check(shop.wallet.balance == balance + 3 * Till.CASH_PER_TAP, "Three taps pay three times")
	var remaining := shop.till.cash
	if intact and route == "threat":
		var palm := shop.visitor.hands[CharacterRig.Hand.LEFT]
		var start := palm.position
		await frames(9)
		check(palm.position.distance_to(start) > 8 and robbery._notes.visible, "Hand reaches out and takes the cash")
		check(robbery._notes.position.distance_to(Vector2.ZERO) < 10, "Banknote reaches the fingers")
		await capture("pickup")
		var grabs := 1
		var carrying := true
		for i in 70:
			await physics_frame
			if not robbery._pickup:
				break
			if robbery._notes.visible and not carrying:
				grabs += 1
			carrying = robbery._notes.visible
		check(grabs == 3 and not robbery._pickup and not robbery._notes.visible and palm.position == start, "Three rapid taps complete three reach-and-return motions")
	var remaining_delay := wanted.pending_crimes[0].delay
	wanted._advance_crimes(remaining_delay - 0.01)
	check(wanted.level == 0, "No early report")
	wanted._advance_crimes(0.02)
	check(wanted.level == (3 if route == "kill" else 2) and wanted.center == door.global_position, "Correct level and branch")
	check(wanted.shop_offense == ("杀人抢劫" if route == "kill" else "抢劫"), "Correct offense")
	if intact and route == "kill":
		await frames(30)
		await capture("murder_robbery")
	if route == "knockout":
		robbery._hit(robbery.combat, 1000, game.PISTOL)
		check(wanted.level == 3 and wanted.shop_offense == "杀人抢劫" and wanted.pending_crimes.is_empty(), "An announced robbery upgrades without a second alarm")
	game._show_street()
	game.advance_shop_recovery(240)
	game._show_shop(door)
	shop = game._shop
	shop.visitor.position = shop.register_area.get_center()
	check(not shop.robbery.clerk.visible and not shop.customer and not shop._open_menu(), "Closed shop has no staff, customer or purchase menu")
	check(not shop.bubbles.visible and not shop.bubbles.is_physics_processing(), "Returning during cooldown stays quiet")
	game.advance_shop_recovery(100)
	check(shop.till.cash == remaining and is_equal_approx(shop.till.away_seconds, 240), "Return retains balance and pauses clock")
	check(not game.minimap.markers.closed_shops.is_empty(), "Closed location dims")
	var payout := mini(remaining, Till.CASH_PER_TAP)
	var balance_before_tap := shop.wallet.balance
	shop._interact()
	check(shop.till.cash == remaining - payout and shop.wallet.balance == balance_before_tap + payout, "Return collects only remaining money")
	game._show_street()
	game.advance_shop_recovery(60)
	check(game._shop_tills.is_empty() and game.minimap.markers.closed_shops.is_empty(), "Restore branch and badge after five minutes away")
	wanted._clear()
	await frames(2)


func verify_late_murder() -> void:
	for broken in [false, true]:
		wanted._elapsed += Wanted.INCIDENT_WINDOW + 1
		game._show_shop(door)
		var shop := game._shop as Game.FoodCounter
		var robbery := shop.robbery
		shop.visitor.position = shop.register_area.get_center()
		if broken:
			robbery.break_camera()
		robbery.start()
		var crime := wanted.pending_crimes[0]
		wanted._advance_crimes(crime.delay - 0.4)
		robbery.combat.health = 1
		game._rounds[game.PISTOL] = 1
		game._shot_cooldown[game.PISTOL] = 0
		var target := robbery.clerk.body.global_transform * robbery.clerk.body.get_rect().get_center()
		robbery.fire(target)
		check(robbery.combat.behavior == Combat.Behavior.DEAD, "Actual bullet hits the clerk")
		check(wanted.level == 0 and wanted.pending_crimes.size() == 1, "Killing does not report early")
		check(is_equal_approx(crime.delay, 0.4) and crime.severity == 3, "Original deadline survives lethal escalation")
		game._show_street()
		wanted._advance_crimes(0.41)
		check(wanted.level == 3 and wanted.shop_offense == "杀人抢劫", "Delayed three-star report follows the player outside")
		game.advance_shop_recovery(Till.REFILL_SECONDS)
		wanted._clear()
		await frames(2)


func verify_police() -> void:
	var officer: CharacterRig = game.get_node("Objects/LeanOfficer")
	var crime_at := door.threshold_position()
	officer.global_position = crime_at + Vector2(32, 12)
	game._show_shop(door)
	var shop := game._shop as Game.FoodCounter
	shop.robbery.start()
	for i in 600:
		await physics_frame
		if shop.robbery.officer:
			break
	check(shop.robbery.officer != null, "Actual nearby officer reached the door")
	if shop.robbery.officer:
		var responding := shop.robbery.officer.rig
		check(responding == officer, "Same street officer entered the room")
		shop.visitor.position = responding.position + Vector2(0,-23)
		await frames(15)
		check(wanted.phase == Wanted.Phase.PURSUIT, "Indoor sight changes search to pursuit")
		await capture("police")
		game._show_street()
		check(responding.get_parent() == game.get_node("Objects"), "Officer returns to same street roster")
	else:
		game._show_street()


func verify_dispatched_cruiser() -> void:
	wanted._clear()
	game.advance_shop_recovery(Till.REFILL_SECONDS)
	# A shop in another district must receive an actual dispatch without a
	# nearby planted officer. Its ETA depends on the road and foot journey.
	game.player.position = Vector2(-2209, 3788) + Vector2(0,45)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	var remote: StorefrontDoor
	for i in 400:
		await physics_frame
		remote = game._store_door()
		if remote:
			break
	check(remote != null and remote != door, "Independent second branch")
	if not remote:
		return
	game._show_shop(remote)
	var shop := game._shop as Game.FoodCounter
	var bounds: Vector2i = Till.CASH_RANGES[Till.Tier.BUSY]
	check(shop and shop.cash_tier == Till.Tier.BUSY and not shop.till.robbed and shop.till.cash >= bounds.x and shop.till.cash <= bounds.y, "Exchange Street has a full busy register")
	shop.robbery.start()
	for i in 5400:
		await physics_frame
		if shop.robbery.officer:
			break
	check(shop.robbery.officer != null, "Distant responders arrive, dismount and enter")
	game._show_street()

func verify_early_escape() -> void:
	wanted._clear()
	game.advance_shop_recovery(Till.REFILL_SECONDS)
	var remote := game._store_door()
	if not remote:
		check(false, "Store door at the walk-out position")
		return
	var place := remote.global_position
	game._show_shop(remote)
	var shop := game._shop as Game.FoodCounter
	shop.robbery.break_camera()
	shop.robbery.start()
	game._show_street()
	game.player.global_position = place + Vector2.RIGHT * (Wanted.SEARCH_RADIUS + 200)
	await frames(8 * 60 + 2)
	check(wanted.level == 2 and wanted.phase == Wanted.Phase.SEARCH and wanted.center == place,
			"Leaving before the alarm preserves both the report and its storefront origin")
	await frames(ceili(Wanted.ESCAPE_SECONDS * 60) + 2)
	check(wanted.level == 0, "A player already outside the search area evades the search")
