extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Estate := preload("res://ui/phone/estate_app.gd")
const Phone := preload("res://ui/phone/player_phone.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
var save_path := "user://test_estate_%d.cfg" % OS.get_process_id()
var game: Game
var phone: Phone
var app: Estate
var failed := false


func _initialize() -> void:
	run.call_deferred()


func check(result: bool, detail: String) -> void:
	if not result:
		failed = true
		push_error(detail)


func start() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = save_path
	root.add_child(game)
	current_scene = game
	game.traffic.set_physics_process(false)
	phone = game.get_node("PlayerPhone")
	app = phone.apps.estate


func frames(count: int) -> void:
	for frame in count:
		await process_frame


func tap(point: Vector2) -> void:
	for down in [true, false]:
		var event := InputEventScreenTouch.new()
		event.index = 0
		event.position = phone.handset.get_global_transform_with_canvas() * point
		event.pressed = down
		phone._input(event)


func capture(filename: String, flag := "--capture") -> void:
	if flag in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Native game resolution")
		check(frame.save_png("res://ui/phone/art/" + filename) == OK, "Save rendered frame")


func check_personal_legend(owned: String = "") -> void:
	var map := game.minimap
	var legend := map.legend
	map.toggle()
	var chart := map.places
	var contact := chart.icon_labels.find("接头地点")
	var garage := chart.icon_labels.find("车库")
	check(legend._selection == legend.PLAYER and legend._personal_tiles == PackedInt32Array([garage]), "New player rail lists garages before any contact pin is opened")
	check(legend._counts[contact] == 0, "Undiscovered contacts excluded from legend counts")
	var row := legend._panel().position + Vector2(14, legend.ROW * 1.5)
	legend.pointer(0, row, true)
	legend.pointer(0, row, false)
	var expected := 0 if owned.is_empty() else 1
	check(legend.filtered_places.locations.size() == expected and legend._stores.size() == expected, "Only deeded garages in personal list")
	for id: String in map._garage_indices:
		var index := map._garage_indices[id]
		check(map.markers.overview_badges.has(chart.locations[index]) == (id == owned), "Overview garage ownership for " + id)
		legend.locate_index(index)
		check((legend._selection.x == legend.PLAYER.x) == (id == owned), "Garage shortcut goes to its current category")
	map.toggle()


func run() -> void:
	start()
	check_personal_legend()
	game.vehicle_registry.wallet.balance = 500
	var id := "SingleGarage"
	var door: Vector2 = Estate.LISTINGS[id].door
	game.player.global_position = door + Vector2(0, 6)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(80)
	var gate = game.get_node("Objects/SingleGarage/RollerDoor")
	check(not gate.barrier.disabled and gate.opening == 0, "Unowned garage stays shut even at the threshold")
	game._open_phone()
	await frames(40)
	tap(Vector2(90, 143))
	await frames(30)
	check(app.visible and app.registry != null, "Open estate from the phone launcher")
	var photo_rows := ceili(float(Estate.LISTINGS.size()) / Estate.PHOTO_COLUMNS)
	check(app.photos != null and app.photos.get_size() == Vector2(Estate.PHOTO_SIZE * Vector2i(Estate.PHOTO_COLUMNS, photo_rows)), "Full-resolution property photo cells")
	await capture("estate_listing_in_game.png")
	tap(Vector2(122, 250))
	check(app.listing == 1, "Browse next listing by touch")
	tap(Vector2(25, 250))
	tap(Vector2(70, 110))
	tap(Vector2(70, 202))
	check(app.message == "余额不足" and app.registry.deeds.is_empty(), "Unaffordable purchase rejected")
	var wallet := app.registry.wallet
	wallet.collect(1000000)
	tap(Vector2(70, 202))
	check(app.page == Estate.Page.CONFIRM and app.quoted_price == 15_000, "Confirm the first garage price")
	await capture("estate_purchase_in_game.png")
	tap(Vector2(70, 245))
	check(app.registry.deeds.is_empty(), "Cancel keeps garage for sale")
	tap(Vector2(70, 202))
	tap(Vector2(70, 224))
	check(app.registry.deeds == [id] and wallet.balance == 985_500, "Commit deed and exact debit")
	check(not app.registry.buy_garage(id) and app.registry.next_garage_price() == 40_000, "Repeat purchase cannot increase the price")
	tap(Vector2(70, 110))
	tap(Vector2(70, 224))
	await frames(40)
	check(not paused and game.minimap.legend.destination == game.minimap._garage_indices[id], "Phone destination reaches minimap")
	check(app.photos == null, "Release listing photos when returning to the street")
	await frames(55)
	check(gate.barrier.disabled, "Purchased garage opens on approach")

	var lane := Game.Traffic.Lane.new()
	var at := Vector2(-700, 13000)
	lane.path.add_point(at - Vector2(120, 0))
	lane.path.add_point(at + Vector2(120, 0))
	lane.length = lane.path.get_baked_length()
	var trip := game.traffic._spawn([lane, 120.0, at], true, true, Rect2(), Sedan)
	if not trip:
		push_error("Could not spawn test traffic car")
		quit(1)
		return
	var car := trip.car
	car.global_position = door - Vector2(0, 55)
	car.heading = 6
	game._board_vehicle(car, true)
	check(app.registry.can_enter(id) and not app.registry.owns(car), "Unregistered traffic car can enter a purchased garage")
	car.condition.take_damage(9)
	var health := car.condition.health
	car.fuel_fraction = 0.62
	car.upgrade_levels = Vector4i(1, 0, 0, 0)
	game._toggle_vehicle()
	check(not game._driving and car.stored_garage == id and app.registry.parked.get(id) == car, "Park on exit into owned garage")
	check(not app.registry.owns(car) and not game.traffic.trips.has(car), "Storing removes traffic cleanup without granting registration")
	car.condition.take_damage(100000)
	check(car.condition.health == health, "Stored car is protected")
	check(game.minimap.markers.occupied_garages.has(game.minimap.places.locations[game.minimap._garage_indices[id]]) and game.minimap._personal_positions == PackedVector2Array([game.get_node("Objects/StarterCar").global_position]), "Occupied garage and personal bicycle are both marked")
	var second := game.get_node("Objects/StarterCar") as VehicleChassis
	check(app.registry.owns(second), "Starter bicycle is already registered")
	second.global_position = door - Vector2(0, 15)
	check(not app.registry.store(second, id), "Occupied bay cannot be overwritten")
	second.global_position = door + Vector2(1700, 0)
	game.free()
	start()
	check(app.registry.deeds == [id] and app.registry.wallet.balance == 985_500, "Ownership and purchase balance survive restart")
	check_personal_legend(id)
	check(app.registry.next_garage_price() == 40_000, "Restart preserves the next price tier")
	car = app.registry.parked.get(id)
	check(car and car.condition.health == health and is_equal_approx(car.fuel_fraction, 0.62) and car.upgrade_levels.x == 1, "Restore parked vehicle and its condition")
	var pin := game.minimap.places.locations[game.minimap._garage_indices[id]]
	check(app.registry._vehicles.size() == 2 and not app.registry.owns(car), "Traffic car restored once and still unregistered")
	check(game.minimap.markers.occupied_garages.get(pin) == false, "Parked unregistered car has grey garage marker")
	game.player.global_position = door + Vector2(0, 25)
	game._open_phone()
	await frames(40)
	tap(Vector2(90, 143))
	await frames(25)
	tap(Vector2(70, 110))
	tap(Vector2(70, 246))
	await frames(45)
	check(game.minimap.expanded and game.minimap.legend.selected_place == game.minimap._garage_indices[id], "View the purchased garage on the full map")
	await capture("estate_unregistered_map_in_game.png", "--capture-unregistered")
	game.minimap.toggle()
	game.player.global_position = car.global_position + car.door_offset()
	var interact := InputEventAction.new()
	interact.action = &"interact_vehicle"
	interact.pressed = true
	game._unhandled_input(interact)
	check(game._driving and game.car == car and app.registry.parked.is_empty(), "Retrieve original car with normal boarding input")
	check(game.minimap.markers.occupied_garages.is_empty() and game.minimap._unregistered_positions.has(car.global_position), "Retrieved unregistered car has a grey map marker")
	check(app.registry.register(car) and not app.registry.register(car), "Register the same vehicle once")
	check(app.registry._vehicles.size() == 2 and game.minimap._unregistered_positions.is_empty() and game.minimap._personal_positions.has(car.global_position), "Registration changes the marker without duplicating the car")
	wallet = app.registry.wallet
	wallet.collect(2000000)
	var prices := [15_000, 40_000, 90_000, 165_000, 265_000, 390_000]
	for key: String in Estate.LISTINGS:
		if key != id:
			var entrance: Vector2 = Estate.LISTINGS[key].door
			car.global_position = entrance + Vector2(0, 16)
			car.heading = 6
			game.player.global_position = car.global_position
			game.camera.reset_smoothing()
			game.camera.force_update_scroll()
			game.get_node("SceneryChunks").update_view()
			await frames(90)
			var barrier: CollisionShape2D = game.get_node("Objects/" + key + "/RollerDoor/Barrier")
			check(not barrier.disabled, "Locked entrance at " + key)
			var expected := wallet.purchase_price(prices[app.registry.deeds.size()])
			var before := wallet.balance
			check(app.registry.next_garage_price() == expected, "Quote for " + key)
			check(app.registry.buy_garage(key) and before - wallet.balance == expected, "Exact debit for " + key)
			await frames(70)
			check(barrier.disabled, "Open the correct entrance at " + key)
			car.global_position = entrance - Vector2(0, 44)
			game._toggle_vehicle()
			check(not game._driving and car.stored_garage == key, "Park in " + key)
			var location := game.minimap.places.locations[game.minimap._garage_indices[key]]
			check(game.minimap.markers.occupied_garages.get(location) == true, "Registered vehicle uses the turquoise garage marker")
			game._board_vehicle(car, true)
			check(game._driving and car.stored_garage.is_empty(), "Take car from " + key)
	check(app.registry.deeds.size() == Estate.LISTINGS.size(), "All map garages purchasable")
	var moved := "CivicGarage"
	car.global_position = Vector2(Estate.LISTINGS[moved].door) - Vector2(0, 52)
	game._toggle_vehicle()
	check(car.stored_garage == moved, "Save a car in the relocated garage")
	car.global_position = Vector2(472, 5198) # Bay centre in the earlier map.
	check(app.registry.save(), "Write the previous map's parked position")
	var legacy := ConfigFile.new()
	check(legacy.load(save_path) == OK, "Open the saved garage records")
	var records: Array = legacy.get_value("garage", "vehicles")
	for record: Dictionary in records:
		record.erase("garage_door")
	legacy.set_value("garage", "vehicles", records)
	check(legacy.save(save_path) == OK, "Use the garage record format from before relocation")
	game.free()
	start()
	car = app.registry.parked.get(moved)
	check(car != null and app.registry.Garages.bay_at(car.global_position) == moved, "Move the saved car into the new bay")
	check(car and app.registry.owns(car) and car.condition.health == health and car.upgrade_levels.x == 1, "Relocation preserves registration and condition")
	check(app.registry.deeds.size() == Estate.LISTINGS.size(), "Relocation retains all garage deeds")
	game.free()
	DirAccess.remove_absolute(save_path)
	if not failed:
		print("All estate listings, purchases, secure parking, map actions and restart passed")
	quit(int(failed))
