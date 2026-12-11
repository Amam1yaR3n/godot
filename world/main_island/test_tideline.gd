extends "res://world/main_island/test_jewelry_shops.gd"

const DOOR := Vector2(-635, 6735)
const ART := "res://buildings/laundromat/interior/art/"


func _run() -> void:
	capture = "--capture" in OS.get_cmdline_user_args()
	game = load("res://world/IslandGame.tscn").instantiate()
	var save := OS.get_temp_dir().path_join("tideline_test_%d.cfg" % OS.get_process_id())
	game.vehicle_registry.save_path = save
	root.add_child(game)
	current_scene = game
	while game._leaving_hospital:
		await physics_frame
	await visit_laundry()
	game.queue_free()
	await process_frame
	DirAccess.remove_absolute(save)
	print("Tideline ", "FAILED" if failed else "verified")
	quit(1 if failed else 0)


func enter_contact(door) -> ContactLocation:
	if not door.opened:
		game._touch_action(&"interact_vehicle")
	await frames(28)
	game.touch.move_finger = 0
	game.touch.movement = Vector2.UP
	for tick in 100:
		await physics_frame
		if game._shop:
			break
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	await frames(38)
	return game._shop as ContactLocation


func capture_tailor(room: ContactLocation) -> void:
	if not capture:
		return
	var actor := room.contact
	var original := actor.facing
	var frame_size := Vector2i(116, 142)
	var strip := Image.create_empty(frame_size.x * 4, frame_size.y, false, Image.FORMAT_RGB8)
	var foot := Vector2i(root.get_final_transform() * actor.get_global_transform_with_canvas().origin)
	var box := Rect2i(foot - Vector2i(frame_size.x / 2, 136), frame_size)
	for row in 2:
		for i in 4:
			actor.facing = [CharacterRig.Facing.FRONT, CharacterRig.Facing.RIGHT, CharacterRig.Facing.BACK, CharacterRig.Facing.LEFT][i]
			for hand in actor.hands:
				hand.visible = row == 0
			await RenderingServer.frame_post_draw
			var frame := root.get_texture().get_image()
			check(frame.get_size() == Vector2i(2304,1280), "Native character frame")
			frame.convert(Image.FORMAT_RGB8)
			strip.blit_rect(frame, box, Vector2i(i * frame_size.x, 0))
		if row == 0:
			strip.save_png("res://characters/mateo_rios/art/in_game.png")
	actor.facing = original
	for hand in actor.hands:
		hand.show()


func visit_laundry() -> void:
	var places = game.minimap.places
	var index: int = places.place_names.find("潮线自助洗衣房")
	if not check(index >= 0 and places.place_names.count("潮线自助洗衣房") == 1, "One named laundry on chart"): return
	var place: Vector3 = places.locations[index]
	check(Vector2(place.x,place.y) == DOOR and places.icon_labels[int(place.z)] == "接头地点", "Map marker on the functional entrance")
	game.stolen_goods.put("银饰", 620, "triple")
	game.arsenal.wallet.collect(25_000)
	var door = await approach(DOOR)
	if not check(door and door.global_position == DOOR, "Reach the laundry storefront"): return
	var wanted = game.get_node("Wanted")
	wanted._accept_report(1, DOOR)
	game._touch_action(&"interact_vehicle")
	check(not door.opened and game.get_node("HUD/GarageNotice").visible, "Wanted entry refused at laundry")
	wanted._clear()
	await frames(155)
	if capture:
		game.player.global_position = DOOR + Vector2(30,35)
		await frames(8)
		await shot(ART + "shopfront_in_game.png")
		var light = game.get_node("StreetEvening")
		var hour: float = light.hour
		light.apply_hour(22.0)
		await frames(5)
		await shot(ART + "shopfront_night_in_game.png")
		light.apply_hour(hour)
		await approach(DOOR)
	game._touch_action(&"interact_vehicle")
	if capture:
		game.player.global_position = DOOR + Vector2(30,35)
		await frames(9)
		check(door.leaf.frame > 0 and door.leaf.frame < 6, "Storefront door mid-swing")
		await shot(ART + "swing_front_in_game.png")
	await frames(28)
	if capture:
		game.player.global_position = DOOR + Vector2(30,35)
		await frames(8)
		await shot(ART + "open_front_in_game.png")
		await approach(DOOR)
	wanted._accept_report(1, DOOR)
	game._enter_shop(door)
	check(not game._door_fade and not game._shop, "Open street door still rejects wanted player")
	wanted._clear()
	game._touch_action(&"interact_vehicle")
	await frames(28)
	check(not door.opened and door.leaf.frame == 0, "Street door closes after opening")
	var room := await enter_contact(door)
	if not check(room != null and room.contact_name == "马特奥·里奥斯", "Entered Mateo's shop"): return
	var station := room.contact.position
	check(not room.contact.visible and not room.has_node("Room/Clerk"), "Self-service floor conceals tailor")
	var desk := room.get_node("Room/HandoffTable")
	check(desk.get_node("CutFabric").texture != desk.get_node("FoldedFabric").texture, "Cut panel and folded bolt use distinct artwork")
	await shot(ART + "laundry_in_game.png")
	if not await walk_records(room, Vector2(110,181)): return
	if not await walk_records(room, Vector2(211,166)): return
	if not await walk_records(room, Vector2(262,163)): return
	check(room._context_label() == "开门", "Find the tailoring-room door")
	game.touch.move_finger = 0
	game.touch.movement = Vector2.UP
	await frames(20)
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	check(not room._inside(), "Closed door blocks the visitor")
	if not await walk_records(room, Vector2(262,164)): return
	room._touch_action(&"interact_vehicle")
	if capture:
		await frames(10)
		check(room.leaf.frame > 0 and room.leaf.frame < 6 and room.leaf.get_node("Plaque").frame == room.leaf.frame, "Plaque follows the opening door")
		await shot(ART + "partition_swing_in_game.png")
	await frames(25)
	check(room.leaf.frame == 6 and room.leaf.get_node("Plaque").frame == 6 and not room.contact.visible, "Open door and plaque without revealing tailor early")
	if not await walk_records(room, Vector2(265,138)): return
	if not await walk_records(room, Vector2(291,117)): return
	check(room._at_contact() and room.contact.visible and room.contact.position == station and room.contact.facing == CharacterRig.Facing.FRONT, "Tailor visible, stationary and facing south")
	await check_peaceful_room(room)
	await shot(ART + "tailor_in_game.png")
	await capture_tailor(room)
	var before: int = game.arsenal.wallet.balance
	room._touch_action(&"interact_vehicle")
	if not check(paused and room._sale and room._sale.dialogue.visible, "Mateo's dialogue opens"): return
	check(game.vehicle_registry.intro_message == game.WhatUp.Status.MET, "Meeting Mateo completes the WhatUp invitation")
	await shot(ART + "dialogue_in_game.png")
	for line in Contact.Registry.Mateo.BRIEFING:
		check(room._sale.dialogue.status.text == line, "Mateo briefing in the tailoring room")
		room._sale.dialogue.intel.pressed.emit()
	check(is_instance_valid(game.vehicle_registry.mateo_target), "Accepted fixed curbside pickup")
	check(not room._sale.dialogue.intel.visible, "Mateo withholds luxury tips during the first job")
	game.vehicle_registry.buy_intel(false)
	check(game.arsenal.wallet.balance == before and game.minimap._intel_luxury.is_empty(), "Locked tips cannot charge or spawn a car")
	room._sale.dialogue.leave.pressed.emit()
	await frames(3)
	if not await walk_records(room, Vector2(265,138)): return
	if not await walk_records(room, Vector2(264,165)): return
	room._touch_action(&"interact_vehicle")
	await frames(25)
	check(room.leaf.frame == 0 and room.leaf.get_node("Plaque").frame == 0, "Door and plaque close from public floor")
	if not await walk_records(room, Vector2(110,175)): return
	if not await walk_records(room, Vector2(87,222)): return
	game.touch.move_finger = 0
	game.touch.movement = Vector2.DOWN
	await frames(70)
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	if not check(not game._shop and not paused, "Exit through street door"): return
	var other = await approach(Vector2(2739,1167))
	if not check(other != null, "Reach Side B"): return
	var records := await enter_contact(other)
	check(records and records.contact_name == "伊内丝·维加" and records.ledger.treasure_tips.is_empty() and records.ledger.value() == 620 and records.registry == game.vehicle_registry, "Both contacts use the same ledger and vehicle targets")
	if records:
		await shot("res://buildings/side_b_records/interior/art/sales_floor_in_game.png")


func check_vehicle_offer(screen: Contact, before: int, cash_truck: bool) -> void:
	var expected := "运钞车" if cash_truck else "豪车"
	check(screen.dialogue.intel.text == "购买%s情报　$10000" % expected, "Only the local vehicle tip is listed")
	check(screen.dialogue.find_children("*", "Button", true, false).size() == 2 and screen.dialogue.sale == null and screen.sheet == null, "Only purchase and leave are available")
	screen.dialogue.sale_requested.emit()
	screen.sell()
	check(game.stolen_goods.value() == 620 and game.arsenal.wallet.balance == before, "Vehicle contacts cannot buy jewelry")
	screen.dialogue.intel.pressed.emit()
	check(game.arsenal.wallet.balance == before - 10_000 and game.stolen_goods.treasure_tips.is_empty(), "Only one vehicle tip is charged")
	check(game.minimap._intel_trucks.size() == int(cash_truck) and game.minimap._intel_luxury.size() == int(not cash_truck), "Only the purchased vehicle is marked")
	if cash_truck:
		check(game.vehicle_registry.tipped_truck == game.bank_delivery.truck and game.bank_delivery.truck.cargo_cash == Contact.Registry.CashTransport.SHIPMENT, "Truck intel marks the live delivery")
		return
	var targets := get_nodes_in_group(&"retained_vehicles").filter(func(vehicle): return vehicle.has_meta(&"contact_intel"))
	if not check(targets.size() == 1, "One vehicle spawned"): return
	var target: VehicleChassis = targets[0]
	check(Contact.Registry.INTEL_MODELS.any(func(model): return model.resource_path == target.scene_file_path), "Laundry contact marks a luxury model")
