extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Phone := preload("res://ui/phone/player_phone.gd")
const Scan := preload("res://ui/phone/vehicle_scan.gd")
var failed := false
var phone: Phone
var scan: Scan


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, detail: String) -> void:
	if not ok:
		push_error(detail)
		failed = true


func frames(count: int) -> void:
	for i in count:
		await process_frame


func tap(at: Vector2) -> void:
	for down in [true, false]:
		var touch := InputEventScreenTouch.new()
		touch.index = 2
		touch.pressed = down
		touch.position = at
		phone._input(touch)


func action(name: StringName) -> void:
	var event := InputEventAction.new()
	event.action = name
	event.pressed = true
	phone._input(event)


func launch() -> void:
	var apps := phone.apps
	var icon := apps._slot_center(apps.HOME_APPS.find(apps.SCAN))
	tap(phone.handset.get_global_transform_with_canvas() * icon)
	await frames(35)
	for i in 500:
		if not scan.is_processing():
			break
		await process_frame


func capture(filename: String) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Native game render size")
		check(frame.save_png("res://ui/phone/art/" + filename + ".png") == OK, "Save scanner preview")


func run() -> void:
	var game: Game = load("res://world/IslandGame.tscn").instantiate()
	var path := "user://scan_test_%d.cfg" % OS.get_process_id()
	game.vehicle_registry.save_path = path
	root.add_child(game)
	current_scene = game
	phone = game.get_node("PlayerPhone")
	scan = phone.scanner
	var taxi := game.get_node("Objects/IslandTaxi") as VehicleChassis
	var queued := game.get_node("Objects/IslandTaxiQueue") as VehicleChassis
	game.player.global_position = taxi.global_position + Vector2(85, 35)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("StreetEvening").apply_hour(12.0)
	await frames(75)
	var zoom := game.camera.zoom
	game._open_phone()
	await frames(40)
	var hour: float = game.get_node("StreetEvening").hour
	var at := taxi.global_position
	var normal_rate := Engine.time_scale
	await launch()
	check(Engine.time_scale == 0.0 and paused and scan.visible and not phone.shade.visible, "Launcher opens a frozen full-screen scan")
	check(game.camera.zoom.x < zoom.x and scan._cars.has(taxi) and scan._cars.has(queued), "Wide camera indexes street vehicles")
	check(not scan._cars.has(game.get_node("Objects/StarterCar")), "Off-screen vehicle excluded")
	check(taxi.global_position == at and game.get_node("StreetEvening").hour == hour, "World stays frozen during camera motion")
	if scan._cars.size() >= 2 and scan._cars.has(taxi):
		action(&"ui_right")
		var current := scan._selected
		action(&"ui_right")
		check(scan._selected == (current + 1) % scan._cars.size(), "Cycle through overlapping targets")
		var index := scan._cars.find(taxi)
		tap(scan.get_global_transform_with_canvas() * scan._frames[index].get_center())
		check(scan._selected == index, "Touch locks the tapped vehicle")
		check(scan._tier == Scan.Names.Tier.ORDINARY, "Taxi shows the ordinary tier and no tracker")
		await frames(15)
		await capture("vehicle_scan_in_game")
	action(&"ui_cancel")
	check(Engine.time_scale == normal_rate and paused and not scan.visible and phone.shade.visible and game.camera.zoom == zoom, "Back restores launcher and camera")
	game.get_node("StreetEvening").apply_hour(22.0)
	var special: VehicleChassis = preload("res://vehicles/hell_cycle/HellCycle.tscn").instantiate()
	game.get_node("Objects").add_child(special)
	special.global_position = taxi.global_position - Vector2(0, 108)
	special.heading = 5
	var roadster: VehicleChassis = preload("res://vehicles/roadster/Roadster.tscn").instantiate()
	var luxury: VehicleChassis = preload("res://vehicles/bugatti_chiron/BugattiChiron.tscn").instantiate()
	game.get_node("Objects").add_child(roadster)
	game.get_node("Objects").add_child(luxury)
	roadster.global_position = taxi.global_position + Vector2(82, -55)
	luxury.global_position = taxi.global_position + Vector2(165, -55)
	# Only the rear of this car enters the wide view.
	var edge: VehicleChassis = preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate()
	game.get_node("Objects").add_child(edge)
	var center := game.camera.get_screen_center_position()
	edge.global_position = center + Vector2(scan.size.x / (zoom.x * 0.58 * 2) + 12, 0)
	edge.heading = 0
	await launch()
	check(scan._cars.has(edge), "Partly visible car with an off-screen origin is selectable")
	for car: VehicleChassis in [roadster, luxury]:
		var index := scan._cars.find(car)
		check(index >= 0, "Tracker-equipped vehicle is selectable")
		if index >= 0:
			scan._select(index)
			check(scan._tier == (Scan.Names.Tier.ADVANCED if car == roadster else Scan.Names.Tier.LUXURY), "Tracker tier follows the selected model")
	var special_index := scan._cars.find(special)
	check(special_index >= 0, "Special vehicle included")
	if special_index >= 0:
		tap(scan.get_global_transform_with_canvas() * scan._frames[special_index].get_center())
		check(scan._selected == special_index, "Lock special vehicle")
		check(scan._tier < 0, "Special vehicle has no tier row")
		await frames(15)
		await capture("vehicle_scan_night_in_game")
	action(&"ui_cancel")
	for car: VehicleChassis in get_nodes_in_group(&"scannable_vehicles"):
		car.hide()
	await launch()
	check(scan.visible and scan._cars.is_empty() and not scan.portrait.visible, "Empty scan is usable")
	action(&"ui_right")
	action(&"toggle_phone")
	await frames(40)
	check(not paused and not phone.visible and game.get_node("HUD").visible and game.camera.zoom == zoom, "Close phone restores normal play")
	game.free()
	DirAccess.remove_absolute(path)
	if not failed:
		print("Vehicle scan launcher, freeze, zoom, visible targets, touch, navigation and restoration passed")
	quit(int(failed))
