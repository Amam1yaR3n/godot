extends "res://world/main_island/test_taxi_ride.gd"

const Catalog := preload("res://characters/polo_man/medicine_catalog.gd")

func capture(label: String) -> void:
	var flag := "--capture-tracking" if label.begins_with("tracking_") else "--capture"
	if flag not in OS.get_cmdline_user_args():
		return
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	if check(frame.get_size() == Vector2i(2304, 1280), "Native delivery capture"):
		frame.save_png("res://ui/phone/art/meituan_%s_in_game.png" % label)


func start_game(path: String) -> void:
	seed(465)
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = path
	game.get_node("Traffic")._rng.seed = 465
	game.get_node("Pedestrians").population_seed = 465
	root.add_child(game)
	current_scene = game
	while game._leaving_hospital:
		await physics_frame
	game.player.position = Vector2(-10756, 9335)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	game.get_node("StreetEvening").apply_hour(15.5)
	await frames(15)


func run() -> void:
	var path := "user://takeaway_test_%d.cfg" % OS.get_process_id()
	await start_game(path)
	game._open_phone()
	await frames(32)
	var apps = game.get_node("PlayerPhone").apps
	var service := game.takeaway
	var app = apps.takeaway
	tap_phone(apps._slot_center(apps.HOME_APPS.find(apps.TAKEAWAY)))
	await frames(32)
	if not check(app.visible and service.shops.size() == 19, "All delivery merchants are visible"):
		quit(1)
		return
	var places := game.minimap.places
	for i in places.locations.size():
		var shop := places.place_names[i]
		if service.branches.has(shop):
			var loc := places.locations[i]
			check(Vector2(loc.x, loc.y).distance_to(game.player.position) / service.UNITS_PER_METRE >= float(service.branches[shop].metres) - 0.001, "Nearest branch of " + shop)
	var all_products := {}
	for key: String in service.menus:
		for id: String in service.menus[key]:
			var item := service.product(id)
			check(item.price > 0 and item.icon and not item.title.is_empty(), "Sale data for " + id)
			all_products[id] = true
	for id: String in Catalog.stock:
		check(all_products.has(id), "Medicine " + id)
	await capture("shops")
	tap_phone(app._row_rect(0).get_center())
	await frames(2)
	var first: String = app.rows[0].id
	tap_phone(Vector2(121, 85))
	tap_phone(Vector2(121, 85))
	tap_phone(Vector2(92, 85))
	check(app.page == app.Page.MENU and service.quote().count == 1, "Touch add and subtract")
	await capture("menu")
	service.change("棕榈药房", "pocket_stamina", 2)
	tap_phone(Vector2(111, 248))
	await frames(2)
	var quote := service.quote()
	check(quote.fees == service.branches[app.shop].fee + service.branches["棕榈药房"].fee, "Each merchant charges once")
	check(quote.fees >= 48 and service.branches[service.shops.back()].fee > service.branches[service.shops.front()].fee, "Substantial distance fee")
	await capture("cart")
	var wallet := service.wallet
	check(not game.minimap.courier_marker.visible, "No courier marker before payment")
	var cash := wallet.balance
	wallet.balance = 0
	tap_phone(Vector2(111, 248))
	check(not service.pending() and quote == service.quote(), "Rejected payment preserves cart")
	wallet.balance = cash
	tap_phone(Vector2(111, 248))
	check(service.pending() and wallet.balance == cash - quote.goods - quote.fees and service.cart.is_empty(), "Paid at checkout exactly once")
	game.taxi.refresh_app()
	check(game.taxi.app.available and service.checkout() == "外卖配送中", "Paid delivery allows cab booking but blocks duplicate payment")
	check(wallet.total_spent == quote.goods, "Membership credits goods only")
	var file := ConfigFile.new()
	check(file.load(path) == OK and file.get_value("player", "delivery").order.has(first), "Paid cargo survives reload")
	if "--reload" in OS.get_cmdline_user_args():
		game.queue_free()
		await frames(3)
		await start_game(path)
		service = game.takeaway
		wallet = service.wallet
		apps = game.get_node("PlayerPhone").apps
		app = apps.takeaway
		check(service.pending() and wallet.balance == cash - quote.goods - quote.fees, "Reload resumes without charging again")
	for i in 5400:
		await physics_frame
		if service.trip:
			break
	if not check(service.trip != null, "Courier dispatched"):
		quit(1)
		return
	var view := root.get_canvas_transform().affine_inverse() * root.get_visible_rect()
	check(not view.grow(60).has_point(service.trip.car.position) and service.trip.car.driver_view.visible, "Mounted rider spawns offscreen")
	print("Delivery vehicle: ", service.trip.car.scene_file_path)
	var map := game.minimap
	check(map.courier_marker.visible and map.courier == service.trip.car, "Paid order tracks dispatched vehicle")
	if "--leave-enroute" in OS.get_cmdline_user_args():
		var pickup: Vector2 = wallet.delivery.pickup_point
		var direction := Vector2.RIGHT if service.trip.car.position.x < pickup.x else Vector2.LEFT
		game.player.global_position = pickup + direction * (game.PICKUP_RADIUS - 32)
		game.camera.reset_smoothing()
		game.camera.force_update_scroll()
		map.choose_ride_destination()
		game.taxi._request(Vector2(4533, -1191))
		if not check(game.taxi.trip != null and service.pending(), "Book a taxi while a delivery is on its way"):
			quit(1)
			return
		game.player.global_position += direction * 64
		await game._order_clock.timeout
		await process_frame
		check(service.order_status().is_empty() and service.trip == null and not map.courier_marker.visible, "Leaving the delivery address cancels dispatch and clears rider marker")
		check(game.taxi.trip != null and map.taxi_location.is_finite(), "Nearer taxi booking survives delivery cancellation")
		file.load(path)
		check(not file.get_value("player", "delivery").has("order"), "Canceled delivery will not dispatch on reload")
		game.queue_free()
		await frames(3)
		DirAccess.remove_absolute(path)
		quit(int(failed))
		return
	var tracking := "--tracking" in OS.get_cmdline_user_args() or "--capture-tracking" in OS.get_cmdline_user_args()
	if tracking:
		await capture("tracking_radar")
		game._open_phone()
		await frames(32)
		tap_phone(apps._slot_center(apps.HOME_APPS.find(apps.TAKEAWAY)))
		await frames(32)
		check(app.page == app.Page.ORDER and app.targets.has(app.TRACK), "Active order offers map tracking")
		tap_phone(app.targets[app.TRACK].get_center())
		await frames(42)
		if not check(map.expanded and not paused, "Tracking opens live full map"):
			quit(1)
			return
		await capture("tracking_map")
	var early := "--meet-early" in OS.get_cmdline_user_args()
	if early:
		var bike := service.trip.car
		var meet := bike.exit_position(game.player, game._player_bounds)
		if not check(meet.is_finite() and meet.distance_to(service.trip.taxi_stop) > 64, "Meet rider well before the planned stop"):
			quit(1)
			return
		game.player.global_position = meet
	var start_marker := map.courier_marker.position
	var marker_moved := false
	var captured := false
	var walked := false
	var captured_handoff := false
	for i in 9000:
		await physics_frame
		if map.courier_marker.visible and map.courier_marker.position.distance_to(start_marker) >= 1:
			marker_moved = true
		if service.trip and not captured and game.player.position.distance_to(service.trip.car.position) < 130:
			await capture("courier")
			captured = true
		if service.walker and not walked:
			walked = true
			check(map.courier == service.walker and map.courier_marker.visible, "Marker follows rider on foot")
			check(service.trip.driver_look == service.walker.get("look"), "Same uniform and appearance on foot")
		if service.walker and not captured_handoff and service.pending() and service.walker.position.distance_to(game.player.position) <= 25:
			check(not service.trip.car.driver_view.visible and service.parcel.is_visible_in_tree(), "Dismounted rider carries the package")
			await capture("handoff")
			captured_handoff = true
		if not service.pending():
			break
	if not check(not service.pending() and service.ground_items.size() == 2, "Paid cargo handed over by courier"):
		quit(1)
		return
	check((early or marker_moved) and not map.courier_marker.visible and map.courier == null, "Moving marker clears at handoff")
	if tracking:
		check(map.expanded and paused, "Map resumes its usual pause after delivery")
		map.toggle()
	if early:
		check(not walked and service.trip == null, "Rider delivered immediately at the meeting point")
	else:
		check(walked, "Courier dismounts and reaches the stationary customer")
	game.taxi.refresh_app()
	check(game.taxi.app.available and service.checkout() == "外卖待取货", "Ground delivery keeps only its own slot")
	var original_deadline: float = wallet.delivery.pickup_by
	var positions := {}
	for item: Node2D in service.ground_items:
		positions[service.ground_items[item].id] = item.global_position
		check(item.is_visible_in_tree() and item.global_position.distance_to(game.player.position) <= 24, "Goods lie at the actual handoff")
	if "--capture-ground" in OS.get_cmdline_user_args():
		await frames(26)
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		if check(frame.get_size() == Vector2i(2304, 1280), "Native ground delivery capture"):
			frame.save_png("res://ui/phone/art/meituan_ground_delivery_in_game.png")
	if walked:
		for i in 1200:
			await physics_frame
			if not service.returning:
				break
		check(not service.returning, "Courier walks back to the bike")
	if "--reload" in OS.get_cmdline_user_args():
		var legacy_balance := wallet.balance
		wallet.delivery["bag"] = {"pocket_focus": 1}
		game.vehicle_registry.save()
		game.queue_free()
		await frames(3)
		await start_game(path)
		service = game.takeaway
		wallet = service.wallet
		check(wallet.delivery.pickup_by == original_deadline, "Reload keeps the original collection deadline")
		check(not wallet.delivery.has("bag") and wallet.balance == legacy_balance and service.ground_items.size() == 3, "Legacy bag converted once alongside existing drops")
		for item: Node2D in service.ground_items:
			var id: String = service.ground_items[item].id
			if positions.has(id):
				check(item.global_position.is_equal_approx(positions[id]), "Uncollected delivery restored at its original position")
	game.player.global_position = positions["pocket_stamina"]
	wallet.medicines = PackedStringArray(["treatment", "adrenaline"])
	interact()
	var medicine = game._nearest_item()
	check(medicine and service.ground_items.get(medicine, {}).get("qty") == 2, "Full medicine slots leave both doses on the ground")
	wallet.medicines = PackedStringArray(["", ""])
	interact()
	check(wallet.medicines[0] == "pocket_stamina" and service.ground_items[medicine].qty == 1, "Pick up one dose from a stack")
	if "--leave" in OS.get_cmdline_user_args():
		var origin: Vector2 = wallet.delivery.pickup_point
		game.player.global_position = origin + Vector2.RIGHT * game.PICKUP_RADIUS
		game._check_orders()
		check(service.awaiting_pickup(), "Delivery remains at the radius boundary")
		game.player.global_position.x += 1
		game._check_orders()
		check(service.order_status().is_empty() and wallet.medicines[0] == "pocket_stamina", "Leaving cancels uncollected goods and preserves collected goods")
		file.load(path)
		check(not file.get_value("player", "delivery").has("pickup_point"), "Canceled pickup point cleared on disk")
		game.queue_free()
		await frames(3)
		DirAccess.remove_absolute(path)
		quit(int(failed))
		return
	if "--timeout" in OS.get_cmdline_user_args():
		check(service.awaiting_pickup() and service.checkout() == "外卖待取货", "Partial collection keeps order exclusive")
		game._open_phone()
		await frames(32)
		apps = game.get_node("PlayerPhone").apps
		app = apps.takeaway
		tap_phone(apps._slot_center(apps.HOME_APPS.find(apps.TAKEAWAY)))
		await frames(32)
		check(app.page == app.Page.ORDER and app.rows.size() == 2 and not app.targets.has(app.TRACK), "Phone shows only the current order's remaining goods for pickup")
		wallet.delivery.pickup_by = Time.get_unix_time_from_system() - 1
		if "--expire-offline" in OS.get_cmdline_user_args():
			game.vehicle_registry.save()
			game.queue_free()
			await frames(3)
			await start_game(path)
			service = game.takeaway
			wallet = service.wallet
		else:
			await game._order_clock.timeout
			await process_frame
			check(app.page == app.Page.SHOPS and not app.targets.has(app.ORDER), "Open phone clears the expired order")
		check(not service.awaiting_pickup() and not service.pending() and wallet.medicines[0] == "pocket_stamina", "Expired order keeps collected dose")
		for remaining: Dictionary in service.ground_items.values():
			check(not positions.has(remaining.id), "Only uncollected current order removed")
		file.load(path)
		check(not file.get_value("player", "delivery").has("pickup_by") and file.get_value("player", "delivery").ground == wallet.delivery.ground, "Cancellation is saved")
		if "--reload" in OS.get_cmdline_user_args():
			check(service.ground_items.size() == 1, "Legacy purchase preserved at expiry")
		game.taxi.refresh_app()
		check(game.taxi.app.available, "Taxi booking unlocks")
		service.refresh()
		service.change("棕榈药房", "pocket_focus", 1)
		check(service.checkout().is_empty(), "Next delivery can be paid")
		game.queue_free()
		await frames(3)
		DirAccess.remove_absolute(path)
		print("Delivery timeout and order exclusion passed: ", not failed)
		quit(int(failed))
		return
	interact()
	check(wallet.medicines[1] == "pocket_stamina" and not service.ground_items.has(medicine), "Pick up final dose")
	game.player.global_position = positions[first]
	interact()
	check(game._held_item != null and game._held_item.item_name == service.product(first).title, "Street interaction puts delivered food in hand")
	check(service.order_status().is_empty(), "Full collection releases order immediately")
	file.load(path)
	for stack: Dictionary in file.get_value("player", "delivery").ground:
		check(not positions.has(stack.id), "Picked up items cannot respawn")
	game.queue_free()
	await frames(3)
	DirAccess.remove_absolute(path)
	print("Delivery merchants, nearest branches, cart, pricing, courier, handoff and use: ", not failed, " / ", all_products.size(), " products")
	quit(int(failed))
