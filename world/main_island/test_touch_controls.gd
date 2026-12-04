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


func check_bullet_time() -> void:
	var previous_audio_speed := AudioServer.playback_speed_scale
	AudioServer.playback_speed_scale = 0.9
	var effect := game._focus_effect
	var hud := game.touch
	var meter := hud._vitals.focus_touch_rect().get_center()
	var stick := hud._aim_center()
	tap(4, meter)
	check(Engine.time_scale == 1.0 and not effect.visible and not effect._entry.playing, "Focus requires aim before playing its entry cue")
	finger(7, stick, true)
	drag(7, stick + Vector2.RIGHT * 16)
	tap(4, meter)
	check(is_equal_approx(Engine.time_scale, game.BULLET_TIME_SCALE), "Focus slows the world")
	check(is_equal_approx(AudioServer.playback_speed_scale, 0.9 * game.BULLET_TIME_SCALE), "World audio slows from its current playback rate")
	check(is_equal_approx(AudioServer.playback_speed_scale * effect._entry.pitch_scale, 0.9 * effect.ENTRY_SPEED), "Focus entry plays its slower audible pitch sweep")
	check(effect.visible and effect._entry.playing, "Entry starts the world grade and its one-shot together")
	var world_timer := create_timer(2.0, false, true)
	await frames(60)
	check(absf(world_timer.time_left - (2.0 - game.BULLET_TIME_SCALE)) < 0.02, "One real second advances world timers at the reduced rate")
	check(absf(game.vitals.focus - (game.vitals.BASE_CAP - game.vitals.FOCUS_DRAIN)) < 0.3, "Focus drains in real seconds")
	await process_frame
	var centered := game.player.get_global_transform_with_canvas() * game.player.aim_center
	drag(7, stick + Vector2.UP * 16)
	await process_frame
	var cursor := game.aim_cursor.get_global_transform_with_canvas().origin
	check(cursor.distance_to(centered + Vector2.UP * 84.0) < 1.0, "Touch reticle reaches the new aim point in slow motion")
	tap(4, meter)
	check(Engine.time_scale == 1.0 and game._aim_held(), "Second tap exits while aim stays held")
	tap(4, meter)
	finger(7, stick, false)
	check(Engine.time_scale == 1.0, "Releasing aim restores world speed")
	finger(7, stick, true)
	drag(7, stick + Vector2.RIGHT * 16)
	tap(4, meter)
	game.minimap.toggle()
	check(is_equal_approx(AudioServer.playback_speed_scale, 0.9), "Pausing restores world audio after repeated entries")
	check(Engine.time_scale == 1.0 and not effect.visible and not effect._entry.playing, "Opening the map clears focus even during repeated entry")
	game.minimap.toggle()
	finger(7, stick, true)
	drag(7, stick + Vector2.RIGHT * 16)
	game.vitals.focus = 0.1
	tap(4, meter)
	await frames(2)
	check(Engine.time_scale == 1.0 and game.vitals.focus < 0.2, "Empty focus ends slow motion")
	await frames(60)
	check(is_equal_approx(AudioServer.playback_speed_scale, 0.9), "Depletion restores the prior audio rate")
	check(not effect.visible and not effect._entry.playing, "Focus depletion releases the grade and voice")
	check(absf(game.vitals.focus - game.vitals.FOCUS_RECOVERY) < 0.3, "Focus recovers while aiming without reactivating")
	var key := InputEventKey.new()
	key.physical_keycode = KEY_V
	key.pressed = true
	root.push_input(key, true)
	check(game._bullet_time, "V activates focus while aiming")
	finger(7, stick, false)
	check(is_equal_approx(AudioServer.playback_speed_scale, 0.9), "Releasing aim restores audio")
	AudioServer.playback_speed_scale = previous_audio_speed


func check_exhaustion() -> void:
	var vitals := game.vitals
	vitals.restore(0, vitals.stamina_cap)
	vitals.advance(1.0, true)
	vitals.advance(vitals.RECOVERY_DELAY + 0.5, false)
	check(is_equal_approx(vitals.stamina, vitals.BASE_CAP - vitals.SPRINT_DRAIN + vitals.STAMINA_RECOVERY * 0.5)
			and not vitals.exhausted, "Stopping early keeps normal recovery")
	vitals.advance(vitals.stamina / vitals.SPRINT_DRAIN + 0.01, true)
	check(vitals.exhausted and vitals.stamina == 0, "Spending the last stamina enters exhaustion")
	vitals.advance(vitals.RECOVERY_DELAY, false)
	check(vitals.stamina == 0, "Exhaustion respects the recovery delay")
	vitals.advance(1.0, false)
	check(is_equal_approx(vitals.stamina, vitals.EXHAUSTED_RECOVERY)
			and vitals.EXHAUSTED_RECOVERY < vitals.STAMINA_RECOVERY, "Exhaustion slows natural recovery")
	vitals.set_extra_capacity(0, 25)
	vitals.restore(0, vitals.BASE_CAP - vitals.stamina)
	var center := game.touch._move_center()
	finger(3, center, true)
	drag(3, center + Vector2.LEFT * (game.touch.RADIUS + 1))
	await frames(3)
	check(game._full_speed() and vitals.exhausted and vitals.stamina > vitals.BASE_CAP
			and not game.player._running, "Holding sprint walks until bonus capacity is also full")
	check(game.player.body.scale.y < 1.0, "Exhausted walker pants")
	vitals.set_extra_capacity(0, 0)
	check(not vitals.exhausted and vitals.stamina == vitals.stamina_cap, "Clipping to the new full cap clears exhaustion")
	await frames(3)
	check(game.player._running and vitals.stamina < vitals.stamina_cap and game.player.body.scale.y == 1.0,
			"Held sprint resumes with the normal pose at full stamina")
	finger(3, center, false)
	vitals.advance(20, true)
	vitals.restore(0, vitals.stamina_cap - 0.1)
	check(vitals.exhausted, "Even a near-full refill keeps the sprint lock")
	vitals.advance(vitals.RECOVERY_DELAY + 0.1, false)
	check(not vitals.exhausted and vitals.stamina == vitals.stamina_cap, "Natural recovery unlocks sprint at full stamina")


func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.parking_vacancy_ratio = 0.0
	game.get_node("Traffic")._rng.seed = 1952
	root.add_child(game)
	current_scene = game
	await frames(4)
	var hud := game.touch
	var left := hud._move_center()
	check(not game.minimap.get_rect().grow(hud.RADIUS).has_point(left), "Minimap clears the movement stick")
	check(game.vitals.extra_health == 0 and game.vitals.extra_stamina == 0, "Extra capacity starts inactive")
	var outside := left + Vector2.RIGHT * (hud.STICK_HIT_RADIUS + 8)
	finger(3, outside, true)
	drag(3, left)
	check(hud.move_finger < 0, "Starting outside the move pad preserves world input")
	finger(3, left, false)
	finger(3, left + Vector2.LEFT * 12, true)
	check(hud._move_center() == left and hud.movement.x < 0, "An off-center press uses the fixed movement origin")
	finger(3, left, false)
	var phone: TextureButton = game.get_node("HUD/PhoneButton")
	tap(5, phone.get_global_rect().get_center())
	check(paused and game.get_node("PlayerPhone").visible, "Bottom-left phone opens independently of the sticks")
	await frames(30)
	tap(5, left)
	await frames(24)
	check(not paused and not game.get_node("PlayerPhone").visible, "Closing the phone restores the HUD")
	var right := hud._aim_center()
	var start := game.player.global_position
	var camera_rest := game.camera.position
	finger(3, left, true)
	drag(3, left + Vector2.LEFT * 16)
	finger(7, right + Vector2(4, 2), true)
	var aim_start := right + Vector2(4, 2)
	check(hud.aim_direction.is_equal_approx(Vector2(4, 2).normalized()) and not hud.firing, "Aim uses the fixed center on contact")
	drag(7, aim_start + Vector2.RIGHT * 15)
	await frames(4)
	check(game.vitals.stamina == game.vitals.BASE_CAP, "Walking preserves stamina")
	check(hud.visible and hud.movement.length() < 0.6 and not game._full_speed(), "Partial stick walks")
	check(game.player.global_position.x < start.x and game.aim_cursor.visible and game.player.facing == CharacterRig.Facing.RIGHT, "Move left while aiming right")
	check(game.camera.position.x > camera_rest.x, "Camera looks toward aim while walking in the opposite direction")
	var rounds: int = game._rounds[game.PISTOL]
	check(rounds == 12, "Inner aim radius does not fire")
	drag(3, left + Vector2.LEFT * hud.RADIUS)
	drag(7, right + Vector2.RIGHT * hud.RADIUS)
	check(not game._full_speed() and not hud.firing and game._rounds[game.PISTOL] == rounds, "Both sticks stay in their inner mode on the rim")
	drag(3, left + Vector2.LEFT * (hud.RADIUS + 1))
	drag(7, right + Vector2.RIGHT * (hud.RADIUS + 1))
	check(game._full_speed() and hud.firing, "Both sticks engage one pixel outside")
	await frames(32)
	check(game.vitals.stamina < game.vitals.BASE_CAP, "Sprinting spends stamina")
	drag(7, right + Vector2.RIGHT * (hud.RADIUS + 8))
	check(game._rounds[game.PISTOL] == rounds - 1, "Holding outside does not repeat a semi-auto shot")
	drag(7, right + Vector2.RIGHT * hud.RADIUS)
	drag(3, left + Vector2.LEFT * hud.RADIUS)
	check(not hud.firing and hud.aim_direction == Vector2.RIGHT and not game._full_speed(), "Returning to the rim restores aim and walk")
	drag(7, right + Vector2.RIGHT * (hud.RADIUS + 1))
	check(game._rounds[game.PISTOL] == rounds - 2, "Crossing outside again fires a second shot")
	finger(7, right, false, true)
	check(hud.aim_finger < 0 and hud.move_finger == 3 and not hud.firing, "Canceled aim releases only the right finger")
	tap(4, game.minimap.get_rect().get_center())
	check(paused and hud.move_finger < 0, "Opening the map pauses and clears held movement")
	var legend := game.minimap.legend
	var rail := legend.position + Vector2.ONE * legend.ROW * 0.5
	tap(4, rail + Vector2.DOWN * legend.ROW)
	check(paused and legend.filtered_places != null, "Tapping a legend category filters the paused map")
	if legend.filtered_places:
		var row := legend.position + legend._panel().position + Vector2(14, legend.ROW * 1.5)
		tap(4, row)
		var tile := legend._tiles[0][0]
		check(legend.filtered_places.locations.size() == legend._counts[tile], "Legend entry shows its matching places")
		for place in legend.filtered_places.locations:
			check(int(place.z) == tile, "Legend entry excludes other icons")
	tap(4, rail)
	check(paused and legend.filtered_places == null and game.minimap._zoom >= game.minimap.DETAIL_ZOOM, "First legend button locates the player")
	var chart := game.minimap._overview_rect()
	var player_uv := (game.player.global_position - game.minimap._world_bounds.position) / game.minimap._world_bounds.size
	var marker := chart.position + chart.size * player_uv
	check(marker.distance_to(Vector2((game.minimap.size.x + legend.panel_right()) * 0.5, game.minimap.size.y * 0.5)) < 1, "Player centered beside legend")
	# Reopen at the overview to exercise pinch zoom across the detail threshold.
	game.minimap.toggle()
	game.minimap.toggle()
	var pivot := game.minimap.size * 0.5
	finger(4, pivot - Vector2(16, 0), true)
	finger(6, pivot + Vector2(16, 0), true)
	drag(4, pivot - Vector2(56, 0))
	drag(6, pivot + Vector2(56, 0))
	check(is_equal_approx(game.minimap._zoom, 3.5), "Pinch crosses the detail threshold")
	var chart_rect := game.minimap._overview_rect()
	check(chart_rect.get_center().distance_to(pivot) < 0.01, "Pinch keeps its midpoint anchored")
	finger(6, pivot + Vector2(56, 0), false)
	drag(4, pivot - Vector2(76, 0))
	finger(4, pivot - Vector2(76, 0), false)
	check(paused and game.minimap._overview_rect().position.distance_to(chart_rect.position + Vector2(-20, 0)) < 0.01,
			"Lifting one pinch finger continues panning and releasing both keeps the map open")
	finger(7, pivot, true)
	finger(7, pivot, false, true)
	check(paused, "A canceled contact does not close the map")
	tap(4, rail + Vector2.DOWN * legend.ROW)
	tap(4, legend.position + legend._panel().position + Vector2(14, legend.ROW * 1.5))
	var next_page := legend.position + legend._panel().end - Vector2(10, 12)
	tap(4, next_page)
	var store_row := legend.position + legend._panel().position + Vector2(30, legend.ROW * 1.5)
	tap(4, store_row)
	check(legend.selected_place >= 0 and legend._page == 1, "Second page selects a named branch")
	if legend.selected_place >= 0:
		var entry := game.minimap.places.locations[legend.selected_place]
		check(legend.filtered_places.locations == PackedVector3Array([entry]), "Store pin uses its own entrance")
		var uv := (Vector2(entry.x, entry.y) - game.minimap._world_bounds.position) / game.minimap._world_bounds.size
		var rect := game.minimap._overview_rect()
		var screen_point := rect.position + rect.size * uv
		check(game.minimap._zoom >= 6 and screen_point.x > legend.position.x + legend._panel().end.x and
				Rect2(Vector2.ZERO, game.minimap.size).has_point(screen_point), "Located entrance is visible beside the list")
	var destination_index := legend.selected_place
	if destination_index >= 0:
		var action := legend.position + legend._destination_button().get_center()
		tap(4, action)
		check(paused and legend.destination == destination_index, "Destination action pins the selected entrance")
		tap(4, action)
		check(legend.destination == -1, "Tapping cancel clears the destination")
		tap(4, action)
		tap(4, rail)
		check(legend.selected_place == -1 and legend.destination == destination_index, "Filtering preserves the destination")
	tap(4, right)
	check(legend.destination == destination_index, "Destination survives closing the map")
	check(not paused and not hud.firing, "Closing the map does not fire")
	tap(5, hud._ammo_rect().get_center())
	check(game._reload != null, "Ammo button starts reload")
	finger(5, hud._weapon_rect().get_center(), true)
	await frames(24)
	check(hud._menu, "Holding the weapon opens the picker")
	game.arsenal.wallet.collect(650)
	check(game.arsenal.buy_weapon(game.UZI), "Unlock a second picker entry at shop price")
	var choice := hud._choice_rect(1).get_center()
	drag(5, choice)
	finger(5, choice, false)
	check(game._equipped == game.UZI and not hud._menu, "Slide and release selects the Uzi")
	finger(7, right, true)
	drag(7, right + Vector2.RIGHT * (hud.RADIUS + 1))
	await frames(24)
	check(game._rounds[game.UZI] <= game.UZI_CAPACITY - 3, "Automatic fire repeats while held")
	finger(7, right, false)
	tap(5, hud._punch_center())
	check(game.actions.current == game.ActionPoses.Action.MELEE, "Fist starts melee")
	await frames(60)

	check(game.camera.position.distance_to(camera_rest) < 0.5, "Camera recenters after releasing aim")
	var vehicle: Game.DrivableVehicle = game.traffic.trips.keys().front()
	game.player.global_position = vehicle.exit_position(game.player, game._player_bounds)
	game._update_interaction_hint(vehicle)
	game._update_touch_hud()
	var button := hud._context_center()
	check(hud._context == "抢车", "Occupied car offers struggle")
	tap(6, button)
	check(game._struggle != null and hud._context_center() == button and hud._progress >= 0, "Same button starts struggle")
	check(hud._context == "连点", "Active button describes the repeated tap")
	finger(6, button, true)
	check(hud._context_finger == 6 and game._vehicle_key.frame_coords.y == 1, "Touch depresses the button and roof prompt")
	finger(6, button, false)
	check(hud._context_finger < 0, "Releasing the finger restores the button")
	for i in 4:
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
	var tipper := preload("res://vehicles/tipper_truck/TipperTruck.tscn").instantiate()
	var bay := game.get_node("Objects/TipperTruck") as Node2D
	tipper.position = bay.position
	bay.free()
	game.get_node("Objects").add_child(tipper)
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
	tap(5, hud._punch_center())
	check(game._held_item == null and item.visible and not hud._holding_item, "Discard frees the hand and leaves the fruit on the street")
	await frames(3)
	tap(5, button)
	check(game._held_item == item, "Pick the same fruit back up")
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
	await check_bullet_time()
	await check_exhaustion()
	game.queue_free()
	await process_frame
	await process_frame
	print("Touch control failures: ", failures)
	quit(int(failures > 0))
