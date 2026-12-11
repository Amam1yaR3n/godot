extends SceneTree

const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const Game := preload("res://world/main_island/island_game.gd")
const App := preload("res://ui/phone/scooter_bros.gd")
var game: Game
var app: App
var failed := false
var save_path := "user://test_scooter_%d.cfg" % OS.get_process_id()


func _initialize() -> void:
	run.call_deferred()


func start() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = save_path
	root.add_child(game)
	current_scene = game
	game.traffic.set_physics_process(false)
	app = game.get_node("PlayerPhone").apps.scooter


func check(ok: bool, detail: String) -> void:
	if not ok:
		failed = true
		push_error(detail)


func frames(count: int) -> void:
	for i in count:
		await process_frame


func tap(point: Vector2) -> void:
	var phone := game.get_node("PlayerPhone")
	for down in [true, false]:
		var event := InputEventScreenTouch.new()
		event.index = 1
		event.position = phone.handset.get_global_transform_with_canvas() * point
		event.pressed = down
		phone._input(event)


func capture(filename: String) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Native game resolution")
		check(frame.save_png("res://ui/phone/art/" + filename + ".png") == OK, "Write preview")


func run() -> void:
	start()
	var registry := game.vehicle_registry
	var wallet := registry.wallet
	var bike := game.get_node("Objects/StarterCar") as VehicleChassis
	var sedan := Sedan.instantiate() as VehicleChassis
	game.get_node("Objects").add_child(sedan)
	sedan.global_position = Vector2(-12006, 7726)
	sedan.heading = 6
	check(registry.owns(bike), "Starter bicycle uses the base registration")
	check(not registry.register(sedan), "Base limit enforced")
	wallet.collect(104000)
	check(registry.buy_garage("SingleGarage"), "Buy garage to increase limit")
	game._board_vehicle(sedan, true)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(90)
	var shop = game.paint_shop
	check(shop.visible, "Registration at the paint shop")
	shop.get_node("Services").get_child(shop.Service.REGISTER).pressed.emit()
	var before := wallet.balance
	shop.confirm.pressed.emit()
	check(registry.owns(sedan) and wallet.balance == before - sedan.condition.insured_value, "Shop registers and debits atomically")
	check(bike.stored_garage == "SingleGarage" and registry.parked.get("SingleGarage") == bike, "Previous outside vehicle parked")
	check(not registry.register(game.get_node("Objects/IslandTaxi")), "New capacity enforced")
	await frames(18)
	var notice := game.get_node("HUD/GarageNotice") as Label
	check(notice.visible and notice.modulate.a > 0.95 and notice.text.contains("海湾花园车库"), "Visible animated return notice identifies the garage")
	await capture("scooter_return_in_game")
	game._leave_vehicle(sedan.global_position + Vector2(0, 52))
	sedan.condition.take_damage(28)
	var repair := sedan.condition.repair_price()
	check(repair > 0 and registry.delivery_price(sedan) == 50 + repair, "Exactly $50 plus damage")
	var obstruction := StaticBody2D.new()
	var blocker := CollisionShape2D.new()
	var rectangle := RectangleShape2D.new()
	rectangle.size = Vector2(1800, 1800)
	blocker.shape = rectangle
	obstruction.add_child(blocker)
	game.get_node("Objects").add_child(obstruction)
	obstruction.global_position = game.player.global_position
	await physics_frame
	await physics_frame
	game._open_phone()
	await frames(40)
	tap(Vector2(60, 143))
	await frames(24)
	check(app.visible and app.cars.size() == 2, "Open Scooter Bros from phone")
	await capture("scooter_list_in_game")
	tap(Vector2(75, 99))
	check(app.detail and app.cars[app.selected] == sedan, "Select registered sedan")
	await capture("scooter_quote_in_game")
	before = wallet.balance
	tap(Vector2(70, 230))
	check(app.feedback == "附近道路无空位" and wallet.balance == before and sedan.condition.repair_price() == repair, "Blocked roads preserve both money and damage")
	obstruction.free()
	var clearance := game.get_node("RoadClearance")
	clearance.target = sedan
	clearance.phase = clearance.Phase.HOOK
	tap(Vector2(70, 230))
	check(app.delivered and app.quote == 50 + repair and wallet.balance == before - app.quote, "Confirm original quote and repair in one payment")
	check(clearance.target == null and clearance.phase == clearance.Phase.IDLE, "Dispatch releases a pending tow")
	check(sedan.condition.health == sedan.condition.max_health and sedan.global_position.distance_to(game.player.global_position) < 640, "Repaired sedan delivered nearby")
	tap(Vector2(70, 230))
	check(wallet.balance == before - app.quote, "Double tap cannot repeat the order")
	tap(Vector2(19, 32))
	tap(Vector2(70, 60))
	before = wallet.balance
	tap(Vector2(70, 230))
	check(app.delivered and wallet.balance == before - 50 and bike.stored_garage.is_empty() and sedan.stored_garage == "SingleGarage", "Intact vehicle costs $50 and swaps spots")
	game.get_node("PlayerPhone")._animate(true)
	await frames(38)
	var landed := bike.global_position
	check(game.minimap._personal_positions == PackedVector2Array([landed]), "Only delivered vehicle has an outside marker")
	game.free()
	start()
	registry = game.vehicle_registry
	sedan = registry.parked.get("SingleGarage")
	bike = game.get_node("Objects/StarterCar")
	check(registry.registered_vehicles().size() == 2 and bike.global_position == landed and sedan != null, "Assignments survive restart")
	var charge := registry.delivery_price(sedan)
	var cash := registry.wallet.balance
	registry.wallet.balance = 0
	check(registry.deliver(sedan, charge) == "余额不足" and sedan.stored_garage == "SingleGarage", "Failed order preserves garage occupancy")
	registry.wallet.collect(cash + 500)
	check(registry.deliver(sedan, charge).is_empty(), "Deliver stored car again")
	sedan.condition.take_damage(100000)
	check(sedan.condition.wrecked and registry.owns(sedan), "Keep registration on total loss")
	check(registry.deliver(sedan, registry.delivery_price(sedan)).is_empty() and not sedan.condition.wrecked and sedan.condition.health == sedan.condition.max_health, "Recover and repair a registered wreck")
	game.free()
	var legacy := ConfigFile.new()
	check(legacy.load(save_path) == OK, "Read legacy fixture")
	var records: Array = legacy.get_value("garage", "vehicles")
	for record: Dictionary in records:
		record.erase("property")
	legacy.set_value("garage", "vehicles", records)
	legacy.set_value("estate", "deeds", [])
	cash = legacy.get_value("estate", "balance")
	check(legacy.save(save_path) == OK, "Write legacy fixture")
	start()
	registry = game.vehicle_registry
	check(registry.capacity() == 1 and registry.registered_vehicles().size() == 1 and registry._unregistered_locations.size() == 1, "Excess legacy car retained with a gray marker")
	check(registry.wallet.balance == cash + registry._vehicles.keys()[1].condition.insured_value, "Refund displaced legacy registration")
	cash = registry.wallet.balance
	game.free()
	start()
	check(game.vehicle_registry.wallet.balance == cash, "Migration only refunds once")
	game.free()
	DirAccess.remove_absolute(save_path)
	if not failed:
		print("Scooter Bros delivery, repair, capacity, return notice and persistence passed")
	quit(int(failed))
