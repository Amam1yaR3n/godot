extends "res://world/main_island/test_sunmart_interior.gd"

const Service := preload("res://vehicles/cash_truck/bank_delivery.gd")
const ART := "res://vehicles/cash_truck/art/"
var service: Service
var capture := false

func until(stage: Service.Phase, timeout: int) -> bool:
	for i in timeout:
		if service.phase == stage:
			return true
		await physics_frame
	var where := str(service.truck.position) if is_instance_valid(service.truck) else "no truck"
	return check(false,"Did not reach phase %d from %d at %s" % [stage,service.phase,where])

func shot(file: String) -> void:
	if capture:
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		check(image.get_size() == Vector2i(2304,1280),"Native review frame")
		check(image.save_png(ART + file + ".png") == OK,"Save native review frame")

func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = "/tmp/godot_cash_delivery_%d.cfg" % OS.get_process_id()
	game.get_node("Pedestrians").population_seed = 257
	root.add_child(game)
	current_scene = game
	service = game.bank_delivery
	while game._leaving_hospital:
		await physics_frame
	service._spawn()
	check(service.truck == null and not service.is_physics_processing(), "No cash truck before the second job")
	game.vehicle_registry.set_elias_stage(Service.Elias.Stage.TAIL_UNREAD)
	capture = "--capture" in OS.get_cmdline_user_args()
	game.player.position = Service.Routes.CURBS[Service.Routes.CITY] + Vector2(64,-36)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	if not await until(Service.Phase.INBOUND,600):
		return quit(1)
	check(service.truck.position.distance_to(service.destination) >= Service.MIN_SPAWN_DISTANCE,"Distant spawn")
	var origin := service.truck.position
	await frames(30)
	check(service.truck.position == origin, "Mission vehicle waits for the player to find it")
	game.player.position = origin + Vector2(90, 0)
	game._pin_elias_truck()
	await frames(90)
	check(not service.waiting_for_player and game.minimap.waypoint().distance_to(origin) > 40, "Pinned location follows the moving target")
	game.player.position = Service.Routes.CURBS[Service.Routes.CITY] + Vector2(64,-36)
	var target := service.destination
	if not await until(Service.Phase.WALK_IN,4200):
		return quit(1)
	check(service.destination == target and service.truck.position.distance_to(Service.Routes.CURBS[Service.Routes.CITY]) < 8,"Parked at assigned bank")
	await frames(79)
	await shot("delivery_street")
	check(service.members.size()==4 and service.members[0].case_art != null,"Case carrier and three escorts")
	var door: StorefrontDoor
	for candidate: StorefrontDoor in get_nodes_in_group(&"enterable_doors"):
		if candidate.global_position == target:
			door = candidate
	if not check(door != null,"Streamed target door"):
		return quit(1)
	game._show_shop(door)
	var bank = game._shop
	bank.visitor.position = Vector2(470,195)
	if not await until(Service.Phase.ENTER_VAULT,2400):
		return quit(1)
	await frames(2)
	check(bank.get_node("Room/Solids/LockedVaultDoor").disabled,"Delivery alone opens physical doorway")
	if not await until(Service.Phase.DEPOSIT,300):
		return quit(1)
	var sum_before := 0
	for balance in service.stock:
		sum_before += balance
	check(sum_before == 95000, "Vault starts with 95000 before the first delivery")
	game._show_street()
	await frames(8)
	game._show_shop(door)
	bank = game._shop
	bank.visitor.position = Vector2(425,125)
	await frames(87)
	await shot("delivery_vault")
	await frames(68)
	var total := 0
	for balance in service.stock:
		total += balance
	check(total == sum_before + Service.CASE_CAPACITY,"Exactly one deposit across scene changes")
	bank.visitor.position = bank.delivery_vault.piles[0].position
	var wanted = game.get_node("Wanted")
	bank.robbery.disable_lamp()
	bank.robbery.begin_incident()
	var pending_id: int = bank.visit.sequence
	check(wanted.pending_shop_report(pending_id) != null, "Disabled alarm leaves the initial report pending")
	var old_balance: int = game.arsenal.wallet.balance
	var amount := service.stock[0]
	var step: int = bank.cash_per_tap(amount)
	check(step == 5375, "Full 35000 pallet pays a larger first bundle")
	check(bank._interact() and service.stock[0] == amount - step, "First tap takes a single bundle")
	check(game.vehicle_registry.elias_stage == Service.Elias.Stage.INTEL_UNREAD, "Only vault collection unlocks Elias intel")
	var saved := ConfigFile.new()
	check(saved.load(game.vehicle_registry.save_path) == OK and saved.get_value("contact", "elias_job") == Service.Elias.Stage.INTEL_UNREAD
			and saved.get_value("estate", "balance") == old_balance + step, "First vault bundle and intel unlock saved together")
	check(wanted.level == 4 and wanted.shop_offense == "金库抢劫案" and wanted.pending_shop_report(pending_id) == null, "Vault cash immediately replaces the pending report with four stars")
	var vault_report: int = bank.visit.sequence
	check(bank.robbery.incident and game.arsenal.wallet.balance == old_balance + step, "First tap starts incident and pays immediately")
	bank.visitor.position = bank.exit_point
	check(not bank._interact() and service.stock[0] == amount - step, "Partial pallet persists while away")
	bank.visitor.position = bank.delivery_vault.piles[0].position
	var remaining := amount - step
	var presses := 1
	while remaining > 0:
		check(bank._interact(), "Pallet offers another bundle")
		remaining -= bank.cash_per_tap(remaining)
		presses += 1
		check(service.stock[0] == remaining and game.arsenal.wallet.balance == old_balance + amount - remaining,
				"Each tap debits the pallet and credits the same amount")
	check(bank.visit.sequence == vault_report, "All taps share the vault report")
	check(presses == 13, "Full pallet still requires repeated presses to empty")
	check(not bank._interact() and bank.delivery_vault.piles[0].frame == 0, "Empty pallet stops paying")
	game._show_street()
	check(door.closed_for_recovery, "City closes after the robbery")
	if not await until(Service.Phase.OUTBOUND, 2400):
		return quit(1)
	check(service.truck.cargo_cash == Service.Transport.SHIPMENT - Service.CASE_CAPACITY, "Undelivered cargo stays on board after closure")
	if not await until(Service.Phase.WAIT, 4800):
		return quit(1)
	game.player.position = Vector2(-889,3075)
	if not await until(Service.Phase.INBOUND,6200):
		return quit(1)
	check(service.truck.position.distance_to(service.destination) >= Service.MIN_SPAWN_DISTANCE,"Repeat trip also spawns far away")
	check(service.truck.position.distance_to(game.player.position) >= 600,"Alternate dispatch while the player is near the first station")
	var registry = game.vehicle_registry
	var route := service.destination
	registry.set_ines_stage(registry.Ines.Stage.INTEL)
	registry.mateo_stage = registry.Mateo.Stage.SOLD
	registry.buy_intel(false)
	game.stolen_goods.buy_treasure_tip(registry)
	check(game.minimap._intel_luxury.size() == 1 and registry.treasure_tips.size() == 1, "Jewelry available alongside an unfinished luxury lead")
	game.arsenal.wallet.collect(2 * registry.INTEL_PRICE)
	registry.buy_intel(true)
	check(registry.tipped_truck == service.truck, "Purchase identifies this inbound delivery")
	var paid_balance: int = game.arsenal.wallet.balance
	var path: String = registry.save_path
	await frames(20)
	var truck_position := service.truck.position
	game.free()
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = path
	root.add_child(game)
	current_scene = game
	service = game.bank_delivery
	registry = game.vehicle_registry
	if not await until(Service.Phase.INBOUND,600):
		return quit(1)
	check(registry.tipped_truck == service.truck and service.destination == route and service.truck.position.distance_to(truck_position) < 5.0, "Reload restores the actual paid shipment at its saved position")
	check(game.minimap._intel_luxury.size() == 1 and registry.treasure_tips.size() == 1, "All three leads survive reload together")
	check(registry.buy_intel(false) == registry.PENDING_INTEL and registry.buy_intel(true) == registry.PENDING_INTEL
			and game.stolen_goods.buy_treasure_tip(registry) == registry.PENDING_INTEL and game.arsenal.wallet.balance == paid_balance, "Duplicate purchases for each contact leave balance unchanged")
	service.truck.breach()
	check(not registry.has_pending_intel(registry.Specialty.CASH_TRUCK) and game.minimap._intel_trucks.is_empty(), "Interrupted delivery releases the slot")
	check(registry.has_pending_intel(registry.Specialty.LUXURY_CAR) and registry.has_pending_intel(registry.Specialty.JEWELRY), "Ending the truck lead preserves both other leads")
	registry.buy_intel(true)
	check(game.arsenal.wallet.balance == paid_balance - registry.INTEL_PRICE and registry.has_pending_intel(registry.Specialty.CASH_TRUCK), "Replacement tip charges exactly once at full price")
	game.queue_free()
	await process_frame
	# The audio mixer releases active ambience on its own wall-clock thread.
	var audio_deadline := Time.get_ticks_msec() + 350
	while Time.get_ticks_msec() < audio_deadline:
		await process_frame
	if not failed:
		print("Cash delivery: distant dispatch, arrival, escort, vault, deposit, collection, return and repeat passed")
	quit(int(failed))
