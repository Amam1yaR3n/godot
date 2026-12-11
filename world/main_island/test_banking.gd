extends "res://world/main_island/test_city_bank.gd"

const Service := preload("res://ui/banking/bank_service.gd")
const Registry := preload("res://vehicles/vehicle_registry.gd")
var path := "user://test_banking_%s.cfg" % OS.get_process_id()


func capture(key: String) -> void:
	if not "--capture" in OS.get_cmdline_user_args():
		return
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	check(image.get_size() == Vector2i(2304, 1280), "Native window size")
	check(image.save_png("res://ui/banking/art/" + key + ".png") == OK, "Capture " + key)


func service_at(bank: BANK, point: Vector2, label: String) -> Service:
	bank.visitor.position = point
	await frames(2)
	check(bank._context_label() == label, label)
	var key := InputEventAction.new()
	key.action = &"interact_vehicle"
	key.pressed = true
	root.push_input(key, true)
	for child in bank.get_children():
		if child is Service:
			check(paused, "Pause during service")
			return child
	check(false, "Open bank service via interaction")
	return null


func enter_amount(service: Service, value: String) -> void:
	# Programmatic edits in LineEdit do not emit the native user-edit signal.
	service._entry.text = ""
	service._entry.text_changed.emit("")
	service._entry.text = value
	service._entry.text_changed.emit(value)



func street_service(point: Vector2, teller: bool) -> void:
	game.player.global_position = point
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	for i in 400:
		await physics_frame
		if game._street_bank_point():
			break
	if not check(game._street_bank_point() != null, "Street service at %s" % point):
		return
	game._update_interaction_hint(null)
	check(game.interaction_text == ("与柜员交谈" if teller else "使用 ATM"), "Street prompt")
	game._touch_action(&"interact_vehicle")
	for child in game.get_children():
		if child is Service:
			check(child.teller == teller and paused, "Open correct street service")
			child._back()
			await frames(2)
			return
	check(false, "Open street service through interaction")


func _run() -> void:
	var legacy := ConfigFile.new()
	legacy.set_value("estate", "balance", 901)
	legacy.save(path)
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = path
	game.arsenal.ammo_upgrade_path = ""
	root.add_child(game)
	current_scene = game
	var wallet := game.arsenal.wallet
	check(wallet.balance == 901 and wallet.bank_balance == 0, "Migrate old save")
	while game._leaving_hospital:
		await physics_frame
	await frames(3)
	tap(game.touch._move_center())
	var bank := await enter_bank(STREET_WEST, &"WestEntrance")
	if not bank:
		quit(1)
		return
	var service := await service_at(bank, Vector2(956, 255), "使用 ATM")
	if not service:
		quit(1)
		return
	await capture("atm")
	tap(service._controls.buttons[1].get_global_rect().get_center())
	check(service._amount_page, "Touch deposit")
	for invalid in ["-10", "1.5", "1a", "9223372036854775808", "１２"]:
		enter_amount(service, invalid)
		check(service._entry.text.is_empty() and service._confirm.disabled, "Reject " + invalid)
	enter_amount(service, "999")
	service._submit()
	check(service._amount_page and wallet.balance == 901, "Reject deposit above cash")
	check(service._message.text != service._prompt and service._entry.has_focus(), "Failed transfer keeps its reason and input focus")
	enter_amount(service, "")
	for digit in "600":
		var key := InputEventKey.new()
		key.keycode = digit.unicode_at(0) as Key
		key.unicode = digit.unicode_at(0)
		key.pressed = true
		root.push_input(key, true)
		key.pressed = false
		root.push_input(key, true)
	await process_frame
	check(service._entry.text == "600" and not service._confirm.disabled, "Physical numeric keyboard")
	await capture("amount")
	service._submit()
	service._submit()
	check(service._message.text.contains("600") and service._balance.text.contains("600"), "ATM receipt and new balance agree")
	check(wallet.balance == 301 and wallet.bank_balance == 600, "One deposit")
	service._back()
	await frames(2)
	service = await service_at(bank, Vector2(461, 305), "与柜员交谈")
	if not service:
		quit(1)
		return
	await capture("teller")
	tap(service._controls.buttons[2].get_global_rect().get_center())
	enter_amount(service, "601")
	service._submit()
	check(service._amount_page and wallet.bank_balance == 600, "Reject excess withdrawal")
	enter_amount(service, "50")
	service._entry.text_submitted.emit("50")
	check(wallet.balance == 351 and wallet.bank_balance == 550, "Withdrawal via teller")
	service._back()
	await frames(2)
	game._show_street()
	await frames(3)
	game._open_phone()
	var apps = game.get_node("PlayerPhone").apps
	apps.open_app(apps.BUCKME)
	await frames(42)
	check(apps.active == apps.BUCKME and apps.app_at(Vector2(65, 125)) == -1, "BuckMe card is read-only")
	await capture("buckme")
	game.get_node("PlayerPhone")._animate(true)
	await frames(32)
	check(not wallet.can_afford(700) and not wallet.spend(700) and wallet.balance == 351 and wallet.bank_balance == 550, "Refuse split tender")
	check(wallet.spend(100) and wallet.balance == 251 and wallet.bank_balance == 550, "Prefer cash when both cover purchase")
	check(wallet.spend(300) and wallet.balance == 251 and wallet.bank_balance == 250, "Charge full price to account")
	game._revive_at_hospital()
	check(wallet.balance == 125 and wallet.bank_balance == 250, "Lose half cash on death")
	var saved := ConfigFile.new()
	saved.load(path)
	check(saved.get_value("estate","balance") == 125 and saved.get_value("estate","bank_balance") == 250, "Save both balances")
	await street_service(STREET_WEST + Vector2(181, 6), false)
	for local_bank: Vector2 in [Vector2(473,-1102), Vector2(-9976,11277), Vector2(8905,-6945)]:
		await street_service(local_bank + Vector2(42, 34), false)
		var window_x := -95 if local_bank.x == 473 else -122
		await street_service(local_bank + Vector2(window_x, -7), true)
	await street_service(Vector2(-1721,3769), false)
	var exchange := await enter_bank(Vector2(-1869,3820), &"LobbyEntrance")
	if exchange:
		for point: Vector2 in [Vector2(585,269), Vector2(126,152)]:
			var label := "使用 ATM" if point.x > 500 else "与柜员交谈"
			service = await service_at(exchange, point, label)
			if service:
				service._back()
				await frames(2)
		game._show_street()
		await frames(2)
	var amount := game.vehicle_registry.next_garage_price()
	wallet.collect(amount)
	check(wallet.transfer(amount, true).is_empty(), "Fund property purchase")
	check(game.vehicle_registry.buy_garage(game.vehicle_registry.Garages.LISTINGS.keys()[0]) and wallet.balance == 125 and wallet.bank_balance == 250, "Property purchase wholly from bank")
	var fresh := Registry.new()
	var account := Service.Wallet.new()
	fresh.save_path = path
	fresh.load_wallet(account)
	check(account.balance == 125 and account.bank_balance == 250, "Reload both funds after purchase")
	account.persist_transfer = func(_cash: int, _bank: int): return false
	check(not account.transfer(50, false).is_empty() and account.balance == 125 and account.bank_balance == 250, "Failed persistence leaves funds intact")
	fresh.free()
	account.free()
	game.queue_free()
	await process_frame
	await process_frame
	DirAccess.remove_absolute(path)
	if not failed:
		print("Banking integration passed")
	quit(int(failed))
