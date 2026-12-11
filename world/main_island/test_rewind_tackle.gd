extends "res://world/main_island/test_tideline.gd"

const Elias := Contact.Elias
const REWIND_DOOR := Vector2(14995, -7085)
const REWIND_ART := "res://buildings/bait_charter_shack/rewind/art/"


func _run() -> void:
	capture = "--capture" in OS.get_cmdline_user_args()
	game = load("res://world/IslandGame.tscn").instantiate()
	var save := OS.get_temp_dir().path_join("rewind_test_%d.cfg" % OS.get_process_id())
	game.vehicle_registry.save_path = save
	root.add_child(game)
	current_scene = game
	while game._leaving_hospital:
		await physics_frame
	await visit_rewind()
	game.queue_free()
	# Let the audio mixer release its voices after the fixed-rate test.
	var deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < deadline:
		OS.delay_msec(10)
		await process_frame
	DirAccess.remove_absolute(save)
	print("Rewind ", "FAILED" if failed else "verified")
	quit(1 if failed else 0)


func visit_rewind() -> void:
	var places = game.minimap.places
	var index: int = places.place_names.find("回线渔具铺")
	if not check(index >= 0 and places.place_names.count("回线渔具铺") == 1, "Unique Rewind marker"): return
	var marker: Vector3 = places.locations[index]
	check(Vector2(marker.x, marker.y) == REWIND_DOOR and places.icon_labels[int(marker.z)] == "接头地点", "Chart at door")
	var door = await approach(REWIND_DOOR)
	if not check(door and door.is_in_group("contact_entrances"), "Reach Rewind by the platform"): return
	var wanted = game.get_node("Wanted")
	wanted._accept_report(1, REWIND_DOOR)
	game._touch_action(&"interact_vehicle")
	check(not door.opened and game.get_node("HUD/GarageNotice").visible, "Wanted notice outside")
	wanted._clear()
	await frames(155)
	if capture:
		game.player.global_position = REWIND_DOOR + Vector2(26,35)
		var lights = game.get_node("StreetEvening")
		lights.apply_hour(12.0)
		await frames(8)
		await shot(REWIND_ART + "front_in_game.png")
		lights.apply_hour(22.0)
		await frames(5)
		await shot(REWIND_ART + "night_in_game.png")
		lights.apply_hour(12.0)
		await approach(REWIND_DOOR)
	game._touch_action(&"interact_vehicle")
	game.player.global_position = REWIND_DOOR + Vector2(26,35)
	await frames(9)
	check(door.leaf.frame > 0 and door.leaf.frame < 6, "Street door mid-swing")
	await shot(REWIND_ART + "swing_in_game.png")
	await frames(25)
	await shot(REWIND_ART + "open_in_game.png")
	await approach(REWIND_DOOR)
	wanted._accept_report(1, REWIND_DOOR)
	game._enter_shop(door)
	check(not game._shop and not game._door_fade, "Open entrance blocks wanted player")
	wanted._clear()
	game._touch_action(&"interact_vehicle")
	await frames(25)
	check(door.leaf.frame == 0, "Street door closes")
	var room := await enter_contact(door)
	if not check(room and room.contact_name == "埃利亚斯·莫拉", "Enter Rewind"): return
	var station := room.contact.position
	check(not room.contact.visible and not room.has_node("Room/Clerk"), "Workshop hidden from public")
	await shot(REWIND_ART + "public_in_game.png")
	if not await walk_records(room, Vector2(285,122)): return
	var tray = room.get_node("Room/RepairCabinet/Tray")
	var rest: Vector2 = tray.position
	room._touch_action(&"interact_vehicle")
	check(tray.position.y > rest.y and room._context_label() == "推回寄修托盘", "Ticket follows open tray")
	await shot(REWIND_ART + "tray_in_game.png")
	room._touch_action(&"interact_vehicle")
	check(tray.position == rest, "Tray closes")
	if not await walk_records(room, Vector2(231,170)): return
	if not await walk_records(room, Vector2(184,168)): return
	check(room._context_label() == "开门", "Booth accessible")
	game.touch.move_finger = 0
	game.touch.movement = Vector2.UP
	await frames(22)
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	check(not room._inside(), "Closed booth blocks entry")
	if not await walk_records(room, Vector2(184,168)): return
	room._touch_action(&"interact_vehicle")
	await frames(10)
	check(room.leaf.frame > 0 and room.leaf.frame < 6 and room.leaf.frame == room.leaf.get_node("Plaque").frame, "Door plate tracks physical pose")
	await shot(REWIND_ART + "booth_swing_in_game.png")
	await frames(25)
	if not await walk_records(room, Vector2(185,139)): return
	if not await walk_records(room, Vector2(143,123)): return
	check(room._at_contact() and room.contact.visible and room.contact.position == station and room.contact.facing == CharacterRig.Facing.FRONT, "Mechanic at fixed station")
	await check_peaceful_room(room)
	await shot(REWIND_ART + "bench_in_game.png")
	game.stolen_goods.put("银饰", 620, "triple")
	game.arsenal.wallet.collect(25_000)
	game.arsenal.wallet.total_spent = 500_000
	game.vehicle_registry.set_ines_stage(Contact.Ines.Stage.INTEL_UNREAD)
	var before: int = game.arsenal.wallet.balance
	room._touch_action(&"interact_vehicle")
	if not check(paused and room._sale and room._sale.dialogue.visible, "Elias dialogue opens"): return
	check("伊内丝" in room._sale.dialogue.status.text, "Elias recognizes the player referred by Ines")
	await shot(REWIND_ART + "dialogue_in_game.png")
	check(game.vehicle_registry.buy_intel(true).contains("海崖巷") and game.arsenal.wallet.balance == before, "Truck intel locked before proof")
	for line in Elias.BRIEFING:
		check(line in room._sale.dialogue.status.text, "Bank briefing line")
		room._sale.dialogue.intel.pressed.emit()
	check(game.vehicle_registry.elias_stage == Elias.Stage.BANK_UNREAD and not room._sale.dialogue.intel.visible, "Accepted bank assignment replaces intel offer")
	room._sale.dialogue.leave.pressed.emit()
	await frames(3)
	if not await walk_records(room, Vector2(185,139)): return
	if not await walk_records(room, Vector2(184,168)): return
	room._touch_action(&"interact_vehicle")
	await frames(25)
	check(room.leaf.frame == 0 and not room.contact.visible, "Closed workshop after visit")
	if not await walk_records(room, Vector2(285,188)): return
	game.touch.move_finger = 0
	game.touch.movement = Vector2.DOWN
	for tick in 180:
		await physics_frame
		if not game._shop and not paused:
			break
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	check(not game._shop and not paused, "Return to Headland at %s" % [game._shop.visitor.position if game._shop else game.player.global_position])
	await check_bank_assignment()
	var return_door = await approach(REWIND_DOOR)
	game._show_shop(return_door)
	room = game._shop as ContactLocation
	room.visitor.position = Vector2(143,123)
	room._interact()
	var balance: int = game.arsenal.wallet.balance
	check(game.vehicle_registry.buy_intel(true).contains("跟车"), "Returning to Elias alone does not unlock sales")
	for line in Elias.SECOND_BRIEFING:
		check(line == room._sale.dialogue.status.text, "Second assignment briefing")
		room._sale.dialogue.intel.pressed.emit()
	check(game.vehicle_registry.elias_stage == Elias.Stage.TAIL_UNREAD and not room._sale.dialogue.intel.visible and game.arsenal.wallet.balance == balance, "Mission assignment is separate from buying intel")
	room._sale.close()
	game._show_street()
	for tick in 600:
		await physics_frame
		if game.bank_delivery.mission_target():
			break
	var truck = game.bank_delivery.mission_target()
	if not check(truck != null, "Dispatched mission truck"): return
	game._open_phone()
	await frames(38)
	var phone = game.get_node("PlayerPhone")
	phone.apps.open_app(phone.apps.WHATUP)
	await frames(24)
	var chat = phone.apps.whatup
	chat.activate(chat.Target.ELIAS_THREAD)
	chat.activate(chat.target(chat.CARD.get_center()))
	check(chat.page == 2 and chat.truck_pinned and game.minimap.waypoint() == truck.position, "Chat card locates the assigned truck")
	await capture_frame("/tmp/elias_tail_in_game.png", "--capture-elias-tail")
	phone._animate(true)
	await frames(38)
	# The physical vault pickup is exercised in test_cash_delivery.
	game.vehicle_registry.set_elias_stage(Elias.Stage.INTEL_UNREAD)
	return_door = await approach(REWIND_DOOR)
	game._show_shop(return_door)
	room = game._shop as ContactLocation
	room.visitor.position = Vector2(143,123)
	room._interact()
	var spending: int = game.arsenal.wallet.total_spent
	check_vehicle_offer(room._sale, game.arsenal.wallet.balance, true)
	balance = game.arsenal.wallet.balance
	room._sale.dialogue.intel.pressed.emit()
	check(room._sale.dialogue.intel.disabled and game.vehicle_registry.buy_intel(true) == Contact.Registry.PENDING_INTEL and game.arsenal.wallet.balance == balance, "Pending truck tip blocks another purchase without charging")
	check(game.arsenal.wallet.total_spent == spending, "Truck intel is a fixed fee outside membership")
	room._sale.close()
	game._show_street()


func check_bank_assignment() -> void:
	var registry = game.vehicle_registry
	game._open_phone()
	await frames(35)
	var phone = game.get_node("PlayerPhone")
	phone.apps.open_app(phone.apps.WHATUP)
	await frames(24)
	var chat = phone.apps.whatup
	chat.activate(chat.target(chat.ELIAS_ROW.get_center()))
	chat.activate(chat.target(chat.CARD.get_center()))
	check(registry.elias_stage == Elias.Stage.BANK and chat.bank_pinned and game.minimap.waypoint() == Elias.BANK_PIN, "Elias thread pins the specific bank entrance")
	await capture_frame("res://ui/phone/art/elias_bank_job_in_game.png", "--capture-elias-bank")
	phone._animate(true)
	await frames(38)
	var other = await approach(Vector2(-10010,11300))
	game._show_shop(other)
	var bank = game._shop
	var safe: Sprite2D = bank.get_node("Room/Safe1")
	safe.frame = 1
	bank.visit.safe_cash[safe.name] = 100
	bank.safes.collect(safe)
	check(registry.elias_stage == Elias.Stage.BANK and not bank.proof_job, "Other branch safe does not count")
	game._show_street()
	var door = await approach(Elias.BANK_PIN)
	game._show_shop(door)
	bank = game._shop
	check(bank.proof_job and game.bank_delivery.viewed_bank == null, "Mission vault stays locked during deliveries")
	bank.visitor.position = bank.get_node("Room/VaultLeaf").position + Vector2(0, 22)
	bank._interact()
	check(not bank.vault_open and not bank._at_vault(), "No manual vault entry")
	bank.robbery.disable_lamp()
	bank.robbery.begin_incident()
	check(game.get_node("Wanted").level == bank.robbery_stars, "Skipping second objective dispatches immediately")
	safe = bank.get_node("Room/Safe1")
	bank.visitor.position = safe.position + Vector2(0, 9)
	check(not bank.safes.collect(safe) and registry.elias_stage == Elias.Stage.BANK, "Closed safe does not complete job")
	game.arsenal.wallet.collect(500)
	check(game.arsenal.buy_explosive(game.Arsenal.STICKY), "Shared equipment inventory")
	bank.robbery.action(&"equip_sticky")
	game._touch_fire()
	bank.visitor.position = bank.exit_point
	game._touch_fire()
	check(safe.frame == 1 and registry.elias_stage == Elias.Stage.BANK, "Opening the mission safe alone does not count")
	bank.visitor.position = safe.position + Vector2(0, 9)
	var before: int = game.arsenal.wallet.balance
	bank._interact()
	check(game.arsenal.wallet.balance > before and registry.elias_stage == Elias.Stage.DONE_UNREAD, "Actual pickup completes the bank assignment")
	var saved := ConfigFile.new()
	check(saved.load(registry.save_path) == OK and saved.get_value("contact", "elias_job") == Elias.Stage.DONE_UNREAD
			and saved.get_value("estate", "balance") == game.arsenal.wallet.balance, "Cash and completion share one checkpoint")
	game._show_street()
	game.get_node("Wanted")._clear()
	chat.activate(chat.Target.ELIAS_THREAD)
	chat.activate(chat.Target.PIN)
	check(registry.elias_stage == Elias.Stage.DONE and game.minimap.waypoint() == REWIND_DOOR, "Completion message leads back to Elias")
