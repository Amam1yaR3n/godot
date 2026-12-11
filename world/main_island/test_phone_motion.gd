extends "res://world/main_island/test_estate.gd"


func contact(point: Vector2, down: bool, canceled := false) -> void:
	var event := InputEventScreenTouch.new()
	event.position = phone.handset.get_global_transform_with_canvas() * point
	event.pressed = down
	event.canceled = canceled
	phone._input(event)


func drag_to(point: Vector2) -> void:
	var event := InputEventScreenDrag.new()
	event.position = phone.handset.get_global_transform_with_canvas() * point
	phone._input(event)


func run() -> void:
	start()
	while game._leaving_hospital:
		await physics_frame
	game._open_phone()
	await frames(40)
	var apps := phone.apps
	var icon := apps._slot_center(apps.HOME_APPS.find(apps.ESTATE))
	contact(icon, true)
	check(apps._pressed_icon == apps.ESTATE, "Touch down depresses the launcher icon")
	contact(icon, false, true)
	check(apps.active == -1 and apps._pressed_icon == -1, "Canceled touch clears the icon")

	tap(icon)
	await frames(3)
	tap(Vector2(75, 280))
	await frames(20)
	check(apps.active == -1 and not app.visible and app.photos == null, "Early back releases the opening page")

	tap(icon)
	await frames(24)
	var card := app.CARD.get_center()
	contact(card, true)
	check(apps._press.visible, "Current card responds on touch down")
	drag_to(card - Vector2(24, 0))
	check(not apps._press.visible, "A swipe releases card feedback before finger up")
	contact(card - Vector2(24, 0), false)
	check(app.listing == 1 and app.page == app.Page.LIST, "One swipe advances one listing without opening it")
	await frames(2)
	if not DisplayServer.accessibility_should_reduce_animation():
		check(app._photo_position > 0.0 and app._photo_position < 1.0, "Paused world still animates the photo strip")
	else:
		check(app._photo_position == 1.0, "Reduced motion selects the photo immediately")
	tap(Vector2(25, 250))
	await frames(15)
	check(app.listing == 0 and is_zero_approx(app._photo_position), "Reversed slide settles on the selected listing")

	tap(Vector2(25, 250))
	tap(card)
	check(app.listing == app.LISTINGS.size() - 1 and app._photo_position == -1.0, "Opening a listing completes its wraparound slide")
	var row := app._option_rect(0).get_center()
	contact(row, true)
	phone.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	contact(row, false)
	check(app.page == app.Page.ACTIONS and not apps._press.visible, "Focus loss cancels the held purchase row")
	tap(Vector2(75, 280))
	tap(Vector2(75, 280))
	contact(Vector2(45, 72), true)
	contact(Vector2(45, 72), false)
	await frames(20)
	check(apps.active == -1 and not apps._press.visible, "Closing page cannot accept its old targets")

	var zoom := game.camera.zoom
	var rate := Engine.time_scale
	tap(apps._slot_center(apps.HOME_APPS.find(apps.SCAN)))
	await frames(2)
	var cancel := InputEventAction.new()
	cancel.action = &"ui_cancel"
	cancel.pressed = true
	phone._input(cancel)
	check(not phone.scanner.visible and paused and Engine.time_scale == rate and game.camera.zoom == zoom, "Back during the scan zoom immediately restores the phone and camera")

	phone._animate(true)
	if not DisplayServer.accessibility_should_reduce_animation():
		await frames(3)
		phone._animate(false)
		await frames(30)
		check(paused and phone.visible and is_equal_approx(phone._lift, 1.0), "Interrupted stow restores the reading pose")
		phone._animate(true)
	await frames(30)
	check(not paused and not phone.visible and not apps._press.visible, "Closing restores play and clears touch state")
	game.free()
	DirAccess.remove_absolute(save_path)
	# The audio mixer releases street sounds on its real-time thread, even at fixed FPS.
	var deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < deadline:
		OS.delay_msec(10)
		await process_frame
	if not failed:
		print("Phone motion, canceled presses, navigation interruption and focus loss passed")
	quit(int(failed))
