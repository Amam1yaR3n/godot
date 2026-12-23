extends "res://world/main_island/test_tideline.gd"

const Job := preload("res://vehicles/mateo_job.gd")
const Chat := preload("res://ui/phone/whatup.gd")
const PaintShop := preload("res://ui/paint_shop.gd")
const Roadster := preload("res://vehicles/roadster/Roadster.tscn")
const Chiron := preload("res://vehicles/bugatti_chiron/BugattiChiron.tscn")
const BAY := Vector2(-12006, 7726)
var path := OS.get_temp_dir().path_join("mateo_job_%d.cfg" % OS.get_process_id())


func shot(image_path: String) -> void:
	if not capture and not ("--capture-tracker" in OS.get_cmdline_user_args() and image_path.ends_with("whatup_mateo_tracker_in_game.png")):
		return
	await process_frame
	RenderingServer.force_draw(false)
	var frame := root.get_texture().get_image()
	check(frame.get_size() == Vector2i(2304, 1280), "Native game resolution")
	check(frame.save_png(image_path) == OK, "Write native frame")


func start() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = path
	root.add_child(game)
	current_scene = game
	game.traffic.set_physics_process(false)


func talk_to_mateo() -> ContactLocation:
	var door = await approach(DOOR)
	var room := await enter_contact(door)
	room.visitor.position = Vector2(291, 117)
	await frames(2)
	room._touch_action(&"interact_vehicle")
	return room


func meet(lines: Array) -> void:
	var room := await talk_to_mateo()
	for line in lines:
		check(room._sale.dialogue.status.text == line, "Meeting dialogue: " + line)
		if line == Job.BRIEFING[0]:
			await shot(ART + "dialogue_in_game.png")
		room._sale.dialogue.intel.pressed.emit()
	room._sale.dialogue.leave.pressed.emit()
	room.exited.emit()
	await frames(42)


func open_message(expected: int) -> void:
	game._open_phone()
	await frames(35)
	var apps = game.get_node("PlayerPhone").apps
	apps.open_app(apps.WHATUP)
	await frames(24)
	var chat: Chat = apps.whatup
	chat.activate(chat.target(Chat.ROW.get_center()))
	check(chat.page == expected and not chat.mateo_unread(), "Read latest mission message")
	chat.activate(chat.target(Chat.CARD.get_center()))
	if expected == 1:
		check(game.minimap.waypoint() == game.vehicle_registry.mateo_target.global_position, "Pin the designated car")
		await shot("res://ui/phone/art/whatup_mateo_job_in_game.png")
	elif expected == 2:
		check(game.minimap.waypoint() == DOOR, "Pin Mateo for the return visit")
		await shot("res://ui/phone/art/whatup_mateo_return_in_game.png")
	elif expected == 3 and is_instance_valid(game.vehicle_registry.tracker_delivery):
		check(game.minimap.waypoint() == game.vehicle_registry.tracker_delivery.global_position, "Pin the previously scanned delivery after reload")
	elif expected >= 3:
		check(chat.target(Chat.CARD.get_center()) < 0, "Tracker job leaves discovery to the scanner")
		if expected == 3:
			await shot("res://ui/phone/art/whatup_mateo_tracker_in_game.png")
	game.get_node("PlayerPhone")._animate(true)
	await frames(38)


func check_locked() -> void:
	for model: PackedScene in [Roadster, Chiron]:
		var car := model.instantiate() as VehicleChassis
		game.get_node("Objects").add_child(car)
		var reg = game.vehicle_registry
		check(not reg.register(car) and not reg.sell(car, car.sale_price()), "Block tracked registration and sale: " + model.resource_path)
		car.free()


func check_tracker_delivery() -> void:
	await open_message(3)
	var target: VehicleChassis = game.get_node("Objects/BroadcastVan")
	game.player.global_position = target.global_position + Vector2(55, 18)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(20)
	game._open_phone()
	await frames(35)
	var phone = game.get_node("PlayerPhone")
	phone.apps.open_app(phone.apps.SCAN)
	var scanner = phone.scanner
	for tick in 500:
		await process_frame
		if scanner._cars.has(target) and not scanner._busy:
			break
	if not check(scanner.visible and scanner._cars.has(target), "AI scanner finds the street van"):
		phone._leave_scan()
		return
	var next := InputEventAction.new()
	next.action = &"ui_right"
	next.pressed = true
	for i in scanner._cars.size():
		if scanner._cars[scanner._selected] == target:
			break
		phone._input(next)
	check(target.has_meta(&"mateo_scanned") and not target.has_meta(&"mateo_driven"), "Viewing the ordinary tracker records only the scan")
	phone._leave_scan()
	phone._animate(true)
	await frames(35)
	var other := (load(target.scene_file_path) as PackedScene).instantiate() as VehicleChassis
	game.get_node("Objects").add_child(other)
	check(game.vehicle_registry.sell(other, other.sale_price()) and game.vehicle_registry.mateo_stage == Job.Stage.TRACKER, "Selling another van of the same model leaves the job active")
	other.free()
	game._board_vehicle(target, true)
	await frames(2) # Switching to the driving HUD clears the previous touch gesture.
	game.touch.move_finger = 0
	game.touch.movement = Vector2.from_angle(target.heading * TAU / 8.0)
	for tick in 100:
		if target.has_meta(&"mateo_driven"):
			break
		await physics_frame
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	check(target.has_meta(&"mateo_driven"), "Driving the scanned van qualifies it for delivery")
	game.free()
	start()
	target = game.vehicle_registry.tracker_delivery
	if not check(is_instance_valid(target) and target.has_meta(&"mateo_driven") and not game.vehicle_registry.owns(target), "Reload restores the same scanned delivery without granting ownership"):
		return
	await open_message(3)
	game._board_vehicle(target, true)
	target.position = BAY
	target.heading = 6
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(80)
	var shop: PaintShop = game.paint_shop
	check(shop.visible, "Delivery uses the normal paint shop counter")
	shop.get_node("Services").get_child(PaintShop.Service.SELL).pressed.emit()
	var balance := shop.wallet.balance
	var proceeds := target.sale_price()
	shop.confirm.pressed.emit()
	shop.confirm.pressed.emit()
	check(shop.wallet.balance == balance + proceeds and game.vehicle_registry.mateo_stage == Job.Stage.SOLD_UNREAD, "Sale pays once and sends the second job receipt")
	check(game.vehicle_registry.luxury_intel_available() and game.vehicle_registry.intel_price(false) == 0, "Free luxury lead unlocks when delivered, before reading the receipt")
	var luxury := Chiron.instantiate() as VehicleChassis
	game.get_node("Objects").add_child(luxury)
	check(game.vehicle_registry.trade_block(luxury).is_empty(), "The second sale unlocks advanced trackers before reading the receipt")
	game.free()
	start()
	check(game.get_node("HUD/PhoneButton/Unread").visible and not game.vehicle_registry.tracker_delivery, "Reload preserves the unread receipt and no delivery vehicle")
	await open_message(4)
	check(game.vehicle_registry.mateo_stage == Job.Stage.SOLD, "Reading the receipt closes the second job")
	game.free()
	start()
	luxury = Chiron.instantiate() as VehicleChassis
	game.get_node("Objects").add_child(luxury)
	game._board_vehicle(luxury, true)
	luxury.position = BAY
	luxury.heading = 6
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(80)
	shop = game.paint_shop
	shop.wallet.collect(game.vehicle_registry.registration_price(luxury))
	shop.get_node("Services").get_child(PaintShop.Service.REGISTER).pressed.emit()
	shop.confirm.pressed.emit()
	check(shop.visible and game.vehicle_registry.owns(luxury), "Paint shop registers an advanced tracker after reload")
	shop.get_node("Services").get_child(PaintShop.Service.SELL).pressed.emit()
	balance = shop.wallet.balance
	proceeds = luxury.sale_price()
	shop.confirm.pressed.emit()
	check(luxury.is_queued_for_deletion() and shop.wallet.balance == balance + proceeds and game.vehicle_registry.mateo_stage == Job.Stage.SOLD, "Paint shop buys the advanced tracker without replaying the mission")


func check_luxury_intel() -> void:
	var wallet = game.arsenal.wallet
	wallet.balance = 0
	wallet.bank_balance = 0
	var spent: int = wallet.total_spent
	check(wallet.membership_tier > 0, "Exercise luxury intel with an active membership")
	var room := await talk_to_mateo()
	var offer := room._sale.dialogue.intel
	check(offer.visible and not offer.disabled and offer.text == "领取免费豪车情报", "First luxury tip available with empty pockets")
	offer.pressed.emit()
	check(wallet.balance == 0 and wallet.bank_balance == 0 and game.minimap._intel_luxury.size() == 1, "Free tip places one luxury car on the map")
	var paid_price := Contact.Registry.INTEL_PRICE
	var paid_label := "购买豪车情报　$%d" % paid_price
	check(offer.disabled and game.vehicle_registry.has_pending_intel(Contact.Specialty.LUXURY_CAR), "Pending free tip blocks a second offer")
	room._sale.dialogue.leave.pressed.emit()
	room.exited.emit()
	await frames(42)
	game.free()
	start()
	wallet = game.arsenal.wallet
	wallet.collect(paid_price - 1)
	room = await talk_to_mateo()
	offer = room._sale.dialogue.intel
	check(offer.disabled and game.vehicle_registry.buy_intel(false) == Contact.Registry.PENDING_INTEL, "An open tip still blocks purchases after reload")
	var target: VehicleChassis = get_nodes_in_group(&"retained_vehicles").filter(func(v): return v.has_meta(&"contact_intel"))[0]
	check(game.vehicle_registry.sell(target, target.sale_price()), "Selling the target clears the lead")
	wallet.balance = paid_price - 1
	room._sale._refresh_choices()
	check(offer.disabled and offer.text == paid_label, "Members still need the full intel fee")
	check(game.vehicle_registry.buy_intel(false) == "情报费不足。", "Reject underfunded intel before issuing a lead")
	wallet.bank_balance = paid_price
	room._sale._refresh_choices()
	check(offer.visible and not offer.disabled and offer.text == paid_label, "Reload preserves the claimed free tip")
	offer.pressed.emit()
	check(wallet.balance == paid_price - 1 and wallet.bank_balance == 0 and game.minimap._intel_luxury.size() == 1, "Second luxury tip charges the full bank fee and adds one car")
	check(wallet.total_spent == spent, "Free and paid luxury intel do not count toward membership")
	room._sale.dialogue.leave.pressed.emit()
	room.exited.emit()
	await frames(42)


func _run() -> void:
	capture = "--capture" in OS.get_cmdline_user_args()
	start()
	while game._leaving_hospital:
		await physics_frame
	check_locked()
	await meet(Job.BRIEFING)
	var bay: Marker2D = game.get_node(Job.PARKING)
	var target: VehicleChassis = game.vehicle_registry.mateo_target
	check(not game.get_node("RoadClearance")._dispatch(target, null), "The tow service leaves the mission car on its curb")
	check(target.global_position == bay.global_position and target.get_meta(&"paint_color") == 3, "Fixed coral microcar at its curb")
	game.free()
	start()
	target = game.vehicle_registry.mateo_target
	check(target and target.global_position == game.get_node(Job.PARKING).global_position and game._whatup.mateo_unread(), "Restore the target and unread briefing")
	await open_message(1)
	var wanted = game.get_node("Wanted")
	var bike: VehicleChassis = game.get_node("Objects/StarterCar")
	game._board_vehicle(bike, true)
	bike.position.x += 9
	await frames(2)
	check(wanted.level == 0, "Riding the owned bicycle is legal")
	game._leave_vehicle(bike.position + Vector2(0, 18))
	var parked_car: VehicleChassis = game.get_node("Objects/HotelTaxi")
	game._board_vehicle(parked_car, true)
	wanted._accept_report(4, parked_car.position)
	parked_car.position.x += 9
	await frames(2)
	check(wanted.level == 4 and game.get_node("HUD/WantedStars")._offense.text == "偷车", "Ordinary roadside theft preserves an existing higher wanted level")
	game._leave_vehicle(parked_car.position + Vector2(0, 24))
	wanted._clear()
	game._board_vehicle(target, true)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(2)
	check(wanted.level == 0, "Entering the parked car without departing")
	game.touch.move_finger = 0
	game.touch.movement = Vector2.RIGHT
	for tick in 100:
		if wanted.level > 0:
			break
		await physics_frame
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	check(wanted.level == 2 and game.get_node("HUD/WantedStars")._offense.text == "偷车", "Actual curbside departure reports two stars for theft")
	await shot(ART + "curb_theft_in_game.png")
	var substitute := (load(Job.MODEL) as PackedScene).instantiate() as VehicleChassis
	game.get_node("Objects").add_child(substitute)
	check(game.vehicle_registry.sell(substitute, substitute.sale_price()) and game.vehicle_registry.mateo_target == target, "Another car of the same model sells without finishing the job")
	substitute.free()
	game._leave_vehicle(target.position + Vector2(0, 24))
	wanted._clear()
	game._board_vehicle(target, true)
	target.position = BAY
	target.heading = 6
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(80)
	var shop: PaintShop = game.paint_shop
	check(wanted.level == 0 and shop.visible, "Re-entered stolen car can be sold without a second theft")
	shop.get_node("Services").get_child(PaintShop.Service.SELL).pressed.emit()
	var balance: int = shop.wallet.balance
	var proceeds := target.sale_price()
	shop.confirm.pressed.emit()
	shop.confirm.pressed.emit()
	check(shop.wallet.balance == balance + proceeds and game.vehicle_registry.mateo_stage == Job.Stage.RETURN_UNREAD, "One sale pays once and delivers the callback")
	check_locked()
	game.free()
	start()
	check(game.vehicle_registry.wallet.balance == balance + proceeds and not game.vehicle_registry.mateo_target and game.get_node("HUD/PhoneButton/Unread").visible, "Sold car, balance and callback survive restart")
	await open_message(2)
	check(game.vehicle_registry.mateo_stage == Job.Stage.RETURN_READ, "Reading the callback keeps tracker service locked")
	check_locked()
	await meet(Job.DEBRIEF)
	game.free()
	start()
	var registry = game.vehicle_registry
	check(registry.mateo_stage == Job.Stage.TRACKER_UNREAD and game.get_node("HUD/PhoneButton/Unread").visible, "Unlock persists after debrief")
	registry.release(game.get_node("Objects/StarterCar"))
	var roadster := Roadster.instantiate() as VehicleChassis
	game.get_node("Objects").add_child(roadster)
	check(registry.register(roadster) and registry.sell(roadster, roadster.sale_price()), "Register and sell a normal tracker car after debrief")
	var luxury := Chiron.instantiate() as VehicleChassis
	game.get_node("Objects").add_child(luxury)
	check(not registry.register(luxury) and not registry.sell(luxury, luxury.sale_price()), "Advanced trackers still refused")
	check(registry.mateo_stage == Job.Stage.TRACKER_UNREAD, "Unscanned tracker sale does not deliver")
	registry.buy_intel(false)
	check(game.minimap._intel_luxury.is_empty(), "The second job must be delivered before Mateo sells leads")
	# An existing save from before the second job starts at the first job's clearance.
	registry.mateo_stage = Job.Stage.CLEARED
	registry.save()
	game.free()
	start()
	check(game.vehicle_registry.mateo_stage == Job.Stage.TRACKER_UNREAD, "Older cleared saves receive the next assignment")
	await check_tracker_delivery()
	await check_luxury_intel()
	game.free()
	var audio_deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < audio_deadline:
		await process_frame
	DirAccess.remove_absolute(path)
	print("Mateo job ", "FAILED" if failed else "verified")
	quit(int(failed))
