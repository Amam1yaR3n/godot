extends SceneTree
## Run with --headless --fixed-fps 60 -s res://world/main_island/test_jewelry_shops.gd.
## A graphical run with -- --capture writes native frames into each shop's art folder.
const Jewelry := preload("res://buildings/jewelry/jewelry_interior.gd")
const Contact := preload("res://buildings/jewelry/contact.gd")
const Officer := preload("res://characters/police/officer.gd")
const SITES := {
	"magpie_silver": [Vector2(-7580,10715),3],
	"morrow_trinkets": [Vector2(12578,-8512),4],
	"orla_gold": [Vector2(-38,5136),6],
	"shell_gallery": [Vector2(11293,-5005),6],
	"taven": [Vector2(-15472,10474),11]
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
	if not capture:
		return
	await RenderingServer.frame_post_draw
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
	var rig := shop.visitor
	var start := rig.position
	var probe := CharacterBody2D.new()
	probe.collision_layer = 0
	probe.collision_mask = rig.collision_mask
	var footprint := CollisionShape2D.new()
	var body := CircleShape2D.new()
	body.radius = 12
	footprint.shape = body
	probe.add_child(footprint)
	shop.get_node("Room").add_child(probe)
	var seen := {Vector2i.ZERO: true}
	var queue: Array[Vector2i] = [Vector2i.ZERO]
	var found := {}
	var index := 0
	# Sample the actual character's swept shape. A full route runs from the
	# entrance to a usable side of every counter, including the annexes.
	while index < queue.size() and found.size() < shop._fittings.size():
		var cell := queue[index]
		index += 1
		var point := start + Vector2(cell)*4
		var pose := probe.global_transform
		pose.origin = point
		for fixture in shop._fittings:
			if found.has(fixture):
				continue
			var target := fixture.position+Vector2(0,14)
			if point.distance_to(target)<=13 and not probe.test_move(pose,target-point):
				found[fixture] = target
		for step in [Vector2i.UP,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT]:
			var next: Vector2i = cell+step
			var move := Vector2(step)*4
			if seen.has(next) or not Rect2(Vector2.ZERO,shop.room_size).has_point(point+move):
				continue
			if not probe.test_move(pose,move):
				seen[next] = true
				queue.append(next)
	probe.free()
	return found


func leave(shop: Jewelry) -> void:
	shop.visitor.position = shop.exit_point - Vector2(0,9)
	game.touch.move_finger = 0
	game.touch.movement = Vector2.DOWN
	await frames(65)
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	check(game._shop==null and not paused,"Exit at any time")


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
			var rank := shop.security_stars()
			var expected := Officer.Weapons.new()
			expected.configure(Officer.Weapons.for_officer(rank, actor.appearance_seed), rank,
					Officer.Weapons.ammo_for_officer(rank, posmod(hash(actor.appearance_seed), 100)))
			check(issue.gun == expected.gun and issue.parts == expected.parts and issue.damage == expected.damage
					and issue.ammo_level == expected.ammo_level, folder + " issues the police firearm loadout")
			check(guard.armor.equipped == Officer.PatrolArmor.issue(actor.appearance_seed, rank).equipped,
					folder + " issues the police vest")
			check(not actor.weapon or not actor.weapon.visible, folder + " guard holsters while on duty")
	else:
		check(not shop.security, folder + " ordinary security")
	var faces := reachable_faces(shop)
	check(shop._fittings.size()==int(SITES[folder][1])+2,folder+" register, safe and cases")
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
		shop._touch_action(&"interact_vehicle")
		await frames(4)
		if kind>0:
			var moving := fixture.get_child(fixture.get_child_count()-1) as Sprite2D
			check(moving and moving.hframes==7 and moving.frame>0 and moving.frame<6,
					folder+" opening animation "+str(fixture.name))
			if kind==2 and folder=="taven":await shot(path+"safe_opening_in_game.png")
		elif fixture.get_meta("glass"):
			check(fixture.get_node("Glass").frame==1,folder+" first impact cracks the pane")
		await frames(15)
		if kind==2 and folder=="taven":await shot(path+"safe_contents_in_game.png")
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
			expected += price*(1 if solo or kind==2 else 2)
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
	check(shop.bubbles.is_physics_processing(), folder+" replenished shop can greet again")
	await leave(shop)
	print("Verified ",folder," reachable cases, interaction states, re-entry and replenishment")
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
		shop.visitor.position = Vector2(camera.position.x, 107)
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
		check(not security.live_cameras.has(camera), "Aimed shot disables only the struck camera")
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
	shop.visitor.position = Vector2(active_cam.position.x, 107)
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
	var sirens: Array[float] = []
	for rank in [1,5]:
		var warning := preload("res://buildings/jewelry/door_warning.gd").new()
		root.add_child(warning)
		var first_sound := -1.0
		var light := -1.0
		for tick in 900:
			var can_enter := warning.advance(1.0/60.0,rank,Vector2(200,230),Vector2(124,140))
			if warning.siren.playing and first_sound<0:first_sound=warning.elapsed
			if warning.lights and light<0:light=warning.elapsed
			if can_enter:
				check(first_sound>0 and light>first_sound and absf(warning.elapsed-light-warning.LEAD)<0.03,
						"Same warning interval at rank %d" % rank)
				break
		sirens.append(first_sound)
		warning.free()
	check(sirens[1]<sirens[0],"Higher stars bring the siren forward")


func trade_and_death() -> void:
	var wanted = game.get_node("Wanted")
	var wallet = game.player.get_node("Wallet")
	var contact_door = await approach(Vector2(2739,1167))
	if not check(contact_door!=null and contact_door.scene_file_path==game.CONTACT_DOOR,"Reach the contact"):return
	game.stolen_goods.put("三层珍珠项链",620,"triple")
	game.stolen_goods.put("雕花金镯",210,"gold_bangle")
	var heart: Dictionary = Jewelry.Treasures.PIECES.ocean_heart
	game.stolen_goods.put(heart.name, heart.price, "ocean_heart")
	var sale_total := 830 + int(heart.price)
	var jewelry_hud := game.get_node("HUD/JewelryValue") as HBoxContainer
	check(jewelry_hud.visible and jewelry_hud.get_node("Amount").text == "$830"
			and jewelry_hud.get_node("Icon").texture.get_width() == 16 and game.stolen_goods.bag.size() == 2,
			"Common jewelry HUD is separate from named treasures")
	var before: int = wallet.balance
	wanted._accept_report(1,contact_door.global_position)
	game._touch_action(&"interact_vehicle")
	check(wallet.balance==before and game.stolen_goods.value()==sale_total and not paused,"Reject sale while wanted")
	wanted._clear()
	game._touch_action(&"interact_vehicle")
	var screen: Contact
	for child in game.get_children():
		if child is Contact:screen=child
	if not check(screen!=null and paused,"Contact inventory"):return
	check(screen.find_children("*", "Label", true, false).any(func(label): return label.text == heart.name),
			"Contact lists the named treasure")
	await shot("res://buildings/side_b_records/art/jewelry_sale_in_game.png")
	screen.confirm.pressed.emit()
	await frames(2)
	check(not paused and wallet.balance==before+sale_total and game.stolen_goods.value()==0,"One settlement")
	check(not jewelry_hud.visible, "Selling clears the common HUD")
	var shop := await enter(SITES.magpie_silver[0])
	if not shop:return
	shop.visitor.position = shop._fittings[0].position+Vector2(0,11)
	shop._touch_action(&"interact_vehicle")
	check(wanted.level == 2 and game.get_node("HUD/WantedStars")._offense.text == "抢劫",
			"An ordinary jewelry robbery starts at two stars with a robbery caption")
	await frames(550)
	check(shop.warning.lights and shop.warning.siren.playing and not wanted._inside_unit,"Siren and red/blue before entry")
	await shot("res://buildings/magpie_silver/art/entrance_warning_in_game.png")
	await frames(300)
	check(wanted._inside_unit!=null,"Responding officer entered")
	await shot("res://buildings/magpie_silver/art/officer_in_game.png")
	game.stolen_goods.put(heart.name, heart.price, "ocean_heart")
	before = wallet.balance
	game.vitals.take_damage(10000)
	await frames(50)
	await shot("res://ui/player_death/art/death_in_game.png")
	await frames(135)
	check(game._shop==null and game.vitals.health>0 and wanted.level==0 and game.stolen_goods.bag.is_empty() and not jewelry_hud.visible,"Indoor death")
	check(wallet.balance==before-roundi(before*.2),"20 percent of all cash")
	check(game.player.position.distance_to(Vector2(4533,-1191))<16,"Hospital entrance")
	await shot("res://ui/player_death/art/hospital_in_game.png")
	before = wallet.balance
	game.player.position = SITES.taven[0]
	game.vitals.take_damage(10000)
	await frames(180)
	check(wallet.balance==before-roundi(before*.2) and game.player.position.distance_to(Vector2(4533,-1191))<16,"Street death")


func _run() -> void:
	capture = "--capture" in OS.get_cmdline_user_args()
	game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	for key: String in SITES:
		await visit(key)
		if failed:break
	if not failed:await security_and_warning()
	if not failed:await trade_and_death()
	game.queue_free()
	await process_frame
	await create_timer(0.3).timeout
	print("Jewelry interiors ", "FAILED" if failed else "verified")
	quit(1 if failed else 0)
