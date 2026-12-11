extends "res://world/main_island/test_city_bank.gd"

const Exchange := preload("res://buildings/bay_exchange/interior/exchange_interior.gd")
const FRONT := Vector2(-1869, 3820)
const ART := "res://buildings/bay_exchange/interior/art/"


func capture(key: String) -> void:
	if not "--capture" in OS.get_cmdline_user_args():
		return
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	check(frame.get_size() == Vector2i(2304,1280), "Capture uses the target window")
	check(frame.save_png(ART + key + "_in_game.png") == OK, "Save " + key)


func detail(strip: Image, index: int, anchor: Node2D, area: Rect2i) -> void:
	if not strip:
		return
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	check(frame.get_size() == Vector2i(2304,1280), "Native detail capture")
	area.position += Vector2i(root.get_final_transform() * anchor.get_global_transform_with_canvas().origin)
	strip.blit_rect(frame, area, Vector2i(index * area.size.x, 0))


func check_safe(bank: Exchange) -> void:
	var art: Sprite2D = bank.get_node("Room/Safe1")
	var strip: Image
	if "--capture" in OS.get_cmdline_user_args():
		strip = Image.create_empty(3*180,156,false,Image.FORMAT_RGBA8)
	var area := Rect2i(-80,-137,180,156)
	bank.visitor.position = Vector2(461,82)
	await frames(2)
	bank.visitor.position = Vector2(491,90)
	await detail(strip,0,art,area)
	bank.visitor.position = Vector2(461,82)
	game.arsenal.wallet.collect(500)
	check(game.arsenal.buy_explosive(Game.Arsenal.STICKY), "Buy an in-game charge")
	check(bank.robbery.action(&"equip_sticky"), "Select charge")
	game._touch_fire()
	check(bank.safes.planted != null, "Place charge")
	bank.visitor.position = Vector2(375,168)
	game._touch_fire()
	check(art.frame == 1, "Opened safe displays contents")
	bank.visitor.position = Vector2(491,90)
	await frames(80)
	await detail(strip,1,art,area)
	bank.visitor.position = Vector2(461,82)
	var balance := game.arsenal.wallet.balance
	var stock: int = bank.visit.safe_cash.get(&"Safe1",0)
	for i in 10:
		if art.frame != 1:
			break
		check(bank._interact(), "Collect a safe installment")
	check(stock > 0 and art.frame == 2 and game.arsenal.wallet.balance == balance + stock, "Empty safe and exact payout")
	bank.visitor.position = Vector2(491,90)
	await frames(12)
	await detail(strip,2,art,area)
	if strip:
		strip.save_png(ART + "safe_states_in_game.png")


func _run() -> void:
	var wallet_path := "user://test_bay_exchange_%d_%d.cfg" % [OS.get_process_id(), Time.get_ticks_usec()]
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = wallet_path
	game.arsenal.ammo_upgrade_path = ""
	game.get_node("Pedestrians").population_seed = 130
	root.add_child(game)
	current_scene = game
	await frames(3)
	tap(game.touch._move_center())
	var bank := await enter_bank(FRONT, &"LobbyEntrance") as Exchange
	if not bank:
		quit(1)
		return
	check(bank.robbery.guards.size() == 2, "Two resident exchange guards")
	for guard in bank.robbery.guards:
		check(guard.firearm.loadout.gun in [game.REVOLVER, game.UZI, game.SHOTGUN, game.CARBINE] and guard.combat.armor.MODELS[guard.combat.armor.equipped].id == "d24", "Exchange guard equipment")
	var actor := bank.visitor
	await capture("entrance")
	segment(actor,Vector2(304,212))
	await frames(30)
	await capture("lobby")
	# Approach the wall beacon from the public aisle between the desk and the ATM.
	segment(actor,Vector2(410,239))
	segment(actor,Vector2(473,239))
	check(bank.robbery.lamp_in_reach() and bank._context_label() == "破坏警报器", "Public wall alarm has a clear approach")
	segment(actor,Vector2(410,239))
	segment(actor,Vector2(304,212))
	# Leave the queue clear while two customers finish service and walk out.
	for tick in 2100:
		if bank.queue.is_empty():
			break
		await physics_frame
	check(bank.queue.is_empty(), "Both queued customers reach the window and leave")
	segment(actor,Vector2(375,168))
	segment(actor,Vector2(492,168))
	segment(actor,Vector2(492,80))
	segment(actor,Vector2(461,79))
	check(bank.safes.footprints.size() == 1, "Counting room has a separate safe")
	for point: Vector2 in [Vector2(492,80),Vector2(492,168),Vector2(576,168),Vector2(576,151)]:
		segment(actor,point)
	check(actor.test_move(actor.global_transform, Vector2(0,-60)), "Closed vault blocks entry")
	check(bank._context_label() == "开启金库", "Vault interaction at threshold")
	var door_strip: Image
	if "--capture" in OS.get_cmdline_user_args():
		door_strip = Image.create_empty(3*260,344,false,Image.FORMAT_RGBA8)
	var door_art: Sprite2D = bank.get_node("Room/VaultLeaf")
	var door_area := Rect2i(-130,-236,260,344)
	await frames(2)
	await detail(door_strip,0,door_art,door_area)
	tap(game.touch._context_center())
	await frames(18)
	check(bank.vault_progress > 0 and bank.vault_progress < 1, "Vault opens in stages")
	await detail(door_strip,1,door_art,door_area)
	await frames(25)
	await detail(door_strip,2,door_art,door_area)
	if door_strip:
		door_strip.save_png(ART + "vault_door_states_in_game.png")
	segment(actor,Vector2(576,82))
	segment(actor,Vector2(547,56))
	var balance := game.arsenal.wallet.balance
	check(bank._interact() and game.arsenal.wallet.balance == balance + bank.BUNDLE_VALUE, "Collect one visible cash bundle")
	var wanted = game.get_node("Wanted")
	check(wanted.level == 3, "Taking Exchange vault cash with a working alarm reports three stars")
	check(not bank.get_node("Room/WestRack/Notes3").visible, "Collected bundle removed from the shelf")
	await frames(5)
	await capture("vault")
	for point: Vector2 in [Vector2(576,82),Vector2(576,153),Vector2(374,168),Vector2(304,305)]:
		segment(actor,point)
	await walk(Vector2.DOWN,50)
	await finish_crossing()
	check(not game._shop and game.player.global_position.distance_to(FRONT) < 10, "Return to the same branch")
	check(game._store_door().closed_for_recovery, "Exchange closes after cash is taken")
	game._clock._process(game._clock.day_seconds * 2 + 0.1)
	bank = await enter_bank(FRONT, &"LobbyEntrance") as Exchange
	if bank:
		check(bank.visit.rack_bundles.is_empty(), "Shelf inventory restored when the Exchange reopens")
		check(not bank.vault_open, "Vault closes between visits")
		await check_safe(bank)
		var door := game._shop_door
		game._show_street()
		wanted._clear()
		game._clock._process(game._clock.day_seconds * 2 + 0.1)
		game._show_shop(door)
		bank = game._shop
		bank.robbery.disable_lamp()
		bank.visitor.position = Vector2(547, 56)
		check(bank._interact() and wanted.level == 0, "Taking Exchange cash with a disabled alarm starts a delayed report")
		wanted._advance_crimes(wanted.CAMERA_ALARM_WINDOW + 0.01)
		check(wanted.level == 3, "The delayed Exchange report also carries three stars")
	game.queue_free()
	await process_frame
	if FileAccess.file_exists(wallet_path):
		DirAccess.remove_absolute(wallet_path)
	if not failed:
		print("Bay Exchange street entry, walking route, vault, cash and return passed")
	quit(int(failed))
