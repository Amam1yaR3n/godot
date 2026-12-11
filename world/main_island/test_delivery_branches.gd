extends "res://world/main_island/test_cash_delivery.gd"

const Branch := preload("res://buildings/city_bank/interior/branch_interior.gd")
const Routes := Service.Routes

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var addresses := {"bay": Routes.BAY,"bluff": Routes.BLUFF,"meadow": Routes.MEADOW,"highway": Routes.HIGHWAY}
	var path := "/tmp/godot_branch_delivery_%d.cfg" % OS.get_process_id()
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = path
	game.arsenal.ammo_upgrade_path = ""
	game.get_node("Pedestrians").population_seed = 257
	root.add_child(game)
	current_scene = game
	service = game.bank_delivery
	while game._leaving_hospital:
		await physics_frame
	game.vehicle_registry.set_elias_stage(Service.Elias.Stage.INTEL)
	game._clock.day_seconds = 0
	for key: String in addresses:
		if args.is_empty() or key in args:
			await check_delivery(addresses[key])
			if failed:
				break
	if not failed:
		await check_dispatch_cycle()
	game.queue_free()
	await process_frame
	await process_frame
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(path)
	var deadline := Time.get_ticks_msec() + 350
	while Time.get_ticks_msec() < deadline:
		await process_frame
	if not failed:
		print("Branch dispatch, distant spawn, curb, deposit and departure passed ", args)
	quit(int(failed))


func check_delivery(door: Vector2) -> void:
	game.player.position = door + Vector2(57,32)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	service.funds.close(door)
	service.funds.advance(service.funds.now + 2.0)
	var other_stock := service.stock.duplicate()
	service.upcoming.assign([door])
	service.cooldown = 0
	if not await until(Service.Phase.INBOUND,900):
		return
	var registry = game.vehicle_registry
	game.arsenal.wallet.collect(registry.INTEL_PRICE)
	registry.buy_intel(true)
	check(registry.tipped_truck == service.truck and game.minimap._intel_trucks.size() == 1, "Paid tip follows the real shipment")
	check(service.destination == door and service.truck.position.distance_to(door) >= Service.MIN_SPAWN_DISTANCE, "Assigned door and distant spawn")
	if not await until(Service.Phase.WALK_IN,6000):
		return
	check(service.truck.position.distance_to(Routes.CURBS[door]) < 8,"Reached correct curb")
	var entry: StorefrontDoor
	for candidate: StorefrontDoor in get_nodes_in_group(&"enterable_doors"):
		if candidate.global_position == door:
			entry = candidate
	if not check(entry != null,"Target doorway streamed"):
		return
	game._show_shop(entry)
	var branch = game._shop
	check(service.bank == branch,"Crew attached to target interior")
	if not await until(Service.Phase.ENTER_VAULT,2700):
		return
	await frames(2)
	check(branch.get_node("Room/Solids/VaultDoor").disabled,"Delivery opens branch vault")
	if not await until(Service.Phase.EXIT_VAULT,700):
		return
	check(registry.has_pending_intel(registry.Specialty.CASH_TRUCK) and game.minimap._intel_trucks.size() == 1, "First case leaves the remaining vault opportunities active")
	check(service.branch_cash.get(door,0) == Service.CASE_CAPACITY and service.case_cash == 0, "Deposit credited to this branch")
	game._show_street()
	if door == Routes.BAY:
		var path: String = registry.save_path
		game.free()
		game = load("res://world/IslandGame.tscn").instantiate()
		game.vehicle_registry.save_path = path
		root.add_child(game)
		current_scene = game
		game._clock.day_seconds = 0
		service = game.bank_delivery
		registry = game.vehicle_registry
		entry = await approach_bank(door)
		if not await until(Service.Phase.EXIT_VAULT,600):
			return
		check(service.truck.cargo_cash == Service.Transport.SHIPMENT - Service.CASE_CAPACITY and service.case_cash == 0 and service.members.size() == 4, "Reload resumes the crew after the same case without creating cargo")
	if not await until(Service.Phase.OUTBOUND,16000):
		return
	check(not registry.has_pending_intel(registry.Specialty.CASH_TRUCK) and game.minimap._intel_trucks.is_empty(), "Final vault closure expires the tip before the truck despawns")
	var saved := ConfigFile.new()
	check(saved.load(registry.save_path) == OK and saved.get_value("contact", "truck_tip_routes").is_empty(), "Expired tip also cleared on disk")
	if door == Routes.BAY:
		game.arsenal.wallet.collect(registry.INTEL_PRICE)
		var balance: int = game.arsenal.wallet.balance
		registry.buy_intel(true)
		check(registry.has_pending_intel(registry.Specialty.CASH_TRUCK) and registry.tipped_truck == null and game.arsenal.wallet.balance == balance - registry.INTEL_PRICE, "Can buy the next delivery while the expired truck is still leaving")
	check(service.stock == other_stock, "Branch delivery leaves the city vault alone")
	check(service.branch_cash[door] + int(service.funds.pending.get(door, 0)) == Service.Transport.SHIPMENT,
			"All five cases booked or waiting for the next daily credit")
	game._show_shop(entry)
	branch = game._shop
	var shelf: Sprite2D = branch.racks.back()
	branch.visitor.position = shelf.position + Vector2(0, 17)
	var before: int = game.arsenal.wallet.balance
	check(branch._interact() and game.arsenal.wallet.balance == before + Branch.BUNDLE_VALUE, "Credited bundles pay out")
	game._show_street()
	if not await until(Service.Phase.WAIT,5000):
		return
	if door == Routes.BAY:
		if not await until(Service.Phase.INBOUND,900):
			return
		check(registry.tipped_truck == service.truck and game.minimap._intel_trucks.size() == 1, "Only the replacement truck is marked")
		service._finish(true)
	game.get_node("Wanted")._clear()
	service.funds.advance(service.funds.now + 2.0)


func approach_bank(door: Vector2) -> StorefrontDoor:
	game.player.position = door + Vector2(57,32)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(2)
	for entry: StorefrontDoor in get_nodes_in_group(&"enterable_doors"):
		if entry.global_position == door:
			return entry
	return null


func check_dispatch_cycle() -> void:
	service.upcoming.clear()
	var seen: Array[Vector2] = []
	for i in Routes.DOORS.size():
		for retry in 20:
			service._spawn()
			if service.truck:
				break
			await frames(1)
		if not check(service.truck != null, "Dispatch on a clear road"):
			return
		var door := service.destination
		check(door in Routes.DOORS and not seen.has(door), "Unique destination in dispatch cycle")
		seen.append(door)
		check(service.truck.position.distance_to(door) >= Service.MIN_SPAWN_DISTANCE, "Hard minimum on automatic dispatch")
		service._finish(true)
		await frames(2)
