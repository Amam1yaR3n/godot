extends SceneTree
## Run with --fixed-fps 60. Add -- --capture on a 2304 x 1280 rendered window.
const Game := preload("res://world/main_island/island_game.gd")
const ART := "res://buildings/palm_rx/interior/art/"
var game: Game
var failed := false


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, message: String) -> bool:
	if not ok:
		failed = true
		push_error(message)
	return ok


func frames(count: int) -> void:
	for frame in count:
		await physics_frame


func action(name: StringName) -> void:
	var tap := InputEventAction.new()
	tap.action = name
	tap.pressed = true
	root.push_input(tap, true)


func tap_button(button: Button, point := Vector2.INF) -> void:
	var finger := InputEventScreenTouch.new()
	finger.index = 0
	finger.position = button.get_global_rect().get_center() if point == Vector2.INF else point
	finger.pressed = true
	root.push_input(finger, true)
	finger.pressed = false
	root.push_input(finger, true)


func check_medicine_picker(slots, wallet) -> void:
	var stock: PackedStringArray = wallet.medicines.duplicate()
	var finger := InputEventScreenTouch.new()
	finger.index = 4
	finger.pressed = true
	finger.position = slots.current_button.get_global_rect().get_center()
	root.push_input(finger, true)
	await frames(26)
	check(slots.picker.visible and slots.picker.get_child_count() == 1 and slots.alternate_button.icon != slots.current_button.icon, "The picker shows only the unequipped medicine")
	var entry_rect: Rect2 = slots.current_button.get_global_rect()
	var choice_rect: Rect2 = slots.alternate_button.get_global_rect()
	check(is_equal_approx(choice_rect.get_center().x, entry_rect.get_center().x) and choice_rect.end.y < entry_rect.position.y, "The alternative stays directly above the equipped dose")
	check(slots.alternate_button.position.x > game.touch._move_center().x + game.touch.STICK_HIT_RADIUS, "Choices clear the movement stick")
	var drag := InputEventScreenDrag.new()
	drag.index = finger.index
	drag.position = slots.alternate_button.get_global_rect().get_center()
	root.push_input(drag, true)
	finger.position = drag.position
	finger.pressed = false
	root.push_input(finger, true)
	check(slots.current_slot == 1 and not slots.picker.visible and wallet.medicines == stock, "Slide to the other medicine without using either")
	var mouse := InputEventMouseButton.new()
	mouse.button_index = MOUSE_BUTTON_LEFT
	mouse.position = slots.current_button.get_global_rect().get_center()
	mouse.pressed = true
	root.push_input(mouse, true)
	await frames(25)
	mouse.pressed = false
	root.push_input(mouse, true)
	check(slots.picker.visible, "Mouse hold opens the picker without consuming a dose")
	mouse.position = slots.alternate_button.get_global_rect().get_center()
	mouse.pressed = true
	root.push_input(mouse, true)
	mouse.pressed = false
	root.push_input(mouse, true)
	check(slots.current_slot == 0 and not slots.picker.visible and wallet.medicines == stock, "Mouse selects the first slot")
	finger.position = slots.current_button.get_global_rect().get_center()
	finger.pressed = true
	root.push_input(finger, true)
	await frames(26)
	finger.position = drag.position
	finger.pressed = false
	finger.canceled = true
	root.push_input(finger, true)
	check(slots.current_slot == 0 and not slots.picker.visible and wallet.medicines == stock, "Canceled touch keeps the current dose")


func check_no_alternative(slots, wallet) -> void:
	var before: PackedStringArray = wallet.medicines.duplicate()
	var finger := InputEventScreenTouch.new()
	finger.index = 4
	finger.position = slots.current_button.get_global_rect().get_center()
	finger.pressed = true
	root.push_input(finger, true)
	await frames(26)
	check(not slots.picker.visible, "No empty or duplicate medicine choice")
	finger.pressed = false
	root.push_input(finger, true)
	check(wallet.medicines == before, "A hold without an alternative preserves both slots")


func walk(actor: CharacterRig, target: Vector2) -> void:
	game.touch.move_finger = 0
	for tick in 240:
		if actor.position.distance_to(target) <= 2:
			break
		game.touch.movement = actor.position.direction_to(target) * 0.8
		await physics_frame
	game.touch.movement = Vector2.ZERO
	game.touch.move_finger = -1
	check(actor.position.distance_to(target) <= 2, "Reach " + str(target))


func cross_threshold(direction: Vector2, entering: bool) -> void:
	game.touch.move_finger = 0
	game.touch.movement = direction * 0.8
	for tick in 150:
		await physics_frame
		if (game._shop != null) == entering and not paused:
			break
	game.touch.movement = Vector2.ZERO
	game.touch.move_finger = -1
	check((game._shop != null) == entering and not paused, "Finish the doorway transition")


func capture(filename: String) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		check(image.get_size() == Vector2i(2304,1280), "Native game window")
		check(image.save_png(ART + filename) == OK, "Save " + filename)


func visit() -> void:
	game.player.position = Vector2(-10215, 8544)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(80)
	var door: StorefrontDoor
	for candidate: StorefrontDoor in get_nodes_in_group("enterable_doors"):
		if candidate.name == &"PharmacyEntrance":
			door = candidate
			break
	if not check(door != null, "Stream the Palm RX street entrance"):
		return
	await walk(game.player, door.to_global(door.approach + Vector2(0, 8)))
	if not door.opened:
		action(&"interact_vehicle")
	await frames(24)
	await cross_threshold(Vector2.UP, true)
	var shop := game._shop as Game.FoodCounter
	if not check(shop != null, "Enter the pharmacy"):
		return
	await capture("interior_in_game.png")
	await walk(shop.visitor, Vector2(170, 203))
	await walk(shop.visitor, Vector2(120, 203))
	check(shop.visitor.test_move(shop.visitor.global_transform, Vector2(0, -22)), "Shelf stops the player at its base")
	await walk(shop.visitor, Vector2(61, 203))
	await walk(shop.visitor, Vector2(61, 146))
	await walk(shop.visitor, Vector2(169, 146))
	await walk(shop.visitor, Vector2(169, 202))
	await walk(shop.visitor, Vector2(286, 201))
	await walk(shop.visitor, Vector2(241,158))
	action(&"interact_vehicle")
	if not check(shop.menu.visible and shop.menu.stock.size() == 14, "Full pharmacy assortment"):
		return
	await frames(14)
	await capture("counter_in_game.png")
	var tablet := find_choice(shop, "治疗药")
	var pen := find_choice(shop, "肾上腺素急救笔")
	var wallet := shop.wallet
	var initial := wallet.balance
	wallet.balance = 13
	tablet.pressed.emit()
	check(wallet.balance == 13 and wallet.medicines[0] == "" and shop.menu.visible, "Cannot afford dose")
	wallet.collect(initial - 13)
	await select_choice(shop, pen)
	check(wallet.medicines[0] == "adrenaline" and wallet.balance == initial - 45, "Injector purchased into slot one")
	action(&"interact_vehicle")
	await select_choice(shop, tablet)
	check(wallet.medicines[1] == "treatment", "Tablet purchased into slot two")
	var slots := game.get_node("HUD/MedicineSlots")
	await check_medicine_picker(slots, wallet)
	action(&"interact_vehicle")
	await frames(16)
	var counter := shop.menu.get_global_rect()
	slots.hide()
	shop.menu.fit()
	check(counter.is_equal_approx(shop.menu.get_global_rect()), "The counter lays out independently of the medicine HUD")
	slots.show()
	var covered := counter.intersection(slots.current_button.get_global_rect())
	if check(covered.has_area(), "The bottom dialogue can cover the medicine HUD"):
		tap_button(slots.current_button, covered.get_center())
		check(wallet.medicines == PackedStringArray(["adrenaline", "treatment"]), "Tapping the foreground dialogue does not consume medicine")
	await select_choice(shop, pen)
	check(shop.menu.replacement_choices.size() == 2, "Full inventory requests slot")
	shop.menu.leave.pressed.emit()
	check(wallet.medicines == PackedStringArray(["adrenaline", "treatment"]) and wallet.balance == initial - 59, "Cancel keeps doses and money")
	action(&"interact_vehicle")
	await select_choice(shop, pen)
	await select_choice(shop, shop.menu.replacement_choices[1])
	check(wallet.medicines == PackedStringArray(["adrenaline", "adrenaline"]) and wallet.balance == initial - 104, "Replace only selected slot")
	check(slots.current_slot == 0 and not slots.picker.visible and is_instance_valid(slots._purchase_preview),
			"Replacing the alternate gives a receipt without changing the quick dose")
	check(is_instance_valid(slots._purchase_preview) and slots._purchase_preview.mouse_filter == Control.MOUSE_FILTER_IGNORE and slots._purchase_preview.icon == slots.alternate_button.icon,
			"Receipt shows the actual replacement without intercepting the next tap")
	game.vitals.stamina = 0
	game.vitals.exhausted = true
	action(&"medicine_slot_1")
	check(wallet.medicines[0].is_empty() and game.vitals.stamina == 50 and not game.vitals.exhausted, "Indoor keyboard press acts immediately")
	action(&"medicine_slot_2")
	check(wallet.medicines[1].is_empty() and game.vitals.stamina == 100, "Second slot has no cooldown")
	action(&"interact_vehicle")
	await select_choice(shop, tablet)
	action(&"interact_vehicle")
	await select_choice(shop, tablet)
	action(&"interact_vehicle")
	await check_no_alternative(slots, wallet)
	check(shop.menu.visible, "Browsing doses keeps the pharmacy counter open")
	shop.menu.leave.pressed.emit()
	await walk(shop.visitor, Vector2(shop.exit_point.x,193))
	await cross_threshold(Vector2.DOWN, false)
	game.vitals.take_damage(80)
	var slot_rect: Rect2 = slots.get_global_rect()
	var phone := (game.get_node("HUD/PhoneButton") as Control).get_global_rect()
	var touch_weapon := game.touch._weapon_rect()
	check(slot_rect.size == Vector2(43, 30), "Single medicine icon occupies one bottom-row button")
	check(slot_rect.position.x > phone.end.x and slot_rect.end.x < touch_weapon.position.x, "Medicine slots sit between phone and weapon")
	for rect: Rect2 in [slot_rect, touch_weapon, game.touch._ammo_rect(), game.ammo_label.get_global_rect(), game.ammo_label.get_node("Weapon").get_global_rect()]:
		check(is_equal_approx(rect.get_center().y, phone.get_center().y), "Phone, medicine, guns and ammo share a centerline")
	var finger := InputEventScreenTouch.new()
	finger.position = slots.current_button.get_global_rect().get_center()
	finger.pressed = true
	root.push_input(finger, true)
	check(wallet.medicines[0] == "treatment", "Touch down leaves the dose available for a long press")
	finger.pressed = false
	root.push_input(finger, true)
	check(game.vitals.health == 50 and wallet.medicines[0] == "" and slots.current_slot == 1, "A tap uses the dose on release and readies the remaining slot")
	await check_no_alternative(slots, wallet)
	var file := ConfigFile.new()
	check(file.load(game.vehicle_registry.save_path) == OK and file.get_value("player", "medicines") == PackedStringArray(["", "treatment"]), "Checkout and use preserve indices on disk")
	game.vitals.take_damage(9999)
	for tick in 240:
		await physics_frame
		if not game._death_pending:
			break
	check(game.vitals.health == game.vitals.health_cap and not game._death_pending, "Hospital revival completed")
	check(wallet.medicines == PackedStringArray(["", "treatment"]), "Hospital preserves slot indices")
	wallet.buy_medicine("adrenaline", 0)
	finger.position = slots.current_button.get_global_rect().get_center()
	finger.pressed = true
	root.push_input(finger, true)
	finger.pressed = false
	root.push_input(finger, true)
	check(wallet.medicines == PackedStringArray(["adrenaline", ""]), "One tap consumes only the current dose")
	finger.pressed = true
	root.push_input(finger, true)
	finger.pressed = false
	root.push_input(finger, true)
	check(wallet.medicines == PackedStringArray(["", ""]), "Next tap immediately uses the remaining dose")


func find_choice(shop: Game.FoodCounter, title: String) -> Button:
	for choice: Button in shop.menu.choices.get_children():
		if choice.text == title:
			return choice
	return null


func select_choice(shop: Game.FoodCounter, button: Button) -> void:
	await frames(15)
	shop.menu.scroll.follow_focus = false
	button.grab_focus()
	shop.menu.scroll.scroll_vertical = roundi(button.position.y)
	await frames(3)
	var visible_part := button.get_global_rect().intersection(shop.menu.scroll.get_global_rect())
	if check(visible_part.has_area(), "Scroll to " + button.text):
		tap_button(button, visible_part.get_center())
	shop.menu.scroll.follow_focus = true


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	var save_path := OS.get_temp_dir().path_join("test_palm_rx_%d_%d.cfg" % [OS.get_process_id(), Time.get_ticks_usec()])
	game.vehicle_registry.save_path = save_path
	root.add_child(game)
	current_scene = game
	await visit()
	game.queue_free()
	await process_frame
	# The audio mixer drains in wall time even under uncapped headless physics.
	var deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < deadline:
		OS.delay_msec(10)
		await process_frame
	if not failed:
		print("Palm RX checkout, replacement, persistence, indoor and street medicine inputs passed")
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(save_path)
	quit(int(failed))
