extends "res://world/main_island/test_sunmart_interior.gd"
## Reuse the street touch gestures and fade checks from the interior integration test.

const BANK := preload("res://buildings/city_bank/interior/bank_interior.gd")
const STREET_WEST := Vector2(-1836, 4716)
const STREET_EAST := Vector2(-1764, 4716)


func enter_bank(at: Vector2, name_at_street: StringName) -> BANK:
	while game._leaving_hospital:
		await physics_frame
	game.player.global_position = at
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	for i in 400:
		await physics_frame
		if game._store_door():
			break
	var door := game._store_door()
	if not check(door != null and door.name == name_at_street, "Reach " + name_at_street):
		return null
	await frames(2)
	if not door.opened:
		tap(game.touch._context_center())
	await frames(28)
	await walk(Vector2.UP, 12)
	await finish_crossing()
	var bank := game._shop as BANK
	if check(bank != null, "Enter City Bank from the street"):
		check(bank.entrance_name == name_at_street, "Select the matching inside threshold")
	return bank


func segment(actor: CharacterRig, end: Vector2) -> void:
	# Test the whole path swept by the actual character's feet.
	var hit := actor.move_and_collide(end - actor.position)
	check(hit == null and actor.position.distance_to(end) < 0.1,
		"Clear walking segment to %s, stopped at %s" % [end, actor.position])


func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.get_node("Pedestrians").population_seed = 130
	root.add_child(game)
	current_scene = game
	await frames(3)
	tap(game.touch._move_center())
	var bank := await enter_bank(STREET_WEST, &"WestEntrance")
	if not bank:
		quit(1)
		return
	var actor := bank.visitor
	check(absf(actor.position.x - bank.WEST.x) < 1, "West entrance spawn")
	for point: Vector2 in [Vector2(432,440),Vector2(432,313),Vector2(990,313),
			Vector2(990,254),Vector2(900,254),Vector2(900,192),Vector2(448,192)]:
		segment(actor, point)
	await frames(2)
	check(bank._context_label().is_empty(), "Vault door offers no interaction")
	var key := InputEventKey.new()
	key.physical_keycode = KEY_E
	key.pressed = true
	root.push_input(key, true)
	key.pressed = false
	root.push_input(key, true)
	tap(game.touch._context_center())
	await walk(Vector2.UP, 70)
	check(actor.position.y > 163 and actor.position.y < 170, "Keyboard and touch leave the vault sealed")
	for x: int in [354, 360, 448, 536, 542]:
		var pose := actor.global_transform
		pose.origin = Vector2(x,196)
		check(actor.test_move(pose, Vector2(0,-90)), "Solid across vault doorway at x=%d" % x)
		pose.origin.y = 115
		check(actor.test_move(pose, Vector2(0,90)), "Vault is also sealed from inside")
	segment(actor, Vector2(448,193))
	for point: Vector2 in [Vector2(155,193),Vector2(155,130),Vector2(145,56),Vector2(155,130),
			Vector2(155,192),Vector2(655,192),Vector2(655,65),Vector2(655,192),
			Vector2(900,192),Vector2(900,254),Vector2(990,254),Vector2(990,311),
			Vector2(236,302),Vector2(108,302),Vector2(236,302),Vector2(236,413),Vector2(192,413),Vector2(236,413),
			Vector2(236,470),Vector2(624,470)]:
		segment(actor,point)
	await walk(Vector2.DOWN,45)
	await finish_crossing()
	check(game._shop == null and game.player.global_position.distance_to(STREET_EAST)<6,
		"Walking out the east door returns to the east street threshold")
	bank = await enter_bank(STREET_EAST, &"EastEntrance")
	if bank:
		check(absf(bank.visitor.position.x-bank.EAST.x)<1, "East entrance spawn")
		segment(bank.visitor,Vector2(432,467))
		await walk(Vector2.DOWN,45)
		await finish_crossing()
		check(game._shop == null and game.player.global_position.distance_to(STREET_WEST)<6,
			"Return to the west street threshold")
	game.queue_free()
	await process_frame
	var mixer_deadline := Time.get_ticks_msec() + 350
	while Time.get_ticks_msec() < mixer_deadline:
		OS.delay_msec(10)
		await process_frame
	if not failed:
		print("City Bank dual entry, rooms, safes, sealed vault outside delivery and return passed")
	quit(int(failed))
