extends "res://world/main_island/test_city_bank.gd"

const Guns := Game.Arsenal
const ART := "res://buildings/city_bank/interior/art/"
var bank: BANK
var strip: Image


func capture_safe(column: int) -> void:
	if not strip:
		return
	bank._frame_room()
	await process_frame
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	check(frame.get_size() == Vector2i(2304,1280), "Capture at native game resolution")
	var safe: Sprite2D = bank.get_node("Room/Safe6")
	var feet := Vector2i(root.get_final_transform() * safe.get_global_transform_with_canvas().origin)
	strip.blit_rect(frame, Rect2i(feet - Vector2i(100,151), Vector2i(200,174)), Vector2i(column * 200,0))


func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = "/tmp/bank_safe_%d.cfg" % OS.get_process_id()
	game.arsenal.ammo_upgrade_path = ""
	root.add_child(game)
	current_scene = game
	await frames(3)
	bank = await enter_bank(STREET_WEST, &"WestEntrance")
	if not bank:
		quit(1)
		return
	var other_door = game._shop_door.get_parent().get_node("EastEntrance")
	strip = Image.create_empty(600,174,false,Image.FORMAT_RGBA8) if "--capture" in OS.get_cmdline_user_args() else null
	game.arsenal.wallet.collect(500)
	check(game.arsenal.buy_explosive(Guns.STICKY) and game.arsenal.buy_explosive(Guns.GRENADE), "Both explosives use the shared inventory")
	bank.visitor.position = Vector2(1033,65)
	check(bank.safes.cash_in_reach() == null, "A locked safe cannot pay")
	await capture_safe(0)
	check(bank.robbery.action(&"equip_sticky"), "Equip sticky inside bank")
	game._touch_fire()
	check(bank.safes.planted != null and game.arsenal.charges[Guns.STICKY] == 0, "Placing a sticky consumes exactly one")
	check(game.get_node("Wanted").level == 4, "Live alarm reports planting immediately")
	bank.visitor.position = bank.exit_point
	check(bank.safes.planted != null and game._sticky_armed(), "Remote charge remains armed after moving away")
	game._touch_fire()
	var cash := int(bank.visit.safe_cash.get(&"Safe6", 0))
	check(cash == game.bank_delivery.funds.safe_value(bank.delivery_vault.address) and bank.get_node("Room/Safe6").frame == 1, "Detonation reveals the safe's contents")
	check(bank.get_node("Room/Safe1").frame == 0, "A distant safe stays locked")
	check(not bank._interact(), "Cash cannot be collected from the entrance")
	bank.visitor.position = Vector2(1033,65)
	await frames(50)
	await capture_safe(1)
	var divisor := bank.safes.CASH_SHARE_DIVISOR
	for sample: Vector2i in [Vector2i(2000,2), Vector2i(5000,3), Vector2i(8000,4)]:
		var left := sample.x
		for press in sample.y:
			check(left > 0, "Safe still contains cash before the last press")
			left -= BANK.cash_per_tap(left, divisor)
		check(left == 0, "Safe with %d clears in %d presses" % [sample.x, sample.y])
	var balance: int = game.arsenal.wallet.balance
	var cash_hud = game.get_node("HUD/Cash/Icon/Change")
	check(bank._context_label() == "连点搜刮", "Safe offers repeated looting")
	finger(game.touch._context_center(), true)
	await frames(8)
	finger(game.touch._context_center(), false)
	check(game.arsenal.wallet.balance == balance + BANK.cash_per_tap(cash, divisor), "Holding touch takes a single bundle")
	bank.visitor.position = bank.exit_point
	var remaining := cash - BANK.cash_per_tap(cash, divisor)
	check(bank.visit.safe_cash[&"Safe6"] == remaining and bank.get_node("Room/Safe6").frame == 1,
			"Partial safe retains remaining funds")
	check(not bank._interact(), "Walking away interrupts collection")
	bank.visitor.position = Vector2(1033,65)
	var key := InputEventKey.new()
	key.physical_keycode = KEY_E
	while remaining > 0:
		key.pressed = true
		root.push_input(key, true)
		key.echo = true
		root.push_input(key, true)
		key.echo = false
		key.pressed = false
		root.push_input(key, true)
		remaining -= BANK.cash_per_tap(remaining, divisor)
		check(cash_hud.total == balance + cash - remaining, "Cash HUD advances to the new balance on every tap")
		check(bank.visit.safe_cash[&"Safe6"] == remaining and game.arsenal.wallet.balance == balance + cash - remaining,
				"One keypress pays one installment including the final remainder")
	check(not bank._interact() and bank.get_node("Room/Safe6").frame == 2, "Empty safe stops paying")
	await capture_safe(2)
	if strip:
		strip.save_png(ART + "safe_cash_in_game.png")
	bank.visitor.position = Vector2(653,95)
	check(bank.robbery.action(&"equip_grenade"), "Equip grenade inside bank")
	game.touch.aim_direction = Vector2.UP
	game.touch._press(5, game.touch._fire_center())
	check(game.touch._grenade_held, "Bank grenade shows cancel")
	game.touch._press(6, game.touch._cancel_center())
	game.touch._release(6, game.touch._cancel_center(), false)
	game.touch._release(5, game.touch._fire_center(), false)
	check(not bank.safes.held and bank.safes.grenades.is_empty() and game.arsenal.charges[Guns.GRENADE] == 1, "Canceled bank grenade is refunded and removed from visit state")
	game.touch.fire_pressed.emit()
	check(bank.safes.held != null and game.arsenal.charges[Guns.GRENADE] == 0, "Fire primes the grenade once")
	await frames(4)
	var release := InputEventMouseButton.new()
	release.button_index = MOUSE_BUTTON_RIGHT
	release.position = bank.visitor.get_canvas_transform() * Vector2(653,52)
	bank._unhandled_input(release)
	game.touch.aim_direction = Vector2.ZERO
	check(not bank.safes.held and bank.safes.grenades.size() == 1, "Release starts the actual indoor throw")
	bank.visitor.position = bank.exit_point
	# Wait in the enclosed office while the fuse runs.
	bank.visitor.position = Vector2(70, 62)
	await frames(190)
	check(bank.safes.grenades.is_empty() and bank.get_node("Room/Safe1").frame == 1, "Grenade resumes and opens nearby safe at end of fuse")
	check(bank.get_node("Room/Safe6").frame == 2 and bank.visit.safe_cash[&"Safe6"] == 0, "Empty safe stays empty during the robbery")
	check(bank.get_node("Room/Safe3").frame == 0 and bank.get_node("Room/LockedVaultDoor").frame == 0, "Unreached safes and vault door stay shut")
	game._show_street()
	game._show_shop(other_door)
	check(game._shop == null, "Other entrance closes after robbery")
	game.queue_free()
	await process_frame
	var mixer_deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < mixer_deadline:
		OS.delay_msec(10)
		await process_frame
	if not failed:
		print("Bank safes: sticky and thrown grenade, range, shared inventory, alarm, cash per tap and reentry passed")
	quit(int(failed))
