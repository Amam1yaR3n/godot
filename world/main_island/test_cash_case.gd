extends "res://world/main_island/test_cash_delivery.gd"

func dispatch_to_curb() -> bool:
	service.upcoming.assign([Service.Routes.CITY])
	service.cooldown = 0.0
	if not await until(Service.Phase.INBOUND, 600):
		return false
	service.checkpoint = service.road.size() - 1
	service.truck.position = Service.Routes.CURBS[Service.Routes.CITY]
	return await until(Service.Phase.WALK_IN, 5)


func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = "/tmp/godot_case_%d.cfg" % OS.get_process_id()
	root.add_child(game)
	current_scene = game
	service = game.bank_delivery
	while game._leaving_hospital:
		await physics_frame
	game.vehicle_registry.set_elias_stage(Service.Elias.Stage.INTEL)
	game.player.position = Service.Routes.CURBS[Service.Routes.CITY] + Vector2(60, -38)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	if not await dispatch_to_curb():
		return quit(1)
	await frames(90)
	var first_truck := service.truck
	var carrier := service.members[0].actor
	carrier.combat.carried_cash = 0
	var escort := service.members[1].actor
	escort.combat.carried_cash = 0
	escort.combat.take_hit(game.player, 10000, true)
	check(get_nodes_in_group(&"dropped_cash_cases").is_empty(), "Only the carrier holds the shipment")
	carrier.combat.take_hit(game.player, 10000)
	carrier.combat.take_hit(game.player, 10000, true)
	await frames(2)
	var cases := get_nodes_in_group(&"dropped_cash_cases")
	if not check(cases.size() == 1, "Knockout and subsequent death drop one case"):
		return quit(1)
	var dropped := cases[0] as DroppedCashCase
	check(dropped.amount == 5000 and first_truck.cargo_cash == 20000 and service.stock[3] == 0, "Truck, carrier and vault balance on interruption")
	game.player.position = dropped.position + Vector2(20, 5)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	await frames(6)
	game._update_interaction_hint(null)
	check(game.interaction_text == "拿一捆现金", "Street case exposes the pickup action")
	if "--capture-case" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304,1280), "Native review resolution")
		var at := Vector2i(root.get_final_transform() * dropped.get_global_transform_with_canvas().origin)
		check(frame.get_region(Rect2i(at - Vector2i(112,100), Vector2i(224,160))).save_png(ART + "dropped_case_in_game.png") == OK, "Save native case detail")
	var balance := game.arsenal.wallet.balance
	for press in 5:
		game._touch_action(&"interact_vehicle")
		check(game.arsenal.wallet.balance == balance + (press + 1) * DroppedCashCase.BUNDLE, "One bundle per press")
	check(DroppedCashCase.nearby(game.player) == null and game.get_node("Wanted").level == 3, "Empty case and three-star street robbery")
	game.get_node("Wanted")._clear()
	first_truck.position += Vector2(200,0)

	if not await dispatch_to_curb():
		return quit(1)
	var second_truck := service.truck
	var door: StorefrontDoor
	for entry: StorefrontDoor in get_nodes_in_group(&"enterable_doors"):
		if entry.global_position == Service.Routes.CITY:
			door = entry
	if not check(door != null, "Bank entrance available"):
		return quit(1)
	game._show_shop(door)
	var bank = game._shop
	if not await until(Service.Phase.UNLOCK, 2300):
		return quit(1)
	carrier = service.members[0].actor
	bank.visitor.position = carrier.position + Vector2(20,0)
	carrier.combat.carried_cash = 0
	bank.robbery._hit(carrier.combat, 10000, game.PISTOL)
	check(carrier.combat.behavior == carrier.Combat.Behavior.DEAD, "Direct lethal hit")
	var where := carrier.position
	balance = game.arsenal.wallet.balance
	check(bank._interact() and game.arsenal.wallet.balance == balance + 1000, "Take one bundle from an indoor case")
	bank.visitor.position = where + Vector2(20,0)
	dropped = DroppedCashCase.nearby(bank.visitor)
	if not check(dropped != null and dropped.amount == 4000, "Partially looted case holds the remaining cash"):
		return quit(1)
	for press in 4:
		check(bank._interact(), "Collect remaining case cash")
	check(game.arsenal.wallet.balance == balance + 5000 and DroppedCashCase.nearby(bank.visitor) == null, "Indoor case pays exactly once")
	check(second_truck.cargo_cash == 20000 and service.stock[3] == 0, "Indoor interruption preserves the cash remaining in the truck")
	game._show_street()
	if not await until(Service.Phase.WAIT, 400):
		return quit(1)
	second_truck.position += Vector2(360, 0)
	game._clock._process(game._clock.day_seconds * 2 + 0.1)
	game.get_node("Wanted")._clear()

	if not await dispatch_to_curb():
		return quit(1)
	var third_truck := service.truck
	third_truck.breach()
	var rear := third_truck.get_node("RearDoor") as Node2D
	game.player.position = rear.global_position - Vector2.from_angle(third_truck.heading * PI / 4) * 10
	for press in 2:
		game._touch_action(&"interact_vehicle")
	check(third_truck.cargo_cash == 10000 and service.case_cash == 5000, "Robbing the parked truck takes only money still on board")
	game._show_shop(door)
	bank = game._shop
	if not await until(Service.Phase.EXIT_VAULT, 3000):
		return quit(1)
	carrier = service.members[0].actor
	bank.robbery._hit(carrier.combat, 10000, game.PISTOL)
	check(service.case_cash == 0 and service.stock[3] == 5000 and third_truck.cargo_cash == 10000, "Money already delivered stays in the vault")
	check(get_nodes_in_group(&"dropped_cash_cases").is_empty(), "An empty returning case pays nothing")
	game._show_street()
	game.queue_free()
	await process_frame
	var deadline := Time.get_ticks_msec() + 350
	while Time.get_ticks_msec() < deadline:
		await process_frame
	if not failed:
		print("Cash case: escort, knockout, death, street and indoor collection, re-entry and shipment balance passed")
	quit(int(failed))
