extends "res://world/main_island/test_scooter_bros.gd"

func run() -> void:
	start()
	var registry := game.vehicle_registry
	var car := game.get_node("Objects/StarterCar") as VehicleChassis
	check(registry.owns(car) and not registry.scooter_member(), "Standard account on a fresh save")
	while game._leaving_hospital:
		await physics_frame
	game._open_phone()
	await frames(40)
	tap(Vector2(60, 143))
	await frames(24)
	tap(Vector2(70, 60))
	tap(App.UPGRADE_ROW.get_center())
	check(app.upgrading, "Upgrade from the vehicle page")
	await capture("scooter_premium_purchase_in_game")
	var wallet := registry.wallet
	var funds := wallet.balance
	tap(App.CANCEL_ROW.get_center())
	check(app.detail and not app.upgrading and wallet.balance == funds, "Cancel returns without paying")
	tap(App.UPGRADE_ROW.get_center())
	wallet.balance = 0
	tap(App.BUY_ROW.get_center())
	check(app.upgrading and app.feedback == "余额不足" and not registry.scooter_member(), "Insufficient funds")
	wallet.collect(funds)
	tap(App.BUY_ROW.get_center())
	var after_purchase := funds - registry.SCOOTER_PREMIUM_PRICE
	check(wallet.balance == after_purchase and registry.free_services() == 3 and not app.upgrading, "One-time purchase grants three credits")
	check(not registry.buy_scooter_premium().is_empty() and wallet.balance == after_purchase, "Duplicate upgrade cannot debit")
	await capture("scooter_premium_member_in_game")
	car.condition.take_damage(40)
	tap(App.MEMBER_ORDER.get_center())
	check(app.delivered and registry.free_services() == 2 and wallet.balance == after_purchase and car.condition.repair_price() == 0, "Repair and delivery together consume one credit")
	tap(App.MEMBER_ORDER.get_center())
	check(registry.free_services() == 2, "Double tap is not another service")
	tap(App.RENAME_ROW.get_center())
	check(app.rename_dialog.visible, "Member can rename from vehicle menu")
	app.name_field.text = "夜班车"
	app.rename_dialog.confirmed.emit()
	app.rename_dialog.hide()
	tap(App.LOCATE_ROW.get_center())
	await frames(40)
	check(game.minimap.vehicle_waypoint == car.global_position, "Destination points to the delivered car")
	game.free()
	start()
	registry = game.vehicle_registry
	car = game.get_node("Objects/StarterCar")
	check(app._vehicle_name(car) == "夜班车" and registry.free_services() == 2, "Nickname and redemptions survive reload")
	wallet = registry.wallet
	# A failed service must not consume one of the last two credits.
	var obstruction := StaticBody2D.new()
	var shape := CollisionShape2D.new()
	shape.shape = RectangleShape2D.new()
	shape.shape.size = Vector2(1800, 1800)
	obstruction.add_child(shape)
	game.get_node("Objects").add_child(obstruction)
	obstruction.global_position = game.player.global_position
	await physics_frame
	await physics_frame
	check(registry.deliver(car, 0) == "附近道路无空位" and registry.free_services() == 2, "Blocked service preserves credit")
	obstruction.free()
	await physics_frame
	check(registry.deliver(car, 0).is_empty() and registry.deliver(car, 0).is_empty(), "Last two free services")
	check(wallet.balance == after_purchase and registry.free_services() == 0, "Three free services share one allowance")
	check(registry.deliver(car, 0) == "费用已更新", "Stale free quote cannot become a paid order")
	var fee := registry.delivery_price(car)
	check(fee == registry.DELIVERY_FEE and registry.deliver(car, fee).is_empty() and wallet.balance == after_purchase - fee, "Fourth service uses normal pricing")
	var until_midnight := (1.0 - fposmod(game.bank_delivery.funds.now, 1.0)) * game._clock.day_seconds
	game._clock._process(until_midnight + 0.2)
	check(registry.free_services() == 3 and registry.deliver(car, fee) == "费用已更新", "New calendar day refreshes the quote and quota")
	game._clock._process(game._clock.day_seconds * 2)
	check(registry.free_services() == 3, "Unused days do not accumulate")
	game.free()
	DirAccess.remove_absolute(save_path)
	if not failed:
		print("Scooter Premium purchase, membership screen, daily services, fees and reload passed")
	quit(int(failed))
