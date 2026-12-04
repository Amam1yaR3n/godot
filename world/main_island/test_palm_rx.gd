extends SceneTree
## Run with --fixed-fps 60. Add -- --capture on a 2304 x 1280 rendered window.
const Game := preload("res://world/main_island/island_game.gd")
const ART := "res://buildings/palm_rx/interior/art/"
var game: Game
var failed := false


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, message: String) -> bool:
	if not ok:
		failed = true
		push_error(message)
	return ok


func frames(count: int) -> void:
	for frame in count:
		await physics_frame


func action(name: StringName) -> void:
	var tap := InputEventAction.new()
	tap.action = name
	tap.pressed = true
	root.push_input(tap, true)


func tap_button(button: Button) -> void:
	var finger := InputEventScreenTouch.new()
	finger.index = 0
	finger.position = button.get_global_rect().get_center()
	finger.pressed = true
	root.push_input(finger, true)
	finger.pressed = false
	root.push_input(finger, true)


func walk(actor: CharacterRig, target: Vector2) -> void:
	game.touch.move_finger = 0
	for tick in 240:
		if actor.position.distance_to(target) <= 2:
			break
		game.touch.movement = actor.position.direction_to(target) * 0.8
		await physics_frame
	game.touch.movement = Vector2.ZERO
	game.touch.move_finger = -1
	check(actor.position.distance_to(target) <= 2, "Reach " + str(target))


func cross_threshold(direction: Vector2, entering: bool) -> void:
	game.touch.move_finger = 0
	game.touch.movement = direction * 0.8
	for tick in 150:
		await physics_frame
		if (game._shop != null) == entering and not paused:
			break
	game.touch.movement = Vector2.ZERO
	game.touch.move_finger = -1
	check((game._shop != null) == entering and not paused, "Finish the doorway transition")


func capture(filename: String) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		check(image.get_size() == Vector2i(2304,1280), "Native game window")
		check(image.save_png(ART + filename) == OK, "Save " + filename)


func visit() -> void:
	game.player.position = Vector2(-10215, 8544)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(80)
	var door: StorefrontDoor
	for candidate: StorefrontDoor in get_nodes_in_group("enterable_doors"):
		if candidate.name == &"PharmacyEntrance":
			door = candidate
			break
	if not check(door != null, "Stream the Palm RX street entrance"):
		return
	await walk(game.player, door.to_global(door.approach + Vector2(0, 8)))
	if not door.opened:
		action(&"interact_vehicle")
	await frames(24)
	await cross_threshold(Vector2.UP, true)
	var shop := game._shop as Game.FoodCounter
	if not check(shop != null, "Enter the pharmacy"):
		return
	await capture("interior_in_game.png")
	await walk(shop.visitor, Vector2(170, 203))
	await walk(shop.visitor, Vector2(120, 203))
	check(shop.visitor.test_move(shop.visitor.global_transform, Vector2(0, -22)), "Shelf stops the player at its base")
	await walk(shop.visitor, Vector2(61, 203))
	await walk(shop.visitor, Vector2(61, 146))
	await walk(shop.visitor, Vector2(169, 146))
	await walk(shop.visitor, Vector2(169, 202))
	await walk(shop.visitor, Vector2(286, 201))
	await walk(shop.visitor, Vector2(241,158))
	action(&"interact_vehicle")
	if not check(shop.menu.visible and shop.menu.stock.size() == 2, "Two medicines at the register"):
		return
	await frames(14)
	await capture("counter_in_game.png")
	var tablet := shop.menu.choices.get_child(0) as Button
	var pen := shop.menu.choices.get_child(1) as Button
	check(tablet.text == "治疗药" and pen.text == "肾上腺素急救笔", "Named medicine choices")
	var initial := shop.wallet.balance
	shop.wallet.spend(initial - 13)
	tablet.pressed.emit()
	check(shop.wallet.balance == 13 and shop.held_item == null and shop.menu.visible, "Insufficient cash keeps stock and balance intact")
	shop.wallet.collect(initial - 13)
	tap_button(pen)
	pen.pressed.emit()
	if not check(shop.held_item != null and shop.wallet.balance == initial - 45, "One paid injector"):
		return
	var injector: WeakRef = weakref(shop.held_item)
	game.vitals.stamina = 0
	game.vitals.exhausted = true
	action(&"interact_vehicle")
	for tick in 65:
		if not shop.held_item:
			break
		action(&"interact_vehicle")
		await physics_frame
	check(shop.held_item == null and not game.vitals.exhausted, "A single completed injection clears exhaustion")
	check(game.vitals.stamina >= 50 and game.vitals.stamina < 70, "Only one 50-point stamina boost")
	await frames(2)
	check(injector.get_ref() == null, "Spent injector is gone")
	action(&"interact_vehicle")
	tablet.pressed.emit()
	if not check(shop.held_item != null and shop.wallet.balance == initial - 59, "Buy one tablet"):
		return
	var dose: WeakRef = weakref(shop.held_item)
	game.vitals.take_damage(70)
	var before := game.vitals.health
	await walk(shop.visitor, Vector2(286,193))
	action(&"interact_vehicle")
	await frames(8)
	action(&"discard_item")
	check(shop.held_item == null and game.vitals.health == before, "Dropping a partly used dose grants no health")
	action(&"interact_vehicle")
	check(shop.held_item == dose.get_ref(), "Recover the same paid dose")
	await cross_threshold(Vector2.DOWN, false)
	if not check(game._shop == null and game._held_item == dose.get_ref(), "Carry the unused dose outside"):
		return
	await walk(game.player, door.global_position + Vector2(0,37))
	action(&"interact_vehicle")
	await frames(65)
	check(game._held_item == null and dose.get_ref() == null, "One use consumes the tablet on the street")
	check(game.vitals.health > before and game.vitals.health < before+35, "Treatment progresses over time")
	action(&"interact_vehicle")
	await frames(330)
	check(absf(game.vitals.health - before - 35) < 0.01, "Exactly one 35-point treatment")


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	await visit()
	game.queue_free()
	await process_frame
	# Allow the audio mixer to release the street ambience after the scene is freed.
	await frames(60)
	if not failed:
		print("Palm RX entrance, checkout, carry-out and single-dose effects passed")
	quit(int(failed))
