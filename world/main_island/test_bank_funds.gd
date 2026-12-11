extends "res://world/main_island/test_sunmart_interior.gd"

const Funds := preload("res://buildings/city_bank/bank_funds.gd")
const Routes := Funds.Routes


func _run() -> void:
	var accounts := Funds.new()
	seed(3901)
	var bases := [127000, 57000, 32000, 32000, 62000]
	for i in Routes.DOORS.size():
		var address: Vector2 = Routes.DOORS[i]
		var total := Funds.vault_base(address) + Funds.TELLER_BASE + accounts.safe_value(address) * int(Funds.FITTINGS[address].y)
		var band := accounts.estimate(address)
		check(total == bases[i] and band.x < total and total < band.y, "Initial balance and estimate at %s" % address)
	var frequencies := {}
	for day in 45:
		var increases := 0
		for tick in 8:
			var before := accounts.vault_extra(Routes.CITY)
			accounts.advance(day + (tick + 1) / 8.0)
			if accounts.vault_extra(Routes.CITY) > before:
				increases += 1
		check(increases <= 2, "At most two growth events per game day")
		frequencies[increases] = true
	check(frequencies.size() == 3, "Daily growth can occur zero, one or two times")
	for address: Vector2 in Routes.DOORS:
		check(accounts.vault_extra(address) == Funds.vault_base(address) and accounts.safe_value(address) == 10000, "Both caps at %s" % address)
	accounts = Funds.new()
	for i in 5:
		accounts.deposit(Routes.BAY, 5000)
	check(accounts.vault_extra(Routes.BAY) == 10000 and accounts.pending[Routes.BAY] == 15000, "Additional deliveries wait for a later credit")
	accounts.advance(1.25)
	check(accounts.vault_extra(Routes.BAY) >= 25000 and not accounts.pending.has(Routes.BAY), "Pending cases settle on the next eligible credit")

	var path := "/tmp/godot_bank_funds_%d.cfg" % OS.get_process_id()
	var address := Routes.CITY
	var west := await load_city_door(path)
	if not check(west != null, "Loaded bank door"):
		return quit(1)
	var east := west.get_parent().get_node("EastEntrance") as StorefrontDoor
	game.minimap.toggle()
	var map := game.minimap
	var city := map.places.place_names.find("城市银行")
	var bay := map.places.place_names.find("海湾汇兑银行")
	for door: Vector2 in Routes.DOORS:
		check(map._bank_label_at(door).is_empty(), "Overview hides bank estimates")
	map.legend.locate_index(bay)
	check(map._bank_label_at(Routes.BAY) == map.bank_labels[Routes.BAY], "Selected branch shows its own estimate")
	map.legend._select(map.legend._selection)
	check(map._bank_label_at(Routes.BAY).is_empty(), "Bank category alone hides the estimate")
	map.legend.locate_index(city)
	for door: Vector2 in Routes.DOORS:
		check(map._bank_label_at(door).begins_with("$") == (door == address), "Only the selected city bank shows an amount")
	if "--capture" in OS.get_cmdline_user_args():
		await frames(15)
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Actual game window dimensions")
		check(frame.save_png("res://ui/minimap/art/bank_estimates_in_game.png") == OK, "Saved map render")
	map.legend.locate_index(map.places.place_names.find("柑橘市场"))
	check(map._bank_label_at(address).is_empty(), "Switching to a shop hides the previous estimate")
	game.minimap.toggle()
	check(map._bank_label_at(address).is_empty(), "Compact map hides estimates")
	game._show_shop(east)
	var bank := game._shop as Game.BankInterior
	game.bank_delivery.funds.deposit(address, 3000)
	bank.visitor.position = bank.delivery_vault.piles[0].position
	var balance := game.arsenal.wallet.balance
	check(bank._interact() and game.arsenal.wallet.balance > balance, "Robbery pays the wallet")
	game._show_street()
	check(east.closed_for_recovery and west.closed_for_recovery, "Both entrances close")
	game._show_shop(west)
	check(game._shop == null, "Closed bank refuses entry")
	game.minimap.toggle()
	check(game.minimap.bank_labels[address] == "暂停营业", "Map reports closure")
	game.minimap.toggle()
	game._clock._process(game._clock.day_seconds * 1.99)
	check(west.closed_for_recovery, "Closed just before two days")
	game.vehicle_registry.save(-1, {}, -1, true)
	var file := ConfigFile.new()
	check(file.load(path) == OK, "Read saved bank state")
	var resumed := Funds.new()
	resumed.restore(file.get_value("banks", "funds"), 0.0)
	check(resumed.snapshot() == game.bank_delivery.funds.snapshot(), "Save restores balances, calendar and closure")
	game.queue_free()
	await process_frame
	west = await load_city_door(path)
	if not check(west != null and west.closed_for_recovery, "Reload keeps the branch shut"):
		return quit(1)
	east = west.get_parent().get_node("EastEntrance")
	check(east.closed_for_recovery, "Reload restores closure at the other entrance")
	game._clock._process(game._clock.day_seconds * 0.01 + 0.1)
	check(not east.closed_for_recovery and not west.closed_for_recovery, "Reopened after two game days")
	game._show_shop(west)
	bank = game._shop
	check(bank.visit.safe_cash.is_empty() and bank.visit.teller_cash.cash == Funds.TELLER_BASE and
			game.bank_delivery.stock == Funds.CITY_PALLETS and game.bank_delivery.funds.safe_value(address) == Funds.SAFE_BASE, "Reopened bank restores every cash source")
	game.queue_free()
	await process_frame
	DirAccess.remove_absolute(path)
	if not failed:
		print("Bank reserves, growth limits, map, closure, recovery and saved state passed")
	quit(int(failed))


func load_city_door(path: String) -> StorefrontDoor:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = path
	game.arsenal.ammo_upgrade_path = ""
	root.add_child(game)
	current_scene = game
	var address := Routes.CITY
	game.player.position = address + Vector2(0, 12)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	var west: StorefrontDoor
	for i in 180:
		await physics_frame
		west = game._store_door()
		if west:
			break
	return west
