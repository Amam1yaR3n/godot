extends SceneTree
## Walk from the default spawn to the bakery, through the shop, and back out.
const Game := preload("res://world/main_island/island_game.gd")
var game: Game
var failed := false


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, message: String) -> bool:
	if not ok:
		push_error(message)
		failed = true
	return ok


func walk_to(actor: CharacterRig, target: Vector2) -> void:
	game.touch.move_finger = 0
	for frame in 300:
		if actor.global_position.distance_to(target) < 1.8:
			break
		game.touch.movement = actor.global_position.direction_to(target) * 0.85
		await physics_frame
	game.touch.movement = Vector2.ZERO
	game.touch.move_finger = -1
	check(actor.global_position.distance_to(target) < 2, "Reach %s from the aisle. Ended at %s" % [target, actor.global_position])


func cross(direction: Vector2, entering: bool) -> void:
	game.touch.move_finger = 0
	game.touch.movement = direction * 0.85
	var switched := false
	for frame in 120:
		await physics_frame
		if (game._shop != null) == entering:
			if not switched:
				var black := game.get_node_or_null("DoorFade/Black") as ColorRect
				check(black != null and black.color.a == 1.0, "Switch locations under full black")
				switched = true
			if not paused:
				break
	game.touch.movement = Vector2.ZERO
	game.touch.move_finger = -1
	check(switched and not paused, "Finish the doorway fade and restore control")


func visit() -> void:
	var door: StorefrontDoor
	for tick in 180:
		await physics_frame
		for candidate: StorefrontDoor in get_nodes_in_group(&"storefront_doors"):
			if candidate.get_parent().name == &"CubanBakery1":
				door = candidate
				break
		if door:
			break
	if not check(door != null, "Stream the Market Cross bakery at spawn"):
		return
	# Approach along the eastern pavement, clear of the street furniture under the window.
	await walk_to(game.player, door.global_position + Vector2(28, 48))
	await walk_to(game.player, door.global_position + Vector2(25, 16))
	await walk_to(game.player, door.to_global(door.approach) + Vector2(0, 4))
	if not check(game._store_door() == door, "Target the bakery from its pavement"):
		return
	var key := InputEventAction.new()
	key.action = &"interact_vehicle"
	key.pressed = true
	if not door.opened:
		game._unhandled_input(key)
	for tick in 30:
		await physics_frame
	if not check(door.opened and game._shop == null, "Open the door before walking inside"):
		return
	await cross(Vector2.UP, true)
	if not check(game._shop != null, "Cross the bakery threshold"):
		return
	var store := game._shop as Game.BakeryInterior
	check(store.scene_file_path.ends_with("/LaMigaInterior.tscn"), "Load LA MIGA at Market Cross")
	check(store.get_node("Room/Checkout/Top/CashRegister").is_visible_in_tree(), "Register is on the checkout")
	check(store.vitals == game.vitals, "Share the street player's vitals")
	await walk_to(store.visitor, Vector2(314, 120))
	await walk_to(store.visitor, Vector2(244, 158))
	await walk_to(store.visitor, Vector2(193, 155))
	check(store.visitor.test_move(store.visitor.global_transform, Vector2(0,-15)), "Checkout blocks feet")
	root.push_input(key, true)
	if not check(store.menu.visible, "Open the bakery order at the counter"):
		return
	var sample := store.menu.stock[0]
	var balance := store.wallet.balance
	store.menu.ordered.emit(sample)
	var bought := store.held_item
	if not check(bought != null, "Receive the purchase in hand"):
		return
	for tick in 90:
		await physics_frame
	check(store.held_item == bought and not bought.consuming, "Food stays in hand until used")
	check(bought.held_sprite.get_parent() == store.visitor.grip(CharacterRig.Hand.RIGHT), "Show food on the visitor")
	store.menu.ordered.emit(sample)
	check(not store._open_menu() and store.wallet.balance == balance - sample.price, "Occupied hand blocks repeat orders and charges")
	await walk_to(store.visitor, Vector2(226, 175))
	if "--capture" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var shot := root.get_texture().get_image()
		check(shot.get_size() == Vector2i(2304,1280), "Capture native window")
		check(shot.save_png("res://buildings/cuban_bakery/interior/art/interior_in_game.png") == OK, "Save shop frame")
	await walk_to(store.visitor, Vector2(316, 190))
	await cross(Vector2(1,1).normalized(), false)
	check(game._shop == null and game.can_process(), "Exit through the chamfered doorway")
	check(game.player.global_position.distance_to(door.global_position) < 23, "Return to original entrance")
	if not check(game._held_item == bought and bought.held_sprite.get_parent() == game.player.grip(CharacterRig.Hand.RIGHT), "Carry the same purchase onto the street"):
		return
	await cross(Vector2.UP, true)
	store = game._shop as Game.BakeryInterior
	if not check(store != null and store.held_item == bought, "Carry food back inside"):
		return
	store.visitor.position = Vector2(193, 155)
	check(not store._open_menu(), "Re-entering the bakery does not free the hand")
	root.push_input(key, true)
	check(bought.consuming, "Use input starts eating")
	for tick in 65:
		await physics_frame
	check(store.held_item == null and store._open_menu(), "Order again after finishing the food")



func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	await visit()
	game.queue_free()
	await process_frame
	await process_frame
	if not failed:
		print("LA MIGA street, counter, and diagonal exit passed")
	quit(int(failed))
