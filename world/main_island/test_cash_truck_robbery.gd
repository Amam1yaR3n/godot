extends "res://world/main_island/test_cash_delivery.gd"

const Charge := preload("res://characters/items/explosives/charge.gd")
const Guns := Charge.Guns

# Exercise the actual world explosion handler, including its cover and vehicle queries.
func burst(kind: Texture2D, at: Vector2) -> void:
	var charge: Charge = game._new_charge(kind, at)
	if kind == Guns.GRENADE:
		charge.toss(at, true)
		charge.state = Charge.State.GROUND
		charge.global_position = at
	charge.detonate()

func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = "/tmp/godot_truck_robbery_%d.cfg" % OS.get_process_id()
	root.add_child(game)
	current_scene = game
	service = game.bank_delivery
	while game._leaving_hospital:
		await physics_frame
	game.vehicle_registry.set_elias_stage(Service.Elias.Stage.TAIL)
	capture = "--capture" in OS.get_cmdline_user_args()
	game.player.position = Service.Routes.CURBS[Service.Routes.CITY] + Vector2(140,70)
	if not await until(Service.Phase.INBOUND,600):
		return quit(1)
	game._pin_elias_truck()
	var truck := service.truck
	service.set_physics_process(false)
	truck.position = Service.Routes.CURBS[Service.Routes.CITY]
	truck.heading = 5
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	game.get_node("StreetEvening").apply_hour(12)
	await frames(18)
	var heading := Vector2.from_angle(truck.heading * PI / 4)
	var front := truck.to_global(heading*61*truck.GROUND_PROJECTION)
	burst(Guns.GRENADE, front)
	check(not truck.rear_open, "Front hull damage leaves shipment locked")
	var rear: Vector2 = truck.get_node("RearDoor").global_position
	burst(Guns.GRENADE, rear + Vector2(8,3))
	if not check(truck.rear_open and truck.cargo_cash == Service.Transport.SHIPMENT, "Grenade exposes loaded hold"):
		return quit(1)
	check(game.get_node("Wanted").level == 3 and service.phase == Service.Phase.WAIT, "Robbery reports three stars and cancels inbound shipment")
	game.player.position = rear - heading*13
	await frames(55)
	game._update_interaction_hint(null)
	check(game.interaction_text == "拿一捆现金","Rear cash interaction")
	await shot("rear_breached")
	var balance: int = game.arsenal.wallet.balance
	for press in range(1, 6):
		game._touch_action(&"interact_vehicle")
		var paid := press * truck.PICKUP_AMOUNT
		check(game.arsenal.wallet.balance == balance + paid, "Each press pays one batch")
		check(truck.cargo_cash == Service.Transport.SHIPMENT - paid, "Remaining cargo after each press")
		check(truck.bundles.visible == (press < 5), "Hide bundles only after the last press")
		if press < 5:
			check(truck.bundles.frame_coords.x == 4 - press, "Visible bundles match cargo")
		if press == 1:
			await frames(6)
			check(game.arsenal.wallet.balance == balance + paid, "Waiting does not collect another batch")
	game._touch_action(&"interact_vehicle")
	check(game.arsenal.wallet.balance == balance + Service.Transport.SHIPMENT, "Empty hold cannot pay twice")
	# With no cash left, the same interaction can board a nearby vehicle.
	if game._driving:
		game._leave_vehicle(game.player.global_position)
	burst(Guns.STICKY, rear)
	check(truck.cargo_cash == 0 and service.stock[3] == 0, "Repeated breach cannot refill truck or bank")
	game.player.position = Service.Routes.CURBS[Service.Routes.CITY] + Vector2(140,70)
	service.cooldown = 0
	service.set_physics_process(true)
	if not await until(Service.Phase.INBOUND,600):
		return quit(1)
	check(game.vehicle_registry.elias_stage == Service.Elias.Stage.TAIL and service.mission_target() != truck and not game.minimap.waypoint().is_finite(), "Rear cargo is optional and an interrupted assignment gets a new target")
	var second := service.truck
	service.set_physics_process(false)
	second.heading = 6
	var back := second.get_node("RearDoor") as Marker2D
	game.player.position = back.global_position + Vector2(0,11)
	game.arsenal.charges[Guns.STICKY] = 1
	game._use_sticky()
	if not check(is_instance_valid(game._planted_charge) and game._planted_charge.get_parent() == back,"Sticky mounted using normal controls"):
		return quit(1)
	second.position += Vector2(40,20)
	second.heading = 5
	game.player.position = second.position + Vector2(150,60)
	await frames(2)
	check(game._planted_charge.global_position.is_equal_approx(back.global_position),"Mounted charge follows truck and heading")
	game.get_node("Wanted")._accept_report(4,second.position)
	game._use_sticky()
	check(second.rear_open and second.cargo_cash == Service.Transport.SHIPMENT,"Remote detonation exposes cash on second shipment")
	check(game.get_node("Wanted").level >= 4,"Robbery preserves higher wanted level")
	var save_path := game.vehicle_registry.save_path
	game.player.position = back.global_position - Vector2.from_angle(second.heading * PI / 4)*13
	game._touch_action(&"interact_vehicle")
	game._touch_action(&"interact_vehicle")
	game.vehicle_registry.release(game.get_node("Objects/StarterCar"))
	game.vehicle_registry.mateo_stage = game.Mateo.Stage.CLEARED
	check(game.vehicle_registry.register(second), "Register partially collected truck for save/restore")
	game.queue_free()
	await process_frame
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = save_path
	root.add_child(game)
	current_scene = game
	var saved := game.vehicle_registry.registered_vehicles()
	if not check(saved.size() == 1, "Restore registered truck"):
		return quit(1)
	var restored := saved[0] as Service.Transport
	check(restored.rear_open and restored.robbery_reported and restored.cargo_cash == 15000, "Saved truck keeps remaining cash")
	check(restored.bundles.visible and restored.bundles.frame_coords.x == 2, "Restore matching bundle artwork")
	game.player.position = restored.get_node("RearDoor").global_position - Vector2.from_angle(restored.heading * PI / 4)*13
	balance = game.arsenal.wallet.balance
	game._touch_action(&"interact_vehicle")
	check(restored.cargo_cash == 10000 and game.arsenal.wallet.balance == balance + 5000, "Resume partial pickup")
	game.queue_free()
	await process_frame
	var end := Time.get_ticks_msec() + 400
	while Time.get_ticks_msec() < end:
		await process_frame
	if not failed:
		print("Cash truck robbery: grenade, sticky, cargo transfer, pickup and wanted level passed")
	quit(int(failed))
