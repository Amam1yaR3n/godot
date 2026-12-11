extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Guns := Game.Arsenal
const ART := "res://characters/items/explosives/art/"
var game: Game
var failed := false
var capture := false


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func frames(count: int) -> void:
	for i in count:
		await physics_frame


func shot(name_text: String) -> void:
	if capture:
		await RenderingServer.frame_post_draw
		var im := root.get_texture().get_image()
		check(im.get_size() == Vector2i(2304, 1280), "Use the native game window")
		check(im.save_png(ART + name_text + "_in_game.png") == OK, "Save " + name_text)


func capture_facings(row: int, strip: Image) -> void:
	var tile := Vector2i(160, 164)
	for i in 4:
		var direction: Vector2 = [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN][i]
		game.touch.aim_direction = direction
		await frames(2)
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Capture facings at native pitch")
		var feet := Vector2i(root.get_final_transform() * game.player.get_global_transform_with_canvas().origin)
		frame.convert(Image.FORMAT_RGB8)
		strip.blit_rect(frame, Rect2i(feet - Vector2i(80, 129), tile), Vector2i(i * tile.x, row * tile.y))


func purchases() -> void:
	game.player.global_position = Vector2(7275, -6826)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	var door: StorefrontDoor
	for tick in 350:
		await physics_frame
		door = game._store_door()
		if door:
			break
	if not door:
		check(false, "Gun shop entrance streamed")
		return
	game._show_shop(door)
	var shop := game._shop as Game.GunCounter
	shop.visitor.position = Vector2(210,147)
	shop._interact()
	var talk := shop.dialogue
	check(talk.choices[4].text == "买爆炸物", "Fifth counter option")
	talk.choices[4].pressed.emit()
	check(talk.choices.size() == 2, "Exactly two explosive models")
	game.arsenal.wallet.collect(1000)
	for i in Guns.EXPLOSIVES.size():
		var item: Texture2D = Guns.EXPLOSIVES[i]
		var data: Dictionary = Guns.EXPLOSIVE_DATA[item]
		talk.choices[i].pressed.emit()
		await frames(3)
		await shot("grenade_counter" if i == 0 else "sticky_counter")
		var balance := game.arsenal.wallet.balance
		for n in int(data.limit):
			talk.choices[0].pressed.emit()
		var slot := game.grenade_slot
		var button := slot.current_button if slot._touch_icons or i == 0 else slot.alternate_button
		check(game._equipped == item and not game.touch._weapons.has(item) and button.get_node("Contents/Icon").texture == item, "Purchased explosive appears in its own slot")
		check(game.arsenal.charges[item] == data.limit and talk.choices[0].disabled, "Purchase stops at carrying cap")
		check(not game.arsenal.buy_explosive(item) and game.arsenal.wallet.balance == balance - int(data.price * data.limit), "No charge for a full inventory")
		talk._back()
	talk._back()
	check(talk.choices[4].has_focus(), "Back returns to explosive category")
	shop._close()
	game._show_street()


func check_explosive_slot() -> void:
	var slot := game.grenade_slot
	game._equip(game.PISTOL)
	await frames(3)
	var entry := slot.current_button.get_global_rect()
	var ammo := game.touch._ammo_rect()
	check(is_equal_approx(entry.get_center().y, ammo.get_center().y) and entry.position.x > ammo.end.x, "Explosives sit to the right of gun ammunition")

	var before := game.arsenal.charges.duplicate()
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	var sticky_entry := entry
	if not slot._touch_icons:
		sticky_entry = slot.alternate_button.get_global_rect()
		check(slot.alternate_button.is_visible_in_tree() and sticky_entry.size == entry.size and sticky_entry.position == entry.position + Vector2(entry.size.x + 4, 0), "Desktop slots share a row with a four-pixel gap")
		click.position = entry.get_center()
		click.pressed = true
		root.push_input(click, true)
		click.pressed = false
		root.push_input(click, true)
		check(game._equipped == Guns.GRENADE and game.arsenal.charges == before, "Left desktop slot equips a grenade")
	click.position = sticky_entry.get_center()
	click.pressed = true
	root.push_input(click, true)
	click.pressed = false
	root.push_input(click, true)
	check(game._equipped == Guns.STICKY and not slot.is_selecting(), "Mouse tap equips the selected explosive")
	var finger := InputEventScreenTouch.new()
	finger.index = 6
	finger.pressed = true
	finger.position = sticky_entry.get_center()
	root.push_input(finger, true)
	await frames(26)
	var other := slot.alternate_button.get_global_rect()
	check(slot.picker.visible and slot.alternate_button.get_node("Contents/Icon").texture == Guns.GRENADE and is_equal_approx(other.get_center().x, entry.get_center().x), "Long press shows the other explosive directly above")
	check(game.touch._punch_center().distance_to(game.touch._punch_center().clamp(other.position, other.end)) > 22, "Picker clears melee")
	finger.position = other.get_center()
	finger.pressed = false
	root.push_input(finger, true)
	check(game._equipped == Guns.GRENADE and game.arsenal.charges == before and not slot.picker.visible, "Choosing a grenade leaves both quantities intact")
	check(game.ammo_label.get_node("Weapon").texture == game.PISTOL, "Firearm stays in its own slot")


func gameplay() -> void:
	var player := game.player
	var at := Vector2(7275,-6784)
	player.global_position = at
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	var select := InputEventAction.new()
	select.action = "equip_grenade"
	select.pressed = true
	game._unhandled_input(select)
	var pad := game.touch
	pad._enable()
	await frames(3)
	var center := pad._aim_center()
	pad._press(3, center)
	pad._drag(3, center + Vector2.RIGHT * 27)
	await frames(3)
	check(game._held_charge == null and not pad._grenade_held, "Aiming alone does not show cancel")
	var stock: int = game.arsenal.charges[Guns.GRENADE]
	var cancel_at := pad._cancel_center()
	check(cancel_at.x > pad._move_center().x and cancel_at.y < pad._move_center().y and cancel_at.distance_to(pad._move_center()) > pad.FIRE_HIT_RADIUS + pad.STICK_HIT_RADIUS, "Cancel clears the upper-right edge of the move pad")
	for slide in [false, true]:
		pad._press(5, pad._fire_center())
		var charge := game._held_charge
		check(charge != null and pad._grenade_held, "Cancel appears while a grenade is held")
		await frames(12)
		if slide:
			pad._drag(5, cancel_at)
			pad._release(5, cancel_at, false)
		else:
			pad._press(6, cancel_at)
			pad._release(6, cancel_at, false)
			await frames(3)
			pad._release(5, pad._fire_center(), false)
		check(game._held_charge == null and not pad._grenade_held and not pad.firing and game.arsenal.charges[Guns.GRENADE] == stock, "Cancel returns exactly one charge and clears the fire input")
		await frames(2)
		check(not is_instance_valid(charge), "Canceled grenade and its fuse retire")
	pad._press(5, pad._fire_center())
	await frames(3)
	var reaching := game._held_charge
	if reaching:
		check(not reaching.pin.visible and game.sidearm.texture == Guns.GRENADE, "Free hand reaches the attached ring")
	await frames(33)
	var live := game._held_charge
	if not live:
		check(false, "Pressing fire primes the grenade")
		return
	check(game.arsenal.charges[Guns.GRENADE] == 4 and live.fuse < 2.5, "Holding fire consumes one and advances the fuse")
	check(live.pin.is_visible_in_tree() and live.pin.get_parent() == player.grip(CharacterRig.Hand.LEFT) and game.sidearm.texture == Game.Charge.Primed, "Ring separates into the opposite grip")
	check(player.hands[CharacterRig.Hand.RIGHT].position.x < player.aim_center.x - 15, "Throwing hand winds back")
	check(live.preview.size() > 5, "Held grenade shows sampled flight")
	await shot("grenade_held")
	var strip := Image.create_empty(640, 328, false, Image.FORMAT_RGB8) if capture else null
	if capture:
		await capture_facings(0, strip)
		pad.aim_direction = Vector2.RIGHT
		await frames(2)
	var remaining := live.fuse
	pad._release(5, pad._fire_center(), false)
	pad._release(3, center, false)
	check(not pad._grenade_held and not live.put_away(game.arsenal), "A thrown grenade cannot be canceled")
	var start := live.global_position
	await frames(12)
	check(live.state == Game.Charge.State.FLIGHT and live.global_position.distance_to(start) > 10 and live.fuse < remaining, "Release throws with the original timer")
	await frames(ceil(remaining * 60) - 12 + 10)
	check(live.state == Game.Charge.State.BURST, "Thrown grenade expires")
	await shot("grenade_blast")
	await frames(55)
	check(not is_instance_valid(live), "Blast nodes retire")
	# Isolate the held-fuse case from reactions to the preceding street explosion.
	player.global_position = Vector2(-2400, -2300)
	await frames(3)
	pad._press(3, center)
	pad._drag(3, center + Vector2.RIGHT * 22)
	pad._press(5, pad._fire_center())
	var hp := game.vitals.health
	await frames(185)
	check(game.vitals.health < hp and not game._held_charge, "A grenade held through expiry damages its carrier")
	pad._release(5, pad._fire_center(), false)
	pad._release(3, center, false)
	await frames(50)
	player.global_position = at
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game._equip(Guns.STICKY)
	game.arsenal.charges[Guns.STICKY] = 1
	if capture:
		await capture_facings(1, strip)
		strip.save_png(ART + "held_facings_in_game.png")
		pad.aim_direction = Vector2.ZERO
	pad._press(3, center)
	pad._drag(3, center + Vector2.RIGHT * (pad.RADIUS + 1))
	pad._press(5, pad._fire_center())
	var planted := game._planted_charge
	if not planted:
		check(false, "First fire press places a sticky")
		return
	check(game.arsenal.charges[Guns.STICKY] == 0, "Last sticky placed")
	check(planted.warning_light.visible and planted.warning_sound.playing, "Placement starts the light and sound together")
	pad._release(5, pad._fire_center(), false)
	pad._release(3, center, false)
	player.global_position += Vector2(43, 15)
	await frames(3)
	await shot("sticky_ground")
	game._equip(Guns.PISTOL)
	await frames(14)
	check(not planted.warning_light.visible, "Lamp has a dark interval while another item is equipped")
	var relit := false
	for tick in 60:
		await physics_frame
		if planted.warning_light.visible:
			relit = true
			check(planted.warning_sound.playing, "Next flash starts the next beep")
			break
	check(relit, "Armed sticky repeats its warning")
	await frames(145)
	check(planted.state == Game.Charge.State.GROUND and planted.global_position.is_equal_approx(at), "Remote charge stays planted while other weapon selected")
	game._equip(Guns.STICKY)
	# Test the second blast independently of damage taken in the held-fuse case.
	game.vitals.restore(game.vitals.BASE_CAP, 0)
	hp = game.vitals.health
	pad._press(3, center)
	pad._drag(3, center + Vector2.RIGHT * (pad.RADIUS + 1))
	pad._press(5, pad._fire_center())
	check(not game._planted_charge and planted.state == Game.Charge.State.BURST and game.vitals.health < hp, "Second fire press detonates at zero inventory")
	check(planted.warning_timer.is_stopped() and not planted.warning_light.visible and not planted.warning_sound.playing, "Detonation stops the warning immediately")
	pad._release(5, pad._fire_center(), false)
	pad._release(3, center, false)
	await frames(15)
	await shot("sticky_blast")
	await frames(60)
	game._try_fire(at)
	check(not game._planted_charge and game.arsenal.charges[Guns.STICKY] == 0, "Empty cannot place")
	game.arsenal.wallet.balance = 0
	check(not game.arsenal.buy_explosive(Guns.STICKY) and game.arsenal.charges[Guns.STICKY] == 0, "Insufficient cash preserves stock")


func blast_contacts() -> void:
	var center := Vector2(-2000, -2000)
	var objects := game.get_node("Objects")
	var residents: Array[Game.NpcCombat] = []
	for offset: Vector2 in [Vector2(-15, 0), Vector2(-80, 0), Vector2(0, -45), Vector2(-100, 0)]:
		var actor := preload("res://characters/crowd/Resident.tscn").instantiate()
		actor.position = center + offset
		objects.add_child(actor)
		var combat: Game.NpcCombat = actor.get_node("Combat")
		combat.set_physics_process(false)
		combat.health = 150
		combat.max_health = 150
		residents.append(combat)
	var wall := StaticBody2D.new()
	var collider := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(36, 4)
	collider.shape = shape
	wall.add_child(collider)
	wall.position = center + Vector2(0, -21)
	objects.add_child(wall)
	var sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate()
	sedan.position = center + Vector2(47, 5)
	objects.add_child(sedan)
	await frames(2)
	for kind: Texture2D in Guns.EXPLOSIVES:
		var data: Dictionary = Guns.EXPLOSIVE_DATA[kind]
		var edge := center + Vector2.DOWN * float(data.radius)
		check(game._blast_damage(center, edge + Vector2.UP, data) > 0, "Target just inside blast radius takes damage")
		check(game._blast_damage(center, edge, data) == 0, "Damage stops at blast radius")
	residents[0].health = game._blast_damage(center, residents[0].rig.global_position, Guns.EXPLOSIVE_DATA[Guns.STICKY]) + 1
	var initial_health: int = sedan.condition.health
	game._new_charge(Guns.STICKY, center).detonate()
	check(residents[0].health < residents[1].health and residents[1].health < 150, "Blast falls off with distance")
	check(residents[0].health == 1 and not residents[0].fallen(), "A blast leaves a resident standing at one HP")
	check(residents[2].health == 150 and residents[3].health == 150, "Solid wall and outer radius block damage")
	check(sedan.condition.health < initial_health, "Blast reaches vehicle condition")
	var grenade_damage := game._blast_damage(center, residents[3].rig.global_position, Guns.EXPLOSIVE_DATA[Guns.GRENADE])
	check(grenade_damage > 0, "Grenade reaches the resident beyond the sticky blast")
	game._new_charge(Guns.STICKY, center).detonate()
	check(residents[0].health == 0 and residents[0].behavior == Game.NpcCombat.Behavior.DEAD, "Lethal blast kills the standing resident")
	game.arsenal.charges[Guns.STICKY] = 1
	game.player.global_position = wall.position
	game._use_sticky()
	check(not game._planted_charge and game.arsenal.charges[Guns.STICKY] == 1, "Blocked placement preserves the last sticky")
	await frames(50)


func bounce_and_preview() -> void:
	var at := Vector2(-2200, -2200)
	game.player.global_position = at
	var wall := StaticBody2D.new()
	var collider := CollisionShape2D.new()
	var rectangle := RectangleShape2D.new()
	rectangle.size = Vector2(4, 160)
	collider.shape = rectangle
	wall.add_child(collider)
	game.add_child(wall)
	wall.position = at + Vector2(63, 0)
	await frames(2)
	var ball := game._new_charge(Guns.GRENADE, at)
	ball.hand_center = at + Vector2.UP * 16.0
	ball.aim_target = at + Vector2(-151, 20)
	ball._forecast()
	check(ball.to_global(ball.preview_end).distance_to(ball.aim_target) < 0.1, "Unobstructed preview ends at first ground contact")
	ball.aim_target = at + Vector2(151, 20)
	ball._forecast()
	var endpoint := ball.to_global(ball.preview_end)
	var first_dot := ball.to_global(ball.preview[0])
	ball.toss(ball.aim_target)
	check(ball.preview.is_empty() and not ball.pin, "Release clears preview and detaches ring")
	var bounces := 0
	var wall_hit := false
	var previous_rebound := INF
	for tick in 150:
		var previous_z := ball.motion.rise
		var previous_vx := ball.motion.velocity.x
		ball._physics_process(Game.Charge.Motion.STEP)
		if previous_vx > 0 and ball.motion.velocity.x < 0:
			wall_hit = true
			check(absf(ball.motion.ground.x - endpoint.x) < 1.0 and ball.motion.projected().distance_to(endpoint) < 3.0, "Preview ends at first wall contact within one physics tick")
		if previous_z < 0 and ball.motion.rise > 0:
			bounces += 1
			check(ball.motion.rise < previous_rebound, "Successive rebounds lose height")
			previous_rebound = ball.motion.rise
		if tick == 3:
			check(ball.motion.projected().distance_to(first_dot) < 0.1, "First preview dot matches the rendered flight")
		if ball.state == Game.Charge.State.GROUND:
			break
	check(wall_hit and bounces >= 2, "Colliding with the wall reflects lateral motion and the floor bounces repeatedly")
	check(ball.motion.settled() and ball.global_position.distance_to(endpoint) > 10.0, "Live grenade continues to bounce and roll past its first contact")
	ball.queue_free()
	wall.queue_free()


func desktop_input() -> void:
	var click := InputEventMouseButton.new()
	game.player.global_position = Vector2(-2250, -2240)
	await frames(26) # Let any preceding hit reaction finish before testing weapon selection.
	var target := game.player.global_position + Vector2(100, 0)
	click.position = game.get_canvas_transform() * target
	for item: Texture2D in Guns.EXPLOSIVES:
		var key := InputEventKey.new()
		key.physical_keycode = KEY_8 if item == Guns.GRENADE else KEY_9
		key.pressed = true
		game._unhandled_input(key)
		check(game._equipped == item, "Number key selects " + Guns.EXPLOSIVE_DATA[item].name)
		if not game.get_window().has_focus():
			continue
		game.arsenal.charges[item] = 1
		if item == Guns.GRENADE:
			click.button_index = MOUSE_BUTTON_RIGHT
			click.pressed = true
			game._unhandled_input(click)
			check(game._held_charge != null, "Right-button press pulls pin")
			click.pressed = false
			game._unhandled_input(click)
			check(not game._held_charge and game.arsenal.charges[item] == 0, "Right-button release throws")
		else:
			click.button_index = MOUSE_BUTTON_LEFT
			click.pressed = true
			game._unhandled_input(click)
			check(game._planted_charge != null, "Left button places without holding aim")
			game.player.global_position -= Vector2(100, 0)
			click.pressed = false
			game._unhandled_input(click)
			click.pressed = true
			game._unhandled_input(click)
			check(not game._planted_charge, "Second left click detonates at zero stock")


func run() -> void:
	capture = "--explosive-art" in OS.get_cmdline_user_args()
	game = load("res://world/IslandGame.tscn").instantiate()
	var test_save := OS.get_temp_dir().path_join("test_explosives_%d.cfg" % OS.get_process_id())
	game.vehicle_registry.save_path = test_save
	root.add_child(game)
	current_scene = game
	game.get_node("Wanted").set_physics_process(false)
	while game._leaving_hospital:
		await physics_frame
	await purchases()
	await check_explosive_slot()
	if not failed:
		await gameplay()
		await blast_contacts()
		await bounce_and_preview()
		await desktop_input()
	game.free()
	DirAccess.remove_absolute(test_save)
	await process_frame
	# Headless fixed-rate runs can finish before the audio mixer releases its voices.
	var mixer_deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < mixer_deadline:
		OS.delay_msec(10)
		await process_frame
	if not failed:
		print("Explosive purchases, caps, touch selection, fuse and remote detonation passed")
	quit(int(failed))
