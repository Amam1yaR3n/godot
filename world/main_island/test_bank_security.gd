extends "res://world/main_island/test_city_bank.gd"

func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = "/tmp/bank_security_%d.cfg" % OS.get_process_id()
	game.arsenal.ammo_upgrade_path = ""
	root.add_child(game)
	current_scene = game
	await frames(3)
	var bank := await enter_bank(STREET_WEST, &"WestEntrance")
	if not bank:
		quit(1)
		return
	var wanted = game.get_node("Wanted")
	wanted.set_test_level(2)
	bank.visitor.position = bank.EAST - Vector2(0, 40)
	for tick in 2400:
		await physics_frame
		if not wanted._inside_units.is_empty():
			break
	if check(not wanted._inside_units.is_empty(), "A unit physically reaches City Bank"):
		var unit = wanted._inside_units[0]
		var east_exit: StorefrontDoor = game._shop_door.get_parent().get_node("EastEntrance")
		check(unit.officer.rig.position.distance_to(bank.WEST) < 20.0, "Police enter through the street door they approached")
		game._show_street()
		check(not unit.officer.rig.visible and unit.exit_at - wanted._elapsed > 1.0, "Crossing the lobby takes time")
		await frames(ceili((unit.exit_at - wanted._elapsed) * 60) + 2)
		check(unit.officer.rig.visible and unit.officer.rig.global_position.distance_to(east_exit.threshold_position()) < 32,
				"The same officer emerges from the east exit after the player")
	else:
		game._show_street()
	wanted._clear()
	bank = await enter_bank(STREET_WEST, &"WestEntrance")
	if not bank:
		quit(1)
		return
	var security := bank.robbery
	check(security.guards.size() == 3 and security.people.size() - security.guards.size() >= 4, "Three guards accompany bank staff and customers during business")
	for guard in security.guards:
		check(guard.firearm.loadout.gun in [game.CARBINE, game.SHOTGUN, game.UZI, game.AK47] and guard.combat.armor.MODELS[guard.combat.armor.equipped].id == "p30" and not guard.combat.busy(), "City guards start on duty with issued guns and armor")
	for person in security.people:
		if person.rig != bank.bubbles.clerk and not person.rig is BANK.Security.BankGuard:
			check(person.guaranteed_cash and person.carried_cash >= 500 and person.carried_cash <= 1500, "Every bank customer carries the larger cash roll")
	var customer: BANK.Security.Combat = bank.get_node("Room/WritingCustomer/Combat")
	var cash := customer.carried_cash
	bank.visitor.position = customer.rig.position + Vector2(0,18)
	bank.visitor.facing = CharacterRig.Facing.BACK
	bank.outfit.strike.emit(0)
	check(wanted.level == 4 and security.lamp.frame == 1, "First punch triggers four stars in the same frame")
	security._hit(customer, 1000)
	var wallet = game.player.get_node("Wallet")
	var before: int = wallet.balance
	bank.visitor.position = customer.rig.position + Vector2(0,10)
	await frames(4)
	for guard in security.guards:
		check(guard.combat.behavior == guard.Combat.Behavior.POLICE_DUTY, "The permanent guard responds to the bank incident")
	check(wallet.balance == before + cash and customer.carried_cash == 0, "The entire roll is collected exactly once")
	security.disable_lamp()
	check(wanted.level == 4, "Late damage cannot retract the report")
	var east = game._shop_door.get_parent().get_node("EastEntrance")
	game._show_street()
	game._show_shop(east)
	check(game._shop == null and east.closed_for_recovery, "East entrance observes the same closure")
	wanted._clear()
	game._clock._process(game._clock.day_seconds * 2 + 0.1)
	game._show_shop(east)
	bank = game._shop
	security = bank.robbery
	game._equip(game.PISTOL)
	bank.visitor.position = Vector2(581,188)
	game._rounds[game.PISTOL] = 8
	game._shot_cooldown[game.PISTOL] = 0
	security.fire(security.lamp.to_global(security.lamp.get_rect().get_center()))
	check(security.state.alarm_broken and not security.incident and wanted.level == 0, "Direct beacon hit before crime does not report")
	bank.visitor.position = Vector2(319,192)
	game._shot_cooldown[game.PISTOL] = 0
	security.fire(security.camera.to_global(security.camera.get_rect().get_center()))
	check(security.state.camera_broken and security.incident and wanted.level == 0, "Camera shares breakable shop behavior")
	var delayed = wanted.pending_shop_report(security.state.sequence)
	check(delayed != null and is_equal_approx(delayed.delay, wanted.DELAYED_ROBBERY_REPORT), "Last camera extends pending major-robbery report")
	wanted._advance_crimes(wanted.DELAYED_ROBBERY_REPORT + 0.01)
	check(wanted.level == 4, "City Bank still reports four stars after the camera delay")
	game._show_street()
	wanted._clear()
	game._clock._process(game._clock.day_seconds * 2 + 0.1)
	game._show_shop(east)
	bank = game._shop
	bank.visitor.position = Vector2(581,170)
	check(bank._context_label() == "破坏警报器" and bank._interact(), "Wall interaction can remove the alarm before a crime")
	bank.visitor.position = Vector2(480,205)
	var clerk: CharacterRig = bank.bubbles.clerk
	bank.robbery._threat(clerk.to_global(clerk.aim_center))
	var camera_report = wanted.pending_shop_report(bank.visit.sequence)
	check(camera_report != null and is_equal_approx(camera_report.delay, wanted.CAMERA_ALARM_WINDOW), "Intact camera reports on the usual schedule")
	await frames(85)
	check(bank.robbery.handover.piles.size() == 2, "Teller releases cash in separate bundles")
	bank.visitor.position = bank.register_area.get_center()
	before = wallet.balance
	check(bank._interact() and wallet.balance == before + 500 and bank.robbery.handover.piles.size() == 1,
			"A counter interaction takes exactly one delivered bundle")
	bank.robbery._hit(bank.robbery.teller, 10000, game.PISTOL)
	await frames(55)
	check(bank.robbery.handover.piles.size() == 1, "A fallen teller leaves only the delivered cash")
	check(bank.robbery.handover.piles.size() == 1 and bank.visit.teller_cash.cash == 1500,
			"The remaining bundle stays on the desk")
	wanted._accept_report(5, east.global_position)
	bank.visitor.position = bank.delivery_vault.piles[0].position
	check(bank._interact() and wanted.level == 5 and wanted.shop_offense == "金库抢劫案", "A vault robbery preserves a higher existing wanted level")
	game.queue_free()
	await process_frame
	var mixer_deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < mixer_deadline:
		OS.delay_msec(10)
		await process_frame
	if not failed:
		print("Bank occupants, cash, instant four-star alarm, both entries and camera deadlines passed")
	quit(int(failed))
