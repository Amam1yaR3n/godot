extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Shop := preload("res://ui/paint_shop.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const Special := preload("res://vehicles/optimus_prime/OptimusPrime.tscn")
const BAY := Vector2(-12006, 7726)
const PARKED := Vector2(-11725, 7938)
var save_path := "user://test_personal_%d.cfg" % OS.get_process_id()
var game: Game
var failed := false


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func start_game() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = save_path
	root.add_child(game)
	current_scene = game
	game.traffic.set_physics_process(false)


func park_in_bay(car: VehicleChassis) -> void:
	car.global_position = BAY
	car.heading = 6
	game._board_vehicle(car, true)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	for frame in 80:
		await physics_frame


func tap(shop: Shop, button: Button) -> void:
	var event := InputEventScreenTouch.new()
	event.index = 2
	event.position = button.get_global_rect().get_center()
	event.pressed = true
	check(shop.handle_touch(event), "Capture touch on service")
	event.pressed = false
	check(shop.handle_touch(event), "Commit touch on release")


func capture(path: String) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Native game window")
		check(frame.save_png(path) == OK, "Write preview")


func run() -> void:
	start_game()
	var special := Special.instantiate() as VehicleChassis
	game.get_node("Objects").add_child(special)
	await park_in_bay(special)
	check(not game.paint_shop.visible, "Special vehicle gets no services")
	game._leave_vehicle(BAY)
	special.free()
	var lane := Game.Traffic.Lane.new()
	var at := Vector2(-700, 13000)
	lane.path.add_point(at - Vector2(120, 0))
	lane.path.add_point(at + Vector2(120, 0))
	lane.length = lane.path.get_baked_length()
	var trip := game.traffic._spawn([lane, 120.0, at], true, true, Rect2(), Sedan)
	check(trip != null, "Create a traffic sedan")
	if not trip:
		quit(1)
		return
	var sedan := trip.car
	await park_in_bay(sedan)
	var shop: Shop = game.paint_shop
	var wallet := shop.wallet
	check(shop.visible, "Offer inside a real paint bay")
	shop.get_node("Swatches").get_child(4).pressed.emit()
	shop.confirm.pressed.emit()
	check(sedan.get_meta(&"paint_color", -1) == 4 and wallet.balance == 420, "Fixed paint cost")
	shop.confirm.pressed.emit()
	check(wallet.balance == 420, "No charge for current finish")
	sedan.condition.take_damage(sedan.condition.max_health / 3)
	var repair := sedan.condition.repair_price()
	tap(shop, shop.get_node("Services").get_child(Shop.Service.REPAIR))
	check(repair > 0 and shop._quote == repair, "Quote damage against model value")
	await process_frame
	tap(shop, shop.confirm)
	check(sedan.condition.health == sedan.condition.max_health and wallet.balance == 420 - repair, "Repair for quoted fee")
	shop.get_node("Services").get_child(Shop.Service.REGISTER).pressed.emit()
	shop.confirm.pressed.emit()
	check(shop.confirm.disabled and not game.vehicle_registry.owns(sedan), "Reject unaffordable registration")
	wallet.collect(25000)
	shop.track(sedan, 0.11)
	var before := wallet.balance
	shop.confirm.pressed.emit()
	shop.confirm.pressed.emit()
	check(game.vehicle_registry.owns(sedan) and not game.traffic.trips.has(sedan), "Traffic car retained as personal")
	check(wallet.balance == before - 9_000 and shop.confirm.disabled, "Registration charged once")
	shop.get_node("Services").get_child(Shop.Service.PAINT).pressed.emit()
	shop.get_node("Swatches").get_child(3).pressed.emit()
	await capture("res://buildings/auto_repair/art/vehicle_services_in_game.png")
	shop.get_node("Services").get_child(Shop.Service.SELL).pressed.emit()
	check(shop._quote == 3600, "Stock sedan sells for 40%")
	sedan.upgrade_levels = Vector4i(1, 1, 0, 2)
	shop.confirm.pressed.emit()
	check(game._driving and shop._quote == 5040 and shop.amount.text == "+$5040", "Refresh stale quote with all purchased levels")
	sedan.condition.take_damage(7)
	var parked_health := sedan.condition.health
	sedan.fuel_fraction = 0.64
	sedan.global_position = PARKED
	game._leave_vehicle(PARKED + Vector2(155,180))
	game._update_minimap()
	game.minimap.toggle()
	game.minimap._locate_place(PARKED)
	await capture("res://ui/minimap/art/personal_vehicle_in_game.png")
	game.minimap.toggle()
	var bike := game.get_node("Objects/StarterCar") as VehicleChassis
	var bike_position := bike.global_position
	check(not game.vehicle_registry.register(bike), "One registration without garages")
	wallet.collect(game.vehicle_registry.Garages.LISTINGS.SingleGarage.price)
	check(game.vehicle_registry.buy_garage("SingleGarage"), "Purchase a second registration slot")
	check(game.vehicle_registry.register(bike), "Retain a second vehicle from a fixed parking bay")
	game.free()
	start_game()
	var cars := get_nodes_in_group(&"personal_vehicles")
	check(cars.size() == 2, "Restore both vehicles without duplicating the starter bike")
	bike = game.get_node("Objects/StarterCar")
	check(game.vehicle_registry.owns(bike) and bike.global_position == bike_position, "Restore fixed parking instance")
	cars.erase(bike)
	if cars.size() == 1:
		sedan = cars[0]
		check(sedan.condition.health == parked_health, "Restore body damage")
		check(sedan.stored_garage == "SingleGarage" and sedan.heading == 6 and is_equal_approx(sedan.fuel_fraction, 0.64), "Restore position, heading and fuel")
		check(sedan.get_meta(&"paint_color", -1) == 4 and game.vehicle_registry.parked.get("SingleGarage") == sedan, "Restore paint and garage assignment")
		check(game.vehicle_registry.take_out(sedan), "Retrieve sedan and return the bicycle")
		await park_in_bay(sedan)
		shop = game.paint_shop
		shop.get_node("Services").get_child(Shop.Service.SELL).pressed.emit()
		before = shop.wallet.balance
		shop.confirm.pressed.emit()
		shop.confirm.pressed.emit()
		check(not game._driving and game.player.visible and sedan.is_queued_for_deletion(), "Complete sale on foot")
		check(shop.wallet.balance == before + 5_040 and game.minimap._personal_positions.is_empty() and bike.stored_garage == "SingleGarage", "Credit sale once and remove marker")
		var file := ConfigFile.new()
		check(file.load(save_path) == OK and file.get_value("garage", "vehicles").size() == 1, "Sale removes saved ownership")
	game.free()
	DirAccess.remove_absolute(save_path)
	if not failed:
		print("Paint shop transactions and ownership passed")
	quit(int(failed))
