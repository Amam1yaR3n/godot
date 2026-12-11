extends SceneTree
## Run with --headless --fixed-fps 60 -s res://world/main_island/test_jewelry_shops.gd.
## A graphical run with -- --capture writes native frames into each shop's art folder.
const Jewelry := preload("res://buildings/jewelry/jewelry_interior.gd")
const ContactLocation := preload("res://buildings/jewelry/contact_location.gd")
const RecordShop := preload("res://buildings/side_b_records/interior/record_shop.gd")
const Contact := preload("res://buildings/jewelry/contact.gd")
const Officer := preload("res://characters/police/officer.gd")
const SITES := {
	"magpie_silver": [Vector2(-7580,10715),3],
	"morrow_trinkets": [Vector2(12578,-8512),4],
	"orla_gold": [Vector2(-38,5136),6],
	"shell_gallery": [Vector2(10579,-4966),6],
	"taven": [Vector2(-15612,10474),11]
}
var game
var failed := false
var capture := false


func _initialize() -> void:
	call_deferred("_run")


func check(ok: bool, message: String) -> bool:
	if not ok:
		push_error(message)
		failed = true
	return ok


func frames(count: int) -> void:
	for i in count:
		await physics_frame


func shot(path: String) -> void:
	await capture_frame(path)


func capture_frame(path: String, flag := "") -> void:
	if not capture and (flag.is_empty() or flag not in OS.get_cmdline_user_args()):
		return
	await process_frame
	RenderingServer.force_draw(false)
	var image := root.get_texture().get_image()
	check(image.get_size() == Vector2i(2304,1280),"Screenshot resolution")
	check(image.save_png(path)==OK,path)


func approach(address: Vector2):
	game.player.global_position = address + Vector2(0,13)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	for tick in 180:
		await physics_frame
		if game._store_door():
			return game._store_door()
	return null


func enter(address: Vector2) -> Jewelry:
	var door = await approach(address)
	if not check(door != null,"Missing door at %s" % address):
		return null
	if not door.opened:
		game._touch_action(&"interact_vehicle")
		await frames(26)
	game.touch.move_finger = 0
	game.touch.movement = Vector2.UP
	for tick in 180:
		await physics_frame
		if game._shop:
			break
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	await frames(38)
	check(game._shop is Jewelry,"Did not cross the open door at %s" % address)
	return game._shop as Jewelry


func reachable_faces(shop: Jewelry) -> Dictionary:
	var targets := {}
	for fixture in shop._fittings:
		targets[fixture] = fixture.position + Vector2(0, 14)
	# Keep the wider clearance check for the public aisles.
	var probe := CharacterBody2D.new()
	probe.collision_layer = 0
	probe.collision_mask = shop.visitor.collision_mask
	var footprint := CollisionShape2D.new()
	var body := CircleShape2D.new()
	body.radius = 12
	footprint.shape = body
	probe.add_child(footprint)
	shop.get_node("Room").add_child(probe)
	var faces := reachable_targets(shop, probe, targets, 4)
	probe.free()

	var counter: Sprite2D = shop.get_node("Room/cashier")
	var solid: CollisionPolygon2D = shop.get_node("Room/Solids/cashier")
	var back := solid.polygon[0].y
	for point in solid.polygon:
		back = minf(back, point.y)
	var till_x := counter.to_global(counter.get_rect().get_center()).x
	var staff_side := {&"behind_cashier": Vector2(till_x, back - 5.5)}
	faces.merge(reachable_targets(shop, shop.visitor, staff_side, 2))
	return faces


func reachable_targets(shop: Jewelry, rig: CharacterBody2D, targets: Dictionary, spacing: int) -> Dictionary:
	var start := shop.visitor.position
	var seen := {Vector2i.ZERO: true}
	var queue: Array[Vector2i] = [Vector2i.ZERO]
	var found := {}
	var index := 0
	while index < queue.size() and found.size() < targets.size():
		var cell := queue[index]
		index += 1
		var point := start + Vector2(cell)*spacing
		var pose := rig.global_transform
		pose.origin = point
		for fixture in targets:
			if found.has(fixture):
				continue
			var target: Vector2 = targets[fixture]
			if point.distance_to(target)<=13 and not rig.test_move(pose,target-point):
				found[fixture] = target
		for step in [Vector2i.UP,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT]:
			var next: Vector2i = cell+step
			var move := Vector2(step)*spacing
			if seen.has(next) or not Rect2(Vector2.ZERO,shop.room_size).has_point(point+move):
				continue
			if not rig.test_move(pose,move):
				seen[next] = true
				queue.append(next)
	return found


func leave(shop: Jewelry) -> void:
	shop.visitor.position = shop.exit_point - Vector2(0,9)
	game.touch.move_finger = 0
	game.touch.movement = Vector2.DOWN
	await frames(65)
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	check(game._shop==null and not paused,"Exit at any time")


func smash_if_glazed(shop: Jewelry, fixture: Sprite2D) -> void:
	var glass := fixture.get_node_or_null("Glass") as Sprite2D
	if not glass:
		return
	var before: int = game.stolen_goods.value()
	shop._touch_action(&"interact_vehicle")
	check(fixture.frame == 0 and glass.frame == 0 and before == game.stolen_goods.value(),
			"Interaction cannot open intact glass or award any jewelry")
	shop.visitor.facing = CharacterRig.Facing.BACK
	shop._touch_action(&"melee_attack")
	shop.outfit.advance(0.18)
	check(glass.frame == 1 and shop._glass_break_sound.playing, "Melee contact cracks glass with sound")
	shop._touch_action(&"interact_vehicle")
	check(fixture.frame == 0 and before == game.stolen_goods.value(), "Cracking glass still protects stock")
	await frames(10)
	check(glass.frame == 2 and fixture.frame == 0, "Broken pane leaves contents in place")


func visit(folder: String) -> void:
	var address: Vector2 = SITES[folder][0]
	var shop := await enter(address)
	if not shop:
		return
	var path := "res://buildings/%s/art/interior_" % folder
	var room: Node2D = shop.get_node("Room")
	var clerk: CharacterRig = room.get_node("Clerk")
	var counter: Sprite2D = room.get_node("cashier")
	check(room.y_sort_enabled and clerk.z_index == counter.z_index and shop.visitor.z_index == counter.z_index,
			folder+" characters and counter must share foot-point sorting")
	check(clerk.position.y < counter.position.y, folder+" clerk stands behind counter")
	var counts := {"orla_gold": 2, "shell_gallery": 2, "taven": 3}
	if counts.has(folder):
		check(shop.security.guards.size() == counts[folder], folder + " on-duty guards")
		check(shop.security.live_cameras.size() == counts[folder], folder + " working cameras")
		for guard in shop.security.guards:
			var actor := guard.rig as Officer
			var issue := shop.security.firearms[guard].loadout
			check(issue.gun in [game.PISTOL, game.REVOLVER, game.SHOTGUN] and issue.parts == 0 and issue.ammo_level == 1,
					folder + " issues a factory weapon and grade I ammo")
			check(guard.armor.equipped == Officer.PatrolArmor.Armor.Model.B01,
					folder + " issues the light vest")
			check(not actor.weapon or not actor.weapon.visible, folder + " guard holsters while on duty")
	else:
		check(shop.security.guards.is_empty() and shop.security.live_cameras.is_empty(), folder + " ordinary security")
	# Keep guards at their posts during the inventory sweep. Their combat is tested below.
	shop.security.guards.clear()
	var faces := reachable_faces(shop)
	if check(faces.has(&"behind_cashier"), folder + " walk from entrance behind till"):
		var start := shop.visitor.position
		shop.visitor.position = faces[&"behind_cashier"]
		check(shop.nearby_fixture() == counter and shop._context_label() == "打开收银机", folder + " interact behind till")
		shop.visitor.position = start
	check(shop._fittings.size()==int(SITES[folder][1])+1,folder+" register and cases")
	check(not room.has_node("safe") and not room.has_node("Solids/safe"), folder+" safe and footprint removed")
	await shot(path+"full_in_game.png")
	var cash: int = game.player.get_node("Wallet").balance
	var expected := 0
	for fixture in shop._fittings:
		game.vitals.restore(100, 0) # Exercise every display across a prolonged robbery.
		if not check(faces.has(fixture),folder+" no traversable aisle to "+str(fixture.name)):
			continue
		shop.visitor.position = faces[fixture]
		await frames(1)
		check(shop.nearby_fixture()==fixture,"Correct fixture "+str(fixture.name))
		var kind := int(fixture.get_meta("kind"))
		var price := int(fixture.get_meta("price"))
		var solo := bool(fixture.get_meta("solo"))
		if fixture == shop._treasure_case:
			solo = true
			price = Jewelry.Treasures.PIECES[shop._treasure_id].price
		await smash_if_glazed(shop, fixture)
		var expect_common_sound := kind == 0 and fixture != shop._treasure_case
		shop._touch_action(&"interact_vehicle")
		if expect_common_sound:
			check(shop._common_pickup_sound.playing, folder + " common pickup cue")
		await frames(4)
		if kind>0:
			var moving := fixture.get_child(fixture.get_child_count()-1) as Sprite2D
			check(moving and moving.hframes==7 and moving.frame>0 and moving.frame<6,
					folder+" opening animation "+str(fixture.name))
		await frames(15)
		if fixture.get_meta("glass"):
			check(fixture.get_node("Glass").frame==2,folder+" broken pane and loose glass")
		check(fixture.frame==(2 if solo else 1),"First pickup/open "+str(fixture.name))
		if fixture==shop._fittings[0]:
			check(not shop.bubbles.visible and not shop.bubbles.is_physics_processing(), folder+" clerk stops greeting during robbery")
			await shot(path+"picked_in_game.png")
		if not solo:
			shop._touch_action(&"interact_vehicle")
			await frames(19)
		check(fixture.frame==2,"Empty "+str(fixture.name))
		if kind==1:
			cash += price
		else:
			expected += price*(1 if solo else 2)
	check(game.stolen_goods.value()==expected,folder+" carried value")
	check(game.player.get_node("Wallet").balance==cash,folder+" only till pays cash")
	check(game.get_node("Wanted").level>0,folder+" wanted")
	await shot(path+"empty_in_game.png")
	var refill := shop.restock_seconds
	await leave(shop)
	shop = await enter(address)
	if not shop:return
	for fixture in shop._fittings:
		check(fixture.frame==2,folder+" previously looted")
	check(not shop.bubbles.is_physics_processing(), folder+" looted shop stays quiet on return")
	await leave(shop)
	game.stolen_goods.advance(refill+1,Vector2.INF)
	shop = await enter(address)
	if not shop:return
	for fixture in shop._fittings:
		check(fixture.frame==0,folder+" restocked")
		if fixture.has_node("Glass"):
			check(fixture.get_node("Glass").frame == 0, folder + " replacement pane")
	check(shop.bubbles.is_physics_processing(), folder+" replenished shop can greet again")
	await leave(shop)
	print("Verified ",folder," reachable cases, interaction states, re-entry and replenishment")
	game.get_node("Wanted")._clear()
	game.stolen_goods.clear()


func glass_shot_and_reentry() -> void:
	var address: Vector2 = SITES.morrow_trinkets[0]
	var shop := await enter(address)
	if not shop:
		return
	var fixture := shop._fittings[0]
	var glass := fixture.get_node("Glass") as Sprite2D
	shop.visitor.position = fixture.position + Vector2(0,12)
	shop.visitor.facing = CharacterRig.Facing.FRONT
	shop._touch_action(&"melee_attack")
	await frames(30)
	check(glass.frame == 0, "Punching away from the cabinet misses")
	shop.visitor.position = fixture.position + Vector2(0,48)
	shop.visitor.facing = CharacterRig.Facing.BACK
	shop._touch_action(&"melee_attack")
	await frames(30)
	check(glass.frame == 0, "A distant punch misses")
	game._equip(game.PISTOL)
	game._rounds[game.PISTOL] = 10
	var target := glass.to_global(glass.offset + Vector2(37,24))
	game.touch.aim_direction = shop.visitor.to_global(shop.visitor.aim_center).direction_to(target)
	shop.security.advance_weapons(0.0)
	var cursor: Vector2 = shop.visitor.get_canvas_transform().affine_inverse() * game.aim_cursor.get_global_transform_with_canvas().origin
	var ray: Vector2 = game.shot_direction(shop.security.aim_point())
	var start: Vector2 = game.GunContact.shot_start(shop.visitor.to_global(shop.visitor.aim_center), game.muzzle.global_position, ray)
	var pane_distance := shop.security.surface_contact(glass, start, ray, 480)
	check(is_finite(pane_distance) and cursor.distance_to(start + ray * pane_distance) < 0.1,
			"Touch reticle rests on the intact glass before the shot")
	game._touch_fire()
	shop.security.advance_weapons(0.0)
	var next_cursor: Vector2 = shop.visitor.get_canvas_transform().affine_inverse() * game.aim_cursor.get_global_transform_with_canvas().origin
	check(cursor.distance_to(next_cursor) > 1.0, "Broken glass releases the touch reticle")
	game.touch.aim_direction = Vector2.ZERO
	check(shop._glass_break_sound.playing, "A gunshot that breaks a pane plays its shatter sound")
	check(glass.frame == 1 and fixture.frame == 0 and game.stolen_goods.value() == 0,
			"Shooting clear glass cracks only the pane")
	check(shop._fittings[1].get_node("Glass").frame == 0, "Adjacent pane stays intact")
	game._show_street()
	await frames(2)
	shop = await enter(address)
	if not shop:
		return
	fixture = shop._fittings[0]
	check(fixture.get_node("Glass").frame == 2 and fixture.frame == 0,
			"Leaving during the fracture keeps broken glass and untouched stock")
	shop.visitor.position = fixture.position + Vector2(0,12)
	shop._touch_action(&"interact_vehicle")
	check(game.stolen_goods.value() > 0, "Separate pickup after re-entry")
	var refill := shop.restock_seconds
	await leave(shop)
	game.stolen_goods.advance(refill+1, Vector2.INF)
	game.get_node("Wanted")._clear()
	game.stolen_goods.clear()


func security_and_warning() -> void:
	var shop := await enter(SITES.taven[0])
	if not shop:return
	var wanted = game.get_node("Wanted")
	var refill := shop.restock_seconds
	var security := shop.security
	var cameras := security.live_cameras.duplicate()
	game._equip(game.PISTOL)
	game._rounds[game.PISTOL] = 12
	for camera: Sprite2D in cameras:
		shop.visitor.position = Vector2(camera.position.x - 44 if camera.name == &"Camera3" else camera.position.x, 99)
		var lens := camera.to_global(camera.offset + Vector2(5,13))
		if camera == cameras[0]:
			game.touch.aim_direction = shop.visitor.to_global(shop.visitor.aim_center).direction_to(lens)
			game._touch_fire()
			game.touch.aim_direction = Vector2.ZERO
		else:
			var click := InputEventMouseButton.new()
			click.pressed = true
			click.button_index = MOUSE_BUTTON_LEFT
			click.button_mask = MOUSE_BUTTON_MASK_RIGHT | MOUSE_BUTTON_MASK_LEFT
			click.position = shop.visitor.get_canvas_transform() * lens
			root.push_input(click, true)
		check(not security.live_cameras.has(camera), "Aimed shot disables only the struck camera " + str(camera.name))
		await frames(28)
	var report = wanted.pending_shop_report(shop.visit_record.report_sequence)
	if not check(report != null and wanted.level == 0, "Completing the camera group delays the report"):
		return
	check(report.delay > 7.0 and wanted.pending_crimes.size() == 1, "One delayed alarm for all cameras")
	check(security.guards.all(func(guard): return guard.behavior == guard.Behavior.POLICE_DUTY), "All guards intervene")
	await leave(shop)
	shop = await enter(SITES.taven[0])
	if not shop:return
	check(shop.security.live_cameras.is_empty() and shop.robbed, "Camera damage and active incident survive re-entry")
	wanted._advance_crimes(report.delay + 0.01)
	check(wanted.level == 3 and wanted.shop_offense == "重大抢劫案", "Delayed major robbery at three stars")
	var cabinet := shop._fittings[8]
	var cabinet_value := int(cabinet.get_meta("price"))
	if cabinet == shop._treasure_case:
		cabinet_value = Jewelry.Treasures.PIECES[shop._treasure_id].price
	shop.visitor.position = cabinet.position + Vector2(0,11)
	await smash_if_glazed(shop, cabinet)
	shop._touch_action(&"interact_vehicle")
	check(wanted.level == 3 and wanted.pending_crimes.is_empty() and game.stolen_goods.value() == cabinet_value,
			"Further loot sells once without a second report or extra stars")
	await leave(shop)
	wanted._clear()
	game.stolen_goods.clear()
	game.stolen_goods.advance(refill + 1,Vector2.INF)
	shop = await enter(SITES.taven[0])
	if not shop:return
	check(shop.security.live_cameras.size() == 3, "Restock restores the camera group")
	var active_cam := shop.security.live_cameras[0]
	shop.visitor.position = Vector2(active_cam.position.x, 80)
	shop.security.fire(active_cam.to_global(active_cam.offset + Vector2(5,13)))
	var guard := shop.security.guards[0]
	var actor := guard.rig as Officer
	shop.vitals.restore(100, 0)
	var before := shop.vitals.health
	shop.visitor.position = actor.position + Vector2(0, 25)
	shop.security.firearms[guard].aim_point = shop.visitor.body.to_global(shop.visitor.aim_center)
	for tick in 125:
		await physics_frame
		if shop.vitals.health < before:
			break
	check(actor.weapon and actor.weapon.visible and shop.vitals.health < before and wanted.level == 0,
			"An on-duty guard draws and hits the player before the camera alarm")
	shop.security._hit(guard, 10000, game.PISTOL)
	check(guard.fallen() and not actor.weapon.visible, "A downed guard stops using the firearm")
	await leave(shop)
	await frames(190)
	check(wanted.level == 3 and wanted.shop_offense == "重大抢劫案", "Partial camera damage reports early, including after exit")
	wanted._clear()
	var warning := Jewelry.DoorWarning.new()
	root.add_child(warning)
	for distance: float in [900.0, 400.0, 100.0, INF]:
		warning.advance(1.0/60, distance, distance, Vector2.DOWN * 230, Vector2.ZERO)
		check(warning.siren.playing == (distance <= warning.AUDIBLE_DISTANCE), "Siren follows the responding cruiser")
		check(warning.lights == (distance <= warning.LIGHT_DISTANCE), "Entrance lights follow cruiser distance")
	warning.free()


func walk_records(shop: ContactLocation, target: Vector2) -> bool:
	for tick in 200:
		var step := target - shop.visitor.position
		if step.length() < 2:
			break
		game.touch.move_finger = 0
		game.touch.movement = step.normalized()
		await physics_frame
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	return check(shop.visitor.position.distance_to(target) < 2, "Walk to %s, reached %s" % [target, shop.visitor.position])


func check_peaceful_room(records: ContactLocation) -> void:
	var equipped: Texture2D = game._equipped
	var rounds: Dictionary = game._rounds.duplicate()
	var health: float = game.vitals.health
	for action: StringName in [&"melee_attack", &"equip_grenade", &"equip_sticky", &"toggle_bullet_time"]:
		var key := InputEventAction.new()
		key.action = action
		key.pressed = true
		root.push_input(key, true)
		game.touch.action_pressed.emit(action)
		key.pressed = false
		root.push_input(key, true)
	var click := InputEventMouseButton.new()
	click.position = records.contact.get_global_transform_with_canvas().origin
	click.button_index = MOUSE_BUTTON_LEFT
	click.button_mask = MOUSE_BUTTON_MASK_RIGHT | MOUSE_BUTTON_MASK_LEFT
	click.pressed = true
	root.push_input(click, true)
	click.pressed = false
	click.button_mask = 0
	root.push_input(click, true)
	game.touch.aim_started.emit()
	game.touch.fire_pressed.emit()
	game.touch.aim_released.emit()
	await frames(3)
	check(not game.touch._combat and game._shop_weapons() == null and not game.sidearm.visible, "No combat controls or weapon in Side B")
	check(records.outfit.current == records.outfit.Action.IDLE and not game._held_charge and not game._bullet_time, "No attack, grenade or combat focus in Side B")
	check(game._equipped == equipped and game._rounds == rounds and game.vitals.health == health, "Weapon, ammunition and health preserved")


func trade_and_death() -> void:
	var wanted = game.get_node("Wanted")
	var wallet = game.player.get_node("Wallet")
	var contact_door = await approach(Vector2(2739,1167))
	if not check(contact_door!=null and contact_door.interior_scene.ends_with("/SideBInterior.tscn"),"Reach the contact"):return
	var jewelry_hud = game.get_node("HUD/JewelryValue")
	game.stolen_goods.put("三层珍珠项链",620,"triple")
	await frames(4)
	check(jewelry_hud.gain.text == "+$620", "First common pickup shows its gain")
	game.stolen_goods.put("雕花金镯",210,"gold_bangle")
	var heart: Dictionary = Jewelry.Treasures.PIECES.ocean_heart
	game.stolen_goods.put(heart.name, heart.price, "ocean_heart")
	var sale_total := 830 + int(heart.price)
	await frames(2)
	check(jewelry_hud.gain.text == "+$210" and jewelry_hud.rare.visible, "Latest pickup and rare notice coexist")
	await frames(25)
	check(jewelry_hud.amount.text == "$830" and game.stolen_goods.bag.size() == 2,
			"Rolling common total settles without the named treasure")
	var center: float = jewelry_hud.get_global_rect().get_center().x
	for row: HBoxContainer in [jewelry_hud.get_node("Common"), jewelry_hud.rare]:
		var icon := row.get_child(0) as TextureRect
		var label := row.get_child(1) as Label
		var midpoint := (icon.global_position.x + label.get_global_rect().end.x) * 0.5
		check(absf(midpoint - center) <= 1.0, "Each jewelry row centers its icon and text")
	var before: int = wallet.balance
	wanted._accept_report(1, contact_door.global_position)
	game._touch_action(&"interact_vehicle")
	var notice: Label = game.get_node("HUD/GarageNotice")
	check(not contact_door.opened and notice.visible and "警星" in notice.text, "Street interaction explains wanted entry refusal")
	await frames(12)
	await shot("res://buildings/side_b_records/interior/art/contact_wanted_in_game.png")
	contact_door.toggle()
	await frames(25)
	game.player.global_position = contact_door.threshold_position()
	game.touch.move_finger = 0
	game.touch.movement = Vector2.UP
	await frames(40)
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	check(game._shop == null and game._door_fade == null and not paused, "An already open door cannot admit a wanted player")
	wanted._clear()
	contact_door.toggle()
	await frames(25)
	game._touch_action(&"interact_vehicle")
	await frames(28)
	check(contact_door.opened and not paused and wallet.balance == before, "Loot does not change street-door interaction")
	for tick in 180:
		game.touch.move_finger = 0
		game.touch.movement = Vector2.UP
		await physics_frame
		if game._shop:break
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	await frames(35)
	var records := game._shop as RecordShop
	if not check(records != null, "Enter Side B through the street door"):return
	var clerk: CharacterRig = records.get_node("Room/Clerk")
	check(clerk.scene_file_path == "res://characters/crowd/Resident.tscn", "Shop clerk uses the ordinary resident scene")
	var clerk_start := clerk.position
	var contact_start := records.contact.position
	for actor in [clerk, records.contact]:
		var combat: Node = actor.get_node("Combat")
		check(not combat.can_process() and not combat.is_in_group(&"npc_combat"), "Stationary staff excluded from combat")
	await shot("res://buildings/side_b_records/interior/art/sales_floor_in_game.png")
	if not await walk_records(records, Vector2(306,130)):return
	check(records._context_label().is_empty() and not records._interact(),"Shop clerk offers no interaction")
	await check_peaceful_room(records)
	if not await walk_records(records, Vector2(181,132)):return
	if not await walk_records(records, Vector2(156,108)):return
	check(records._context_label()=="开门" and not records.get_node("Room/Contact").visible,"Contact concealed outside booth")
	await shot("res://buildings/side_b_records/interior/art/partition_door_in_game.png")
	game.touch.move_finger=0
	game.touch.movement=Vector2.LEFT
	await frames(22)
	game.touch.move_finger=-1
	game.touch.movement=Vector2.ZERO
	check(not records._inside(), "Closed partition stops walking")
	if not await walk_records(records, Vector2(156,108)):return
	records._touch_action(&"interact_vehicle")
	await frames(10)
	check(records.leaf.frame > 0 and records.leaf.frame < records.leaf.hframes - 1, "Door swings through intermediate poses")
	await shot("res://buildings/side_b_records/interior/art/partition_swing_in_game.png")
	await frames(17)
	check(records.leaf.frame==6 and not paused,"Inner door only opens")
	await shot("res://buildings/side_b_records/interior/art/partition_open_in_game.png")
	check(not records._at_contact() and not records.get_node("Room/Contact").visible, "An open door does not expose the transaction from outside")
	if not await walk_records(records, Vector2(144,110)):return
	if not await walk_records(records, Vector2(133,109)):return
	if not await walk_records(records, Vector2(119,111)):return
	check(records.contact.visible and records.contact.facing == CharacterRig.Facing.FRONT, "Appraiser stays facing forward as player enters from side")
	if not await walk_records(records, Vector2(71,117)):return
	check(records._at_contact() and records.contact.visible, "Contact reachable beyond door")
	await check_peaceful_room(records)
	check(clerk.position == clerk_start and clerk.facing == CharacterRig.Facing.FRONT, "Clerk stays at the counter facing forward")
	check(records.contact.position == contact_start and records.contact.facing == CharacterRig.Facing.FRONT, "Appraiser stays at her table facing forward")
	check(records._context_label().contains(records.contact_name), "Sale prompt names the appraiser")
	await shot("res://buildings/side_b_records/interior/art/contact_in_game.png")
	wanted._accept_report(1,contact_door.global_position)
	records._touch_action(&"interact_vehicle")
	check(paused and records._sale.dialogue.sale.disabled and wallet.balance==before and game.stolen_goods.value()==sale_total, "Wanted player can talk but cannot sell")
	records._sale.close()
	await frames(2)
	wanted._clear()
	var key := InputEventAction.new()
	key.action = &"interact_vehicle"
	key.pressed = true
	root.push_input(key, true)
	var release := key.duplicate() as InputEventAction
	release.pressed = false
	root.push_input(release, true)
	var screen: Contact
	for child in records.get_children():
		if child is Contact:screen=child
	if not check(screen!=null and paused,"Contact inventory"):return
	await shot("res://buildings/side_b_records/interior/art/contact_dialogue_in_game.png")
	for line in Contact.Ines.BRIEFING:
		check(screen.dialogue.status.text == line, "Ines introduces the fixed shop job")
		if line == Contact.Ines.BRIEFING[0]:
			await capture_frame("res://buildings/side_b_records/interior/art/ines_first_job_in_game.png", "--capture-ines")
		screen.dialogue.intel.pressed.emit()
	check(game.vehicle_registry.ines_stage == Contact.Ines.Stage.JOB_UNREAD, "Accepting sends the assignment once")
	var chat = game._whatup
	chat.activate(chat.Target.INES_THREAD)
	chat.activate(chat.Target.PIN)
	check(chat.page == 1 and game.minimap.waypoint() == Contact.Ines.SHOP_PIN, "Assignment card routes to the fixed branch")
	screen.dialogue.sale.pressed.emit()
	check(screen.sheet.visible and screen.find_child("Title", true, false).text == records.contact_name, "Inventory names the same appraiser")
	check(screen.find_children("*", "Label", true, false).any(func(label): return label.text == heart.name),
			"Contact lists the named treasure")
	await shot("res://buildings/side_b_records/art/jewelry_sale_in_game.png")
	screen.confirm.pressed.emit()
	await frames(2)
	check(not paused and wallet.balance==before+sale_total and game.stolen_goods.value()==0,"One settlement")
	var cash_change = game.get_node("HUD/Cash/Icon/Change")
	check(cash_change.text == "+$%d" % sale_total and jewelry_hud.gain.text == "−$830", "Sale shows cash gain and common jewelry loss")
	for cue: Label in [cash_change, jewelry_hud.gain]:
		check(cue.is_visible_in_tree() and cue.get_global_rect().end.x < cue.get_parent().global_position.x,
				"Both changes appear left of their centered rows")
	await frames(78)
	check(not jewelry_hud.visible, "Empty jewelry row clears after the loss cue")
	var registry = game.vehicle_registry
	var stages = Contact.Ines.Stage
	check(registry.ines_stage == stages.JOB and not is_instance_valid(records._sale), "Unrelated sale leaves the first assignment active")
	registry.set_ines_stage(stages.DONE_UNREAD)
	chat.activate(chat.Target.INES_THREAD)
	chat.activate(chat.Target.PIN)
	check(chat.page == 2 and game.minimap.waypoint() == contact_door.global_position, "Callback leads back to Side B")
	records._interact()
	for line in Contact.Ines.SECOND_BRIEFING:
		check(records._sale.dialogue.status.text == line, "Second assignment briefing")
		if line == Contact.Ines.SECOND_BRIEFING[1]:
			await frames(30)
			await capture_frame("res://buildings/side_b_records/interior/art/ines_second_job_in_game.png", "--capture-ines-second")
		records._sale.dialogue.intel.pressed.emit()
	check(registry.ines_stage == stages.JEWELRY_UNREAD and not records._sale.dialogue.intel.visible, "Jewelry intel stays locked after accepting")
	check(game.stolen_goods.buy_treasure_tip(registry).contains("第二单") and registry.treasure_tips.is_empty(), "Purchase entry point enforces the lock")
	chat.activate(chat.Target.INES_THREAD)
	chat.activate(chat.Target.PIN)
	check(chat.page == 3 and game.minimap.waypoint() == Contact.Ines.JEWELER_PIN, "Second assignment routes to the fixed jewelry store")
	records._sale.close()
	await frames(2)
	game._show_street()
	var other := await enter(SITES.morrow_trinkets[0])
	other.collected.emit("银链", 50, "chain", false, false)
	check(not game.stolen_goods.has_delivery(), "Another ordinary branch cannot supply the delivery")
	game._show_street()
	wanted._clear()
	var job_shop := await enter(Contact.Ines.JEWELER_PIN)
	check(not job_shop.high_value and job_shop.security.guards.size() == 1, "The assigned ordinary shop has a guard")
	await capture_frame("res://buildings/magpie_silver/art/ines_job_shop_in_game.png", "--capture-ines-second")
	job_shop.collected.emit("现金", 100, "cash", true, false)
	check(not game.stolen_goods.has_delivery(), "Register cash does not count as jewelry")
	var display := job_shop._fittings[0]
	job_shop.visitor.position = display.position + Vector2(0, 11)
	await smash_if_glazed(job_shop, display)
	job_shop._touch_action(&"interact_vehicle")
	check(game.stolen_goods.has_delivery() and registry.ines_stage == stages.JEWELRY, "Target jewelry is carried until sale")
	chat.activate(chat.Target.PIN)
	check(game.minimap.waypoint() == Vector2(2739,1167), "Carrying the order changes the mission pin to Side B")
	var delivery_save := ConfigFile.new()
	check(delivery_save.load(registry.save_path) == OK and delivery_save.get_value("contact", "ines_bag") == game.stolen_goods.bag, "Unsold jewelry and its origin survive a checkpoint")
	game._show_street()
	var checkpoint: String = registry.save_path
	game.free()
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = checkpoint
	root.add_child(game)
	current_scene = game
	wanted = game.get_node("Wanted")
	wallet = game.player.get_node("Wallet")
	registry = game.vehicle_registry
	jewelry_hud = game.get_node("HUD/JewelryValue")
	check(game.stolen_goods.has_delivery() and game._whatup.ines_carrying, "Reload restores qualified cargo and return destination")
	contact_door = await approach(Vector2(2739,1167))
	game._show_shop(contact_door)
	records = game._shop as RecordShop
	records.visitor.position = Vector2(156,108)
	records._interact()
	await frames(25)
	records.visitor.position = Vector2(71,117)
	records._interact()
	var due: int = game.stolen_goods.value()
	var prior: int = wallet.balance
	records._sale.dialogue.sale.pressed.emit()
	check(registry.ines_stage == stages.JEWELRY and not game._whatup.ines_unread(), "Inspecting the sale does not complete it or issue a referral")
	records._sale.confirm.pressed.emit()
	await frames(2)
	check(registry.ines_stage == stages.INTEL_UNREAD and wallet.balance == prior + due and game.stolen_goods.bag.is_empty(), "Confirmed sale pays and unlocks tips")
	wallet.total_spent = 500_000
	registry.mateo_stage = registry.Mateo.Stage.SOLD
	registry.buy_intel(false)
	check(registry.has_pending_intel(Contact.Specialty.LUXURY_CAR), "Mateo has an open lead")
	check(records._interact() and records._sale.dialogue.sale.disabled, "Intel is available without stolen goods")
	var tips := records._sale
	var funds: int = wallet.balance
	check(not tips.dialogue.intel.disabled and tips.dialogue.intel.text == "领取免费珠宝情报", "Ines offers her free jewelry tip while Mateo has an active lead")
	tips.dialogue.intel.pressed.emit()
	var orders: Dictionary = game.stolen_goods.treasure_tips
	check(orders.size() == 1 and wallet.balance == funds and registry.ines_stage == stages.FREE_TIP_CLAIMED, "One free reservation")
	check(game._whatup.ines_unread() and not registry.elias_referral_read, "Claiming jewelry intel in person leaves the independent referral unread")
	check(tips.dialogue.intel.disabled, "Pending treasure locks the next tip")
	check(game.stolen_goods.buy_treasure_tip(registry) == Contact.Registry.PENDING_INTEL, "Treasure purchase entry point also blocks a duplicate")
	wallet.collect(5000)
	tips.dialogue.intel.pressed.emit()
	if not check(orders.size() == 1 and wallet.balance == funds + 5000, "Second reservation rejected before charging"):return
	check(wallet.total_spent == 500_000, "Jewelry intel does not advance membership")
	var tipped_shop: String = orders.keys()[0]
	var piece_id: String = orders[tipped_shop]
	check(Jewelry.Treasures.PIECES[piece_id].name in tips.dialogue.status.text and Contact.StolenGoods.SHOP_NAMES[tipped_shop] in tips.dialogue.status.text, "Tip identifies the item and the storefront")
	await shot("res://buildings/side_b_records/interior/art/treasure_intel_dialogue_in_game.png")
	var disk := ConfigFile.new()
	check(disk.load(game.vehicle_registry.save_path) == OK and disk.get_value("contact", "treasures", {}) == orders, "Uncollected treasure survives a save")
	tips.close()
	await frames(2)
	if not await walk_records(records, Vector2(119,111)):return
	if not await walk_records(records, Vector2(133,109)):return
	if not await walk_records(records, Vector2(147,111)):return
	if not await walk_records(records, Vector2(158,112)):return
	records._touch_action(&"interact_vehicle")
	await frames(25)
	check(records.leaf.frame==0,"Reclose partition from public side")
	if not await walk_records(records, Vector2(185,147)):return
	if not await walk_records(records, Vector2(306,150)):return
	if not await walk_records(records, Vector2(306,223)):return
	game.touch.move_finger=0
	game.touch.movement=Vector2.DOWN
	await frames(36)
	game.touch.move_finger=-1
	game.touch.movement=Vector2.ZERO
	await frames(40)
	if not check(game._shop == null and not paused, "Leave through street door"):return
	game.stolen_goods.advance(10000, Vector2.INF)
	var shop := await enter(SITES.magpie_silver[0])
	if not shop:return
	shop.visitor.position = shop._fittings[0].position+Vector2(0,11)
	await smash_if_glazed(shop, shop._fittings[0])
	shop._touch_action(&"interact_vehicle")
	check(wanted.level == 2 and game.get_node("HUD/WantedStars")._offense.text == "抢劫",
			"An ordinary jewelry robbery starts at two stars with a robbery caption")
	var heard := false
	var saw_lights := false
	for tick in 3600:
		await physics_frame
		if shop.warning:
			heard = heard or shop.warning.siren.playing
			if shop.warning.lights and not saw_lights:
				saw_lights = true
				await shot("res://buildings/magpie_silver/art/entrance_warning_in_game.png")
		if not wanted._inside_units.is_empty():
			break
	check(heard and saw_lights, "Approaching police give audible and visible warning")
	check(not wanted._inside_units.is_empty() and wanted._inside_units[0].trip != null, "A real cruiser crew reached the jewelry shop")
	await shot("res://buildings/magpie_silver/art/officer_in_game.png")
	game.stolen_goods.put(heart.name, heart.price, "ocean_heart")
	before = wallet.balance
	game.vitals.take_damage(10000)
	await frames(50)
	await shot("res://ui/player_death/art/death_in_game.png")
	await frames(135)
	check(game._shop==null and game.vitals.health>0 and wanted.level==0 and game.stolen_goods.bag.is_empty() and not jewelry_hud.visible,"Indoor death")
	check(wallet.balance==floori(before * 0.5),"Retain half of carried cash")
	check(game.player.position.distance_to(Vector2(4533,-1191))<16,"Hospital entrance")
	await shot("res://ui/player_death/art/hospital_in_game.png")
	before = wallet.balance
	game.player.position = SITES.taven[0]
	game.vitals.take_damage(10000)
	await frames(180)
	check(wallet.balance==floori(before * 0.5) and game.player.position.distance_to(Vector2(4533,-1191))<16,"Street death")


	var sites := {"MagpieInterior": "magpie_silver", "MorrowInterior": "morrow_trinkets", "OrlaInterior": "orla_gold", "NacreInterior": "shell_gallery", "TavenInterior": "taven"}
	game.stolen_goods.advance(10000, Vector2.INF)
	var tipped := await enter(SITES[sites[tipped_shop]][0])
	if not check(tipped != null and tipped._treasure_id == piece_id and tipped._treasure_case != null, "Reserved treasure is on its own display even after restock"):return
	var fixture := tipped._treasure_case
	tipped.visitor.position = fixture.position + Vector2(0, 11)
	await shot("res://buildings/side_b_records/interior/art/treasure_intel_display_in_game.png")
	await smash_if_glazed(tipped, fixture)
	tipped._touch_action(&"interact_vehicle")
	check(game.stolen_goods.bag.has(Jewelry.Treasures.PIECES[piece_id].name) and not orders.has(tipped_shop), "Taking the tipped treasure clears exactly that reservation")
	check(disk.load(game.vehicle_registry.save_path) == OK and disk.get_value("contact", "treasures", {}).is_empty() and disk.get_value("contact", "ines_job") == stages.FREE_TIP_CLAIMED, "Claimed tip cleared and free redemption preserved")
	wallet.collect(5000)
	before = wallet.balance
	game.stolen_goods.buy_treasure_tip(registry)
	check(orders.size() == 1 and wallet.balance == before - 5000, "Next tip is available at full price after collection")


func _run() -> void:
	capture = "--capture" in OS.get_cmdline_user_args()
	game = load("res://world/IslandGame.tscn").instantiate()
	var save_path := OS.get_temp_dir().path_join("test_jewelry_shops_%d_%d.cfg" % [OS.get_process_id(), Time.get_ticks_usec()])
	game.vehicle_registry.save_path = save_path
	root.add_child(game)
	current_scene = game
	while game._leaving_hospital:
		await physics_frame
	for key: String in SITES:
		await visit(key)
		if failed:break
	if not failed:await glass_shot_and_reentry()
	if not failed:await security_and_warning()
	if not failed:await trade_and_death()
	game.queue_free()
	await process_frame
	# The mixer drains playback on wall time even when --fixed-fps advances the test faster.
	for tick in 10:
		OS.delay_msec(30)
		await process_frame
	print("Jewelry interiors ", "FAILED" if failed else "verified")
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(save_path)
	quit(1 if failed else 0)
