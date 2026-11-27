extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_traffic.gd.

const Game := preload("res://world/main_island/island_game.gd")
const Vehicle := preload("res://vehicles/hatchback/drivable_hatchback.gd")

var game: Game
var failed := false


func _initialize() -> void:
	call_deferred("_run")


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func tick(frames: int) -> void:
	for i in frames:
		await physics_frame


func key(pressed: bool, echo := false) -> void:
	var event := InputEventKey.new()
	event.keycode = KEY_E
	event.physical_keycode = KEY_E
	event.pressed = pressed
	event.echo = echo
	root.push_input(event)


func tap() -> void:
	key(true)
	key(false)


func click_at(point: Vector2) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = point
	event.pressed = true
	root.push_input(event, true)
	event.pressed = false
	root.push_input(event, true)


func approach(car: Vehicle) -> void:
	game.player.position = car.exit_position(game.player, game._player_bounds)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()


func check_cruiser_driver() -> void:
	# This fleet seed selects an occupied cruiser at the first surveyed lane.
	game.traffic._rng.seed = 36
	var lane = game.traffic._lanes[0]
	var point: Vector2 = lane.path.sample_baked(600)
	if not game.traffic._spawn([lane, 600, point]):
		check(false, "The cruiser could not spawn on the test lane")
		return
	var car: Vehicle = game.traffic.trips.keys().back()
	var cabin := car.driver_view as Game.Traffic.CruiserDriver
	check(cabin != null, "Expected a cruiser from the seeded traffic fleet")
	if not cabin:
		return
	var officer := cabin.officer
	var passenger := cabin.passenger
	var seated := cabin.texture
	var appearance := officer.fall_parts_texture
	approach(car)
	game._board_vehicle(car)
	game._finish_struggle(false)
	check(cabin.officer == officer and cabin.texture == seated, "Lost struggle replaced the police driver")
	await tick(36)
	approach(car)
	var witness: CharacterRig = preload("res://characters/crowd/Resident.tscn").instantiate()
	witness.position = car.position + car.position.direction_to(game.player.position) * 65
	game.get_node("Objects").add_child(witness)
	game._board_vehicle(car)
	game._finish_struggle(true)
	var walkers: Array = game.get_node("Pedestrians").active.filter(func(w): return w.actor == officer)
	var reports: Dictionary = game.get_node("Wanted").reports
	var call = reports.get(witness.get_node("Combat").get_instance_id())
	check(call != null and call.severity == 2 and call.delay >= 2.0 and call.delay <= 4.0,
			"A witness reports a successful carjacking as a two-star crime after a delay")
	check(not reports.has(officer.get_node("Combat").get_instance_id()), "The expelled driver is excluded as a witness")
	check(walkers.size() == 1 and officer.ejecting(), "Cruiser ejected a different NPC")
	check(not walkers.is_empty() and walkers[0].is_officer and walkers[0].appearance_seed == officer.appearance_seed
		and officer.fall_parts_texture == appearance, "Expelled officer lost their identity")
	if passenger:
		check(passenger.is_inside_tree() and passenger.ejecting() and not cabin.passenger
			and not reports.has(passenger.get_node("Combat").get_instance_id()), "The passenger also exits the stolen cruiser")
	check(cabin.texture != null and cabin.texture != seated and cabin.officer == null, "Police driver remained inside after transfer")
	game._leave_vehicle(car.exit_position(game.player, game._player_bounds))


func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.get_node("Traffic")._rng.seed = 1952
	game.get_node("Pedestrians").population_seed = 1803
	root.add_child(game)
	await tick(4)
	var starts := {}
	for car: Vehicle in game.traffic.trips:
		starts[car] = car.position
	check(starts.size() >= 2, "Starting street has moving traffic")
	await tick(60)
	var target: Vehicle
	for car: Vehicle in starts:
		if is_instance_valid(car) and car.position.distance_to(starts[car]) > 40:
			target = car
			break
	check(target != null, "Drivers actually advance along the street")
	if not target:
		quit(1)
		return

	approach(target)
	tap()
	var start := target.position
	check(game._driving and not game.player.visible and game._struggle != null, "Boarding starts the struggle inside the car")
	var meter := game._vehicle_key
	check(meter.visible and meter.frame > 0 and not game.vehicle_hint.visible, "The ring replaces the corner hint")
	var roof := target.get_global_transform_with_canvas() * Vector2(0, -target.body_extents[target.heading].y)
	check(meter.position.distance_to(roof) < 6, "The ring follows the contested car's roof")
	var initial := game._progress
	key(true, true)
	key(false)
	click_at(Vector2.ZERO)
	check(game._progress == initial, "Key repeat and clicks away from the ring do not advance it")
	click_at(meter.get_global_transform_with_canvas() * meter.RING_CENTER)
	check(is_equal_approx(game._progress, initial + game.PROGRESS_PER_TAP), "Clicking the ring adds one step")
	var filled := game._progress
	await tick(12)
	check(game._progress < filled and game._progress > initial, "Progress continuously drains between presses")
	tap()
	check(game._progress > filled, "A fresh E press adds progress")
	await tick(220)
	check(not game._driving and game.player.visible and game._struggle == null, "Timeout ejects the player")
	check(not game.traffic.trips[target].claimed, "Failed attempt leaves the driver in control")
	await tick(58)
	check(target.position.distance_to(start) > 20, "NPC drives away after a failed attempt")

	approach(target)
	tap()
	check(game._struggle != null, "The occupied car can be contested again")
	start = target.position
	var driver_seed: int = game.traffic.trips[target].driver_seed
	for i in 8:
		if not game._struggle:
			break
		tap()
		await tick(3)
	check(game._driving and game.traffic.trips[target].claimed and not game._struggle, "Winning transfers control")
	check(not meter.visible, "The meter disappears when the struggle ends")
	check(target.position.is_equal_approx(start), "Traffic AI yields the claimed car")
	var expelled
	for walker in game.get_node("Pedestrians").active:
		if walker.appearance_seed == driver_seed:
			expelled = walker.actor
			break
	check(expelled != null, "The driver joins the resident population")
	if expelled:
		var combat = expelled.get_node("Combat")
		var door: Vector2 = expelled.position
		await tick(32)
		check(combat.health == combat.max_health and not combat.fallen(), "Ejection preserves health and consciousness")
		check(expelled.position.distance_to(door) > 4, "The driver is visibly tossed out")

	await tick(32)
	tap()
	check(not game._driving and game.player.visible, "Player can leave the stolen car")
	tap()
	check(game._driving and game._struggle == null, "Reboarding the empty car skips the QTE")
	tap()
	game.player.position += Vector2(2500, 0)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	await tick(220)
	check(not is_instance_valid(target), "Abandoned traffic is recycled outside the camera")
	check(game.traffic.trips.size() <= game.traffic.MAX_MOVING, "Traffic stays bounded after travel")

	await check_cruiser_driver()
	await tick(36)
	approach(game.get_node("Objects/StarterCar"))
	tap()
	check(game._driving and game._struggle == null, "Originally parked cars retain normal boarding")
	if not failed:
		print("Traffic driving, ownership, QTE outcomes and offscreen recycling passed.")
	quit(int(failed))
