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


func verify_interrupted_drawer() -> void:
	var till := Till.new()
	till.cash = 135
	till.place_bundle()
	check(till.take_cash() == 35 and till.take_cash() == 0, "Manual looting stops at the cash still inside")
	check(till.collect_bundle() == 100 and till.cash == 0, "Money set on the counter is paid once")


func run() -> void:
	verify_interrupted_drawer()
	game = load("res://world/IslandGame.tscn").instantiate()
	var save_path := OS.get_temp_dir().path_join("shop_robbery_%d.cfg" % OS.get_process_id())
	game.vehicle_registry.save_path = save_path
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
	check(door.global_position == Game.Ines.SHOP_PIN, "Ines marker points to the actual branch entrance")
	for intact in [true, false]:
		for route in ["threat", "knockout", "kill"]:
			if not intact:
				# Each route starts from its own accepted assignment.
				game.vehicle_registry.ines_stage = Game.Ines.Stage.JOB
			await visit(intact, route)
	verify_wanted_robbery()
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
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(save_path)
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
		shop.till.cash = 4 * Till.CASH_PER_TAP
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
			check(shop._context_label() == shop.browse_label and shop._interact() and shop.menu.visible, "Trade from behind the till")
			shop._close_menu()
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
		var before := shop.wallet.balance
		shop._interact()
		check(shop.wallet.balance == before and shop._context_label().is_empty(), "The first bundle stays in the clerk's hand until release")
		# Keep the independent report deadline test at the same point on its clock.
		wanted.set_physics_process(false)
		for count in range(1, 5):
			for i in 65:
				await physics_frame
				if robbery.handover.piles.size() >= count:
					break
			check(robbery.handover.piles.size() == count, "One more bundle rests on the counter")
		check(shop.till.reserve == 0 and shop.till.table_cash == 4 * Till.CASH_PER_TAP,
				"All four bundles have left the drawer before the first pickup")
		check(shop.till.take_cash() == 0 and robbery.register.texture == robbery.EmptyTill,
				"The open drawer is visibly empty and cannot pay out the counter cash")
		wanted.set_physics_process(true)
	else:
		check(not shop.till.drawer_open, "Fallen clerk leaves drawer closed")
		check(shop._context_label() == "打开收银机", "Show manual opening prompt at either side")
		shop._interact()
		check(shop.till.drawer_open, "Player opens till")
	check(shop._context_label() == ("拿取钞捆" if route == "threat" else "搜刮"), "Identify counter bundles and drawer cash separately")
	shop.bubbles.thank_customer()
	check(not shop.bubbles.visible and not shop.bubbles.is_physics_processing(), "Robbed clerk stops shop chatter")
	if not intact:
		check(Game.Ines.active(game.vehicle_registry.ines_stage), "Alarm and handover alone leave the job active")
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
	if intact:
		check(game.vehicle_registry.ines_stage < Game.Ines.Stage.JOB_UNREAD, "Cash collected before accepting does not complete a job")
	else:
		check(game.vehicle_registry.ines_stage == Game.Ines.Stage.DONE_UNREAD, "Actual counter cash completes the active job once")
		var saved := ConfigFile.new()
		check(saved.load(game.vehicle_registry.save_path) == OK and saved.get_value("contact", "ines_job") == Game.Ines.Stage.DONE_UNREAD, "Completion survives restart")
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
	var clock := game._clock
	var reopening := game.shop_reopening_days[door.global_position]
	clock._process(clock.day_seconds - 1.0)
	game._show_shop(door)
	shop = game._shop
	shop.visitor.position = shop.register_area.get_center()
	check(not shop.robbery.clerk.visible and not shop.customer and not shop._open_menu(), "Closed shop has no staff, customer or purchase menu")
	check(not shop.bubbles.visible and not shop.bubbles.is_physics_processing(), "Returning during cooldown stays quiet")
	game.advance_shop_recovery(100)
	check(shop.till.cash == remaining and game.shop_reopening_days[door.global_position] == reopening, "Return retains balance and pauses clock")
	check(not game.minimap.markers.closed_shops.is_empty(), "Closed location dims")
	var payout := mini(remaining, Till.CASH_PER_TAP)
	var balance_before_tap := shop.wallet.balance
	shop._interact()
	check(shop.till.cash == remaining - payout and shop.wallet.balance == balance_before_tap + payout, "Return collects only remaining money")
	if route == "threat":
		check(shop.till.reserve == 0 and shop.till.bundles.is_empty() and shop.robbery.register.texture == robbery.EmptyTill,
				"Re-entering preserves the empty drawer and the last table pickup")
		shop._interact()
		check(shop.wallet.balance == balance_before_tap + payout and shop._context_label().is_empty(),
				"An empty register cannot pay again")
	game._show_street()
	clock._process(1.01)
	check(game._shop_tills.is_empty() and game.minimap.markers.closed_shops.is_empty(), "Restore branch and badge after one game day")
	wanted._clear()
	await frames(2)


func verify_wanted_robbery() -> void:
	var place := door.global_position
	wanted._accept_report(1, place)
	var robbery := wanted.report_shop_robbery(place, true)
	check(wanted.level == 2 and wanted.pending_shop_report(robbery) == null and wanted.shop_report == place,
			"A robbery raises one star to two immediately even with a broken camera")
	var major := wanted.report_major_robbery(place, true)
	check(wanted.level == 3 and wanted.pending_shop_report(major) == null and wanted.shop_offense == Wanted.MAJOR_ROBBERY,
			"A major robbery immediately raises two stars to three")
	wanted._clear()
	wanted._accept_report(2, place)
	robbery = wanted.report_shop_robbery(place, true)
	check(wanted.pending_shop_report(robbery) != null, "A same-rank robbery keeps its alert delay")
	game._show_shop(door)
	wanted.upgrade_shop_murder(robbery, place, game._shop.robbery.combat)
	check(wanted.level == 3 and wanted.pending_crimes.is_empty() and wanted.shop_offense == "杀人抢劫",
			"A murder during a pending robbery upgrades the active stars exactly once")
	game._show_street()
	wanted._clear()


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
		game._clock._process(game._clock.day_seconds + 0.1)
		wanted._clear()
		await frames(2)


func verify_police() -> void:
	var officer: CharacterRig = game.get_node("Objects/LeanOfficer")
	var crime_at := door.threshold_position()
	officer.global_position = crime_at + Vector2(32, 12)
	game._show_shop(door)
	var shop := game._shop as Game.FoodCounter
	shop.robbery.start()
	for i in 720:
		await physics_frame
		if not shop.robbery.officers.is_empty():
			break
	check(not shop.robbery.officers.is_empty(), "Actual nearby officer reached the door")
	if not shop.robbery.officers.is_empty():
		var responding := shop.robbery.officers[0].rig
		check(responding == officer, "Same street officer entered the room")
		shop.visitor.position = responding.position + Vector2(0,-23)
		await frames(15)
		check(wanted.phase == Wanted.Phase.PURSUIT, "Indoor sight changes search to pursuit")
		var firearm := wanted._inside_units[0]
		var initial_rounds := firearm.loadout.rounds
		for tick in 120:
			await physics_frame
			if firearm.loadout.rounds < initial_rounds:
				break
		check(firearm.issued_rank == 2 and firearm.loadout.rounds < initial_rounds, "Two-star patrol officer fires indoors")
		await capture("police")
		game._show_street()
		check(responding.get_parent() == game.get_node("Objects") and not responding.visible and responding.collision_layer == 0,
				"The same officer still has to reach the exit")
		var emergence := firearm.exit_at
		var previous_rounds := firearm.loadout.rounds
		await frames(ceili((emergence - wanted._elapsed) * 60) + 2)
		check(responding.visible and responding.collision_layer != 0 and wanted.units.has(firearm)
				and firearm.loadout.rounds == previous_rounds and wanted.phase == Wanted.Phase.PURSUIT,
				"The pursuing officer emerges with the same ammunition and resumes street pursuit")
	else:
		game._show_street()


func verify_dispatched_cruiser() -> void:
	wanted._clear()
	game._clock._process(game._clock.day_seconds + 0.1)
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
	game.vehicle_registry.ines_stage = Game.Ines.Stage.JOB
	game._show_shop(remote)
	var shop := game._shop as Game.FoodCounter
	var bounds: Vector2i = Till.CASH_RANGES[Till.Tier.BUSY]
	check(shop and shop.cash_tier == Till.Tier.BUSY and not shop.till.robbed and shop.till.cash >= bounds.x and shop.till.cash <= bounds.y, "Exchange Street has a full busy register")
	shop.robbery.start()
	shop.visitor.position = shop.register_area.get_center()
	for tick in 300:
		await physics_frame
		if shop._at_counter_cash():
			break
	var before := shop.wallet.balance
	shop._interact()
	check(shop.wallet.balance > before and Game.Ines.active(game.vehicle_registry.ines_stage), "Cash from another branch leaves the job open")
	for i in 5400:
		await physics_frame
		if not shop.robbery.officers.is_empty():
			break
	check(not shop.robbery.officers.is_empty(), "Distant responders arrive, dismount and enter")
	if not shop.robbery.officers.is_empty():
		await verify_indoor_relief(shop, remote)
	game._show_street()
	wanted.set_test_level(0)

func verify_indoor_relief(shop: Game.FoodCounter, remote: StorefrontDoor) -> void:
	var health := game.vitals.health
	game.vitals.health = 10000
	wanted._accept_report(4, remote.global_position)
	var reserve: Array[Wanted.Unit] = []
	for tick in 2400:
		await physics_frame
		if wanted._inside_units.size() != 2:
			continue
		for unit in wanted.units:
			if unit.officer and not wanted._inside_units.has(unit) and unit.body().global_position.distance_to(remote.threshold_position()) < 90:
				reserve.append(unit)
		if not reserve.is_empty():
			break
	check(not reserve.is_empty(), "Two officers enter and another reaches the street entrance")
	if not reserve.is_empty():
		var initial := wanted._inside_units.duplicate()
		await frames(90)
		check(wanted._inside_units == initial and reserve[0].officer.rig.get_parent() == game.get_node("Objects"),
				"Further responders wait outside a fully staffed room")
		var casualty: Combat = initial[1].officer
		check(shop.robbery.shot_opponents().has(casualty), "The second officer can be targeted")
		var outside := wanted.units.filter(func(unit: Wanted.Unit):
			return unit.officer != null and unit.body().get_parent() == game.get_node("Objects"))
		var cars_before := game.traffic.trips.keys()
		shop.robbery._hit(casualty, 10000)
		var due := wanted._backup_available_at
		check(casualty.behavior == Combat.Behavior.DOWN and wanted._replacements_due == 1
				and due > wanted._elapsed, "A nonlethal knockout requests a reinforcement")
		var reached_two := false
		for tick in 600:
			await physics_frame
			check(wanted._inside_units.size() <= 2, "Indoor strength never exceeds two")
			if wanted._inside_units.size() == 2 and not wanted._inside_units.has(initial[1]):
				reached_two = true
				break
		check(reached_two and wanted._inside_units.has(initial[0]) and casualty.behavior == Combat.Behavior.DOWN,
				"The surviving officer stays while one street responder fills the vacancy")
		if reached_two:
			var relief := wanted._inside_units[1]
			check(outside.has(relief) and shop.robbery.shot_opponents().has(relief.officer)
					and shop.robbery.shot_opponents().has(casualty), "The relief enters while the unconscious officer remains targetable")
			for tick in 1800:
				await physics_frame
				if wanted._replacements_due == 0 and casualty.rig.get_parent() == game.get_node("Objects"):
					break
			check(wanted._replacements_due == 0 and wanted.units.any(func(unit: Wanted.Unit):
				return unit.trip and not cars_before.has(unit.trip.car)), "Knocking out an officer dispatches an actual new police car")
			check(not casualty.fallen() and casualty.rig.get_parent() == game.get_node("Objects")
					and wanted._inside_units.size() == 2 and not shop.robbery.officers.has(casualty),
					"A recovered officer goes back outside while their replacement holds the room")
			for npc in shop.robbery.officers.duplicate():
				shop.robbery._hit(npc, 10000, game.PISTOL)
			for tick in 2400:
				await physics_frame
				check(wanted._inside_units.size() <= 2, "Two simultaneous casualties cannot overfill the room")
				if wanted._inside_units.size() == 2 and not wanted._inside_units.has(relief):
					break
			check(wanted._inside_units.size() == 2 and not wanted._inside_units.has(relief)
					and not wanted._inside_units.has(initial[0]), "Two losses are replaced by two arriving officers")

	game.vitals.health = health


func verify_early_escape() -> void:
	wanted._clear()
	game._clock._process(game._clock.day_seconds + 0.1)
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
