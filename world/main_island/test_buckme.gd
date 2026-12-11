extends "res://world/main_island/test_sunmart_interior.gd"

const Wallet := preload("res://characters/polo_man/wallet.gd")
var path := "user://test_buckme_%s.cfg" % OS.get_process_id()


func start_game() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = path
	game.get_node("StreetEvening").day_seconds = 0
	root.add_child(game)
	current_scene = game


func set_game_day(day: float) -> void:
	game._clock.elapsed_days = day - game._bank_clock_origin
	game._reopen_shops()


func buy_full_tank(expected: int) -> void:
	var station := preload("res://buildings/gas_station/GasStationFront.tscn").instantiate()
	var sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate() as VehicleChassis
	game.add_child(station)
	game.add_child(sedan)
	sedan.global_position = station.get_node("ForecourtGround/PumpSlab").global_position
	sedan.player_driven = true
	sedan.fuel_fraction = 0.0
	var service := game.station_service
	service.track(sedan)
	check(service.visible and not service.refuel.disabled and service._fuel_amount.text == "$%d" % expected, "Pump displays payable price")
	service.refuel.pressed.emit()
	check(sedan.fuel_fraction == 1.0, "Refuel through pump button")
	service.track(null)
	sedan.free()
	station.free()


func check_interest_segments() -> void:
	var account := Wallet.new()
	account.balance = 1_000_000
	account.bank_balance = 100_000
	account.restore_membership({"spent": 499_999}, 0.0)
	account.advance_game_time(0.5)
	check(account.spend(1) and account.membership_tier == 2, "Midday rate change")
	account.advance_game_time(1.0)
	check(account.bank_balance == 100_075, "Half a day at each tier earns 25 + 50")
	account.bank_balance = 500
	account.advance_game_time(3.0)
	check(account.bank_balance == 501, "Carry fractional interest over two midnights")
	account.free()


func _run() -> void:
	check_interest_segments()
	var legacy := ConfigFile.new()
	legacy.set_value("estate", "balance", 99_950)
	legacy.set_value("estate", "bank_balance", 100_060)
	legacy.set_value("banks", "funds", {"time": 1.0})
	check(legacy.save(path) == OK, "Seed pre-membership save")
	start_game()
	var w := game.arsenal.wallet
	check(w.total_spent == 0 and w.membership_tier == 0, "Old balances do not imply past spending")
	check(w.spend(99_950) and w.balance == 0, "Cash purchase")
	set_game_day(1.25)
	buy_full_tank(60)
	check(w.bank_balance == 100_000, "Threshold order is full price from bank")
	check(w.total_spent == 100_010 and w.membership_tier == 1 and w.purchase_price(60) == 57, "Next order receives discount")
	set_game_day(1.75)
	check(w.transfer(100_000, false).is_empty() and w.bank_balance == 0, "Withdraw before midnight")
	buy_full_tank(57)
	check(w.total_spent == 100_067 and w.balance == 99_943, "Transfers do not count and discounted cash counts once")
	game.free()
	start_game()
	w = game.arsenal.wallet
	check(w.total_spent == 100_067 and w.bank_balance == 0, "Restore before midnight")
	set_game_day(2.0)
	check(w.bank_balance == 25, "Only member half-day earns interest after withdrawal")
	set_game_day(2.0)
	game.free()
	start_game()
	w = game.arsenal.wallet
	check(w.bank_balance == 25 and w.total_spent == 100_067, "Midnight does not replay or count as spend")

	var registry := game.vehicle_registry
	w.collect(10_000_000)
	check(registry.buy_garage("SingleGarage"), "Buy first deed")
	check(w.total_spent == 114_317 and registry.next_garage_price() == 38_000, "Deed and next quote use actual member prices")
	check(not registry.buy_garage("SingleGarage") and w.total_spent == 114_317, "Repeated purchase earns no progress")
	check(w.spend(410_000) and w.total_spent == 503_817 and w.membership_tier == 2, "Use old discount on second threshold")
	var before := w.balance
	check(registry.buy_garage("CivicGarage") and before - w.balance == 36_000 and w.total_spent == 539_817, "Second-tier deed charges 36,000 once")
	check(w.spend(5_000_000) and w.membership_tier == 3 and w.purchase_price(60) == 48, "Third-tier service price")
	var progress := w.total_spent
	before = w.balance
	check(not w.spend(60, func(_cash: int, _bank: int) -> bool: return false), "Refuse failed purchase commit")
	check(w.total_spent == progress and w.balance == before, "Failed purchase preserves progress and money")
	check(w.transfer(1_000_000, true).is_empty(), "Deposit at top tier")
	set_game_day(3.0)
	check(w.bank_balance == 1_002_025, "Third-tier full-day interest")
	if "--capture" in OS.get_cmdline_user_args():
		while game._leaving_hospital:
			await physics_frame
		game._open_phone()
		await frames(40)
		var apps = game.get_node("PlayerPhone").apps
		apps.open_app(apps.BUCKME)
		await frames(45)
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Native BuckMe capture")
		check(frame.save_png("res://ui/banking/art/buckme.png") == OK, "Save BuckMe page")
	game.free()
	DirAccess.remove_absolute(path)
	# The audio mixer releases scene sounds on its own real-time thread.
	await process_frame
	var deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < deadline:
		OS.delay_msec(10)
		await process_frame
	if not failed:
		print("BuckMe membership, payments, deeds, interest and reload passed")
	quit(int(failed))
