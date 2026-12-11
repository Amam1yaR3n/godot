extends "res://world/main_island/test_jewelry_shops.gd"
## Run with -s res://world/main_island/test_treasure_displays.gd.
## Add -- --capture at 2304x1280 to refresh each featured cabinet's reference frame.


func inspect_item(door, item: String, piece: Dictionary) -> void:
	var ledger = game.stolen_goods
	var record: Dictionary = ledger.visit(door.global_position, 240)
	record.rare_item = item
	game._show_shop(door)
	await frames(3)
	var shop := game._shop as Jewelry
	var fixture := shop._treasure_case
	if not check(fixture != null and fixture.name == piece.case, item + " cabinet"):
		return
	var jewel := shop._treasure_display
	check(jewel.texture.resource_path.ends_with("/"+item+".png"), item + " texture")
	check(jewel.scale == Vector2.ONE / 3.0, item + " native display density")
	var front := fixture.get_node_or_null("FrontFittings") as Sprite2D
	if not check(front != null and jewel.get_parent() == fixture, item + " fitted display"):
		return
	check(front.texture == fixture.texture and front.frame == 1 and front.offset == fixture.offset,
			item + " front registered to the cabinet")
	check(jewel.get_index() < front.get_index() and jewel.z_index == 0 and front.z_index == 0,
			item + " jewelry behind fittings on the cabinet sorting foot")
	var pane := fixture.get_node_or_null("Glass") as Sprite2D
	if pane:
		check(front.get_index() < pane.get_index(), item + " glass covers fittings")
	await shot("res://buildings/jewelry/art/treasures/"+item+"_in_game.png")
	game._show_street()
	await frames(2)
	game._show_shop(door)
	shop = game._shop as Jewelry
	fixture = shop._treasure_case
	if not check(fixture != null and shop._treasure_id == item, item + " survives re-entry"):
		return
	shop.visitor.position = fixture.position + Vector2(0,12)
	await smash_if_glazed(shop, fixture)
	check(shop._context_label().contains(piece.name), item + " pickup label")
	var wallet = game.player.get_node("Wallet")
	var before: int = wallet.balance
	shop._touch_action(&"interact_vehicle")
	check(shop._rare_pickup_sound.playing and not shop._common_pickup_sound.playing, item + " rare pickup cue")
	check(ledger.value() == piece.price and fixture.frame == 2 and ledger.bag[piece.name].quantity == 1, item + " unique collection")
	check(not shop._treasure_display.visible and not fixture.get_node("FrontFittings").visible,
			item + " taken cabinet shows only empty fittings")
	var hud = game.get_node("HUD/JewelryValue")
	check(hud.rare.is_visible_in_tree() and hud.rare.get_node("Name").text == piece.name
			and hud.rare.get_node("Icon").texture == shop._treasure_display.texture, item + " shows its name and original icon")
	check(not hud.amount.is_visible_in_tree() and wallet.balance == before, item + " kept separate from common jewelry and cash")
	game._show_street()
	await frames(2)
	game._show_shop(door)
	shop = game._shop as Jewelry
	check(shop._treasure_case == null and shop.stock[piece.case] == 2, item + " stays taken")
	game._show_street()
	await frames(2)
	check(not ledger.sell(wallet, 1) and ledger.sell(wallet, 0) and wallet.balance == before + piece.price, item + " sale")
	game.get_node("Wanted")._clear()
	ledger.advance(record.refill + 1, Vector2.INF)
	check(not ledger.shops.has(door.global_position), item + " restock")


func _run() -> void:
	capture = "--capture" in OS.get_cmdline_user_args()
	game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	var count := 0
	for folder: String in SITES:
		var door = await approach(SITES[folder][0])
		if not check(door != null, folder+" door"):break
		var shop_type: String = door.interior_scene.get_file().get_basename()
		for item: String in Jewelry.Treasures.PIECES:
			var piece: Dictionary = Jewelry.Treasures.PIECES[item]
			if piece.shop != shop_type:continue
			await inspect_item(door, item, piece)
			count += 1
			if failed:break
		if failed:break
	check(count == Jewelry.Treasures.PIECES.size(), "Every treasure has a reachable store")
	game.queue_free()
	await process_frame
	print("Treasure display and settlement checks: ", count, ", passed: ", not failed)
	quit(1 if failed else 0)
