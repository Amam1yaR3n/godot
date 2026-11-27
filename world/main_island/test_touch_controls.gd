extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_touch_controls.gd.

const Game := preload("res://world/main_island/island_game.gd")
var game: Game
var failures := 0


func _initialize() -> void:
	call_deferred("_run")


func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)


func finger(index: int, point: Vector2, pressed: bool, canceled := false) -> void:
	var event := InputEventScreenTouch.new()
	event.index = index
	event.position = point
	event.pressed = pressed
	event.canceled = canceled
	root.push_input(event, true)


func drag(index: int, point: Vector2) -> void:
	var event := InputEventScreenDrag.new()
	event.index = index
	event.position = point
	root.push_input(event, true)


func tap(index: int, point: Vector2) -> void:
	finger(index, point, true)
	finger(index, point, false)


func frames(count: int) -> void:
	for i in count:
		await physics_frame


func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.get_node("Traffic")._rng.seed = 1952
	root.add_child(game)
	current_scene = game
	await frames(4)
	var hud := game.touch
	var left := hud._move_center()
	var right := hud._aim_center()
	var start := game.player.global_position
	finger(3, left, true)
	drag(3, left + Vector2.LEFT * 16)
	finger(7, right + Vector2(4, 2), true)
	var aim_start := right + Vector2(4, 2)
	drag(7, aim_start + Vector2.RIGHT * 15)
	await frames(4)
	check(hud.visible and hud.movement.length() < 0.6 and not game._full_speed(), "Partial stick walks")
	check(game.player.global_position.x < start.x and game.aim_cursor.visible and game.player.facing == CharacterRig.Facing.RIGHT, "Move left while aiming right")
	var rounds: int = game._rounds[game.REVOLVER]
	check(rounds == game.CYLINDER_CAPACITY, "Inner aim radius does not fire")
	drag(3, left + Vector2.LEFT * 42)
	check(game._full_speed(), "Outer movement radius sprints")
	drag(7, aim_start + Vector2.RIGHT * 36)
	await frames(32)
	drag(7, aim_start + Vector2.RIGHT * 26)
	drag(7, aim_start + Vector2.RIGHT * 32)
	check(game._rounds[game.REVOLVER] == rounds - 1, "Outer hold and hysteresis do not repeat a semi-auto shot")
	drag(7, aim_start + Vector2.RIGHT * 16)
	drag(7, aim_start + Vector2.RIGHT * 36)
	check(game._rounds[game.REVOLVER] == rounds - 2, "Return to the inner ring rearms the trigger")
	finger(7, right, false, true)
	check(hud.aim_finger < 0 and hud.move_finger == 3 and not hud.firing, "Canceled aim releases only the right finger")
	tap(4, game.minimap.get_rect().get_center())
	check(paused and hud.move_finger < 0, "Opening the map pauses and clears held movement")
	tap(4, right)
	check(not paused and not hud.firing, "Closing the map does not fire")
	tap(5, hud._ammo_rect().get_center())
	check(game._reload != null, "Ammo button starts reload")
	finger(5, hud._weapon_rect().get_center(), true)
	await frames(24)
	check(hud._menu, "Holding the weapon opens the picker")
	var choice := hud._choice_rect(2).get_center()
	drag(5, choice)
	finger(5, choice, false)
	check(game._equipped == game.UZI and not hud._menu, "Slide and release selects the Uzi")
	finger(7, right, true)
	drag(7, right + Vector2.RIGHT * 35)
	await frames(24)
	check(game._rounds[game.UZI] <= game.UZI_CAPACITY - 3, "Automatic fire repeats while held")
	finger(7, right, false)
	tap(5, hud._punch_center())
	check(game.actions.current == game.ActionPoses.Action.MELEE, "Fist starts melee")
	await frames(60)

	var vehicle: Game.DrivableVehicle = game.traffic.trips.keys().front()
	game.player.global_position = vehicle.exit_position(game.player, game._player_bounds)
	game._update_interaction_hint(vehicle)
	game._update_touch_hud()
	var button := hud._context_center()
	check(hud._context == "抢车", "Occupied car offers struggle")
	tap(6, button)
	check(game._struggle != null and hud._context_center() == button and hud._progress >= 0, "Same button starts struggle")
	for i in 5:
		tap(6, button)
	check(game._driving and game._struggle == null and hud._context == "下车", "Same-position taps win and restore driving controls")
	var car_start := vehicle.global_position
	finger(3, left, true)
	drag(3, left + Vector2.from_angle(vehicle.heading * TAU / 8) * 34)
	await frames(42)
	check(vehicle.global_position.distance_to(car_start) > 2.0, "Stick drives the claimed car")
	finger(3, left, false)
	tap(6, button)
	check(not game._driving and hud._combat, "Exit returns to on-foot controls")
	var tipper = game.get_node("Objects/TipperTruck")
	game._board_vehicle(tipper, true)
	await frames(2)
	check(hud._operation == "卸货", "Stopped loaded truck offers unloading")
	tap(5, hud._punch_center())
	check(tipper._clock >= 0 and hud._operation.is_empty(), "Truck starts unloading and hides operation")
	await frames(90)
	check(not tipper.loaded and hud._operation == "装货", "Empty truck offers loading at its loading bay")
	tap(5, hud._punch_center())
	check(tipper.loaded, "Tap loads the truck")
	tap(5, button)
	await frames(35)
	var item = preload("res://characters/items/everyday/Apple.tscn").instantiate()
	item.position = game.player.position
	game.get_node("Objects").add_child(item)
	await frames(3)
	check(hud._context == "拿起" + item.item_name, "Nearby item has priority over vehicle")
	tap(5, button)
	check(game._held_item == item and hud._context == item.use_label, "Pick up switches button to use")
	tap(5, button)
	await frames(65)
	check(game._held_item == null, "Using the fruit finishes")
	var seat := Marker2D.new()
	game.add_child(seat)
	seat.add_to_group(&"planter_seats")
	game.player.position = start
	seat.position = start
	for car: Game.DrivableVehicle in get_nodes_in_group(&"drivable_vehicles"):
		if car.door_distance(start) <= car.BOARDING_DISTANCE:
			car.position += Vector2(150, 0)
	await frames(3)
	check(hud._context == "坐下", "Nearby seat offers sitting")
	tap(5, button)
	check(game._seated and hud._context == "起身", "Sit switches button to stand")
	tap(5, button)
	check(not game._seated, "Stand returns to walking")
	game.queue_free()
	await process_frame
	await process_frame
	print("Touch control failures: ", failures)
	quit(int(failures > 0))
