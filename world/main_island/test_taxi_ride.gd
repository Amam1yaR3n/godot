extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
var game: Game
var failed := false


func _initialize() -> void:
	run.call_deferred()


func frames(count: int) -> void:
	for i in count:
		await process_frame


func check(ok: bool, detail: String) -> bool:
	if not ok:
		push_error(detail)
		failed = true
	return ok


func tap_phone(point: Vector2) -> void:
	var phone := game.get_node("PlayerPhone")
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = down
		event.position = phone.handset.get_global_transform_with_canvas() * point
		phone._input(event)


func tap_map(point: Vector2) -> void:
	for down in [true, false]:
		var event := InputEventScreenTouch.new()
		event.index = 1
		event.position = game.minimap.get_global_transform_with_canvas() * point
		event.pressed = down
		game.minimap._input(event)


func interact() -> void:
	var event := InputEventAction.new()
	event.action = "interact_vehicle"
	event.pressed = true
	game._unhandled_input(event)


func run() -> void:
	seed(465)
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = "user://ride_test_%d.cfg" % OS.get_process_id()
	game.get_node("Traffic")._rng.seed = 465
	game.get_node("Pedestrians").population_seed = 465
	root.add_child(game)
	current_scene = game
	game.player.global_position = Vector2(-10756, 9335)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	game.get_node("StreetEvening").apply_hour(15.5)
	var map := game.minimap
	var ride := game.taxi
	var app := ride.app
	var goal := Vector2(4533, -1191)
	await frames(35)
	var place: int = map.places.place_names.find("社区诊所")
	if not check(place >= 0, "Clinic waypoint exists"):
		quit(1)
		return
	map.legend.destination = place
	map.legend.destination_changed.emit()
	game._open_phone()
	await frames(25)
	var apps = game.get_node("PlayerPhone").apps
	tap_phone(apps._slot_center(apps.HOME_APPS.find(apps.RIDE)))
	await frames(32)
	check(app.visible and app.waypoint == map.waypoint() and app.target(app.PRIMARY.get_center()) == app.BOOK, "Existing waypoint is available in the app")
	var direct := "--existing-waypoint" in OS.get_cmdline_user_args()
	if direct:
		goal = map.waypoint()
		tap_phone(app.PRIMARY.get_center())
	else:
		tap_phone(app.SECONDARY.get_center())
	await frames(30)
	if not direct:
		check(map.expanded and map.ride_picker, "Picker opened from phone")
		var chart := map._overview_rect()
		tap_map(chart.position + Vector2(3, 3))
		check(not map.ride_pin.is_finite() and ride.trip == null, "Sea tap cannot dispatch")
		tap_map(chart.position + (goal - map._world_bounds.position) / map._world_bounds.size * chart.size)
		check(map.ride_pin.distance_to(goal) < 1.0 and ride.trip == null, "Land tap waits for confirmation")
		await frames(30)
		tap_map(map._picker_button(1).get_center())
	if not check(ride.trip != null, "Confirmed order dispatched"):
		quit(1)
		return
	var original_trip := ride.trip
	ride._request(goal)
	check(ride.trip == original_trip, "Duplicate taxi request keeps the driver")
	var service := game.takeaway
	service.refresh()
	service.change("棕榈药房", "pocket_focus", 1)
	var cash := service.wallet.balance
	check(service.checkout().is_empty() and service.wallet.balance < cash and service.pending(), "A ride and one paid delivery can coexist")
	check(service.checkout() == "外卖配送中" and ride.trip == original_trip, "A second delivery and a second ride are independently blocked")
	var cab := ride.trip.car
	var view := root.get_canvas_transform().affine_inverse() * root.get_visible_rect()
	check(not view.grow(65).has_point(cab.global_position), "Whole taxi spawns off camera")
	# The map may be zoomed or dragged before confirmation. Validate the world target.
	check(ride.destination.distance_to(goal) < 1.0, "Confirmed destination preserved")
	var early := "--meet-early" in OS.get_cmdline_user_args()
	if early:
		var meeting := cab.exit_position(game.player, game._player_bounds)
		check(meeting.is_finite() and meeting.distance_to(ride.trip.taxi_stop) > 64, "Meet the driver before the pickup stop")
		game.player.global_position = meeting
		check(ride.can_board(), "Approaching cab accepts passenger input immediately")
	for i in 4200:
		await physics_frame
		if ride.phase != ride.Phase.APPROACH:
			break
	if not check(ride.phase == ride.Phase.WAIT, "Taxi reaches nearest available stop"):
		quit(1)
		return
	check((ride.can_board() or cab.position.distance_to(ride.trip.taxi_stop) <= 6) and map.taxi_location.is_finite(), "Parked at customer or pickup point with live marker")
	if early:
		check(ride._met_en_route and cab.position.distance_to(ride.trip.taxi_stop) > 64, "Cab stops for the player en route")
	check(ride.board_by > Time.get_unix_time_from_system(), "Boarding deadline begins on arrival")
	if "--leave" in OS.get_cmdline_user_args():
		# Keep the customer near their delivery while they walk away from the early cab.
		var delivery_point: Vector2 = service.wallet.delivery.pickup_point
		var toward_delivery := cab.position.direction_to(delivery_point)
		game.player.global_position = cab.position + toward_delivery * (game.PICKUP_RADIUS + 2)
		game._check_orders()
		check(ride.phase == ride.Phase.IDLE and not map.taxi_location.is_finite(), "Leaving the pickup cancels the cab")
		check(not service.order_status().is_empty(), "Nearby delivery survives ride cancellation")
		var path := game.vehicle_registry.save_path
		game.free()
		DirAccess.remove_absolute(path)
		quit(int(failed))
		return
	if "--timeout" in OS.get_cmdline_user_args():
		game._open_phone()
		await frames(32)
		tap_phone(apps._slot_center(apps.HOME_APPS.find(apps.RIDE)))
		await frames(32)
		check(paused and app.pending and not app.available, "Waiting ride can only be canceled")
		ride.board_by = Time.get_unix_time_from_system() - 1
		await game._order_clock.timeout
		await process_frame
		check(ride.phase == ride.Phase.IDLE and not map.taxi_location.is_finite() and not original_trip.waiting_for_crew, "Expired ride releases the cab and clears its marker")
		check(app.available and not app.pending and not service.order_status().is_empty(), "Taxi timeout unlocks ride booking without canceling the delivery")
		var path := game.vehicle_registry.save_path
		game.free()
		DirAccess.remove_absolute(path)
		print("Taxi timeout and order exclusion passed: ", not failed)
		quit(int(failed))
		return
	await frames(25)
	for i in 200:
		if ride.can_board():
			break
		game.touch.move_finger = 1
		game.touch.movement = game.player.position.direction_to(cab.position)
		await physics_frame
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	interact()
	check(ride.passenger() and not game._driving, "Board as passenger")
	check(ride.board_by == 0 and ride.passenger(), "Boarding ends the timeout")
	for i in 260:
		await physics_frame
		if ride.phase == ride.Phase.ARRIVED:
			break
	check(ride.phase == ride.Phase.ARRIVED and cab.position.distance_to(goal) < 250, "Camera and cab arrive at the selected district")
	await frames(28)
	var parked := cab.position
	interact()
	check(game.player.visible and not ride.passenger() and not map.taxi_location.is_finite(), "Exit restores player and removes ride blip")
	await frames(110)
	check(cab.position.distance_to(parked) > 50, "Cab rejoins traffic after exit")
	if DisplayServer.get_name() == "headless":
		map.toggle()
		tap_map(map._picker_button(1).get_center())
		var rect := map._overview_rect()
		tap_map(rect.position + (goal - map._world_bounds.position) / map._world_bounds.size * rect.size)
		tap_map(map._picker_button(1).get_center())
		check(not map.expanded and map.land_waypoint and map.waypoint().distance_to(goal) < 1 and not ride.trip, "Set a free waypoint without booking")
		map.choose_ride_destination()
		tap_map(map._picker_button(0).get_center())
		check(not map.expanded and map.waypoint().distance_to(goal) < 1, "Cancel preserves waypoint")
		map.toggle()
		tap_map(map._picker_button(map.MapButton.CLEAR_DESTINATION).get_center())
		check(map.expanded and not map.waypoint().is_finite() and not map.land_waypoint,
				"Clear destination removes the saved pin and keeps the map open")
		check(not map._picker_button(map.MapButton.CLEAR_DESTINATION).has_area(), "Clear button disappears with the pin")
		map.toggle()
	print("arrival ", parked, " depart ", cab.position, " player ", game.player.position, " passed ", not failed)
	var path := ProjectSettings.globalize_path(game.vehicle_registry.save_path)
	game.free()
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(path)
	quit(1 if failed else 0)
