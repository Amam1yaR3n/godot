extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const Resident := preload("res://characters/crowd/Resident.tscn")
const ART := "res://characters/items/art/"
var game: Game
var failed := false


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func frames(count: int) -> void:
	for tick in count:
		await physics_frame


func hold_aim(direction: Vector2, ticks: int) -> void:
	for tick in ticks:
		game.touch.aim_direction = direction
		await physics_frame


func capture() -> void:
	# Stand clear of the bicycles parked directly below the spawn point.
	game.player.position += Vector2(212, 41)
	var tile := Vector2i(176, 190)
	var strip := Image.create_empty(tile.x * 4, tile.y, false, Image.FORMAT_RGB8)
	var directions := [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]
	for index in directions.size():
		await hold_aim(directions[index], 120)
		await RenderingServer.frame_post_draw
		check(game.sidearm.is_visible_in_tree() and game.camera.scoped and is_equal_approx(game.camera.zoom.x, game.camera.SCOPED_ZOOM), "Capture the equipped, scoped pose")
		check(game.muzzle.global_transform.x.normalized().dot(directions[index]) > 0.99, "Muzzle follows each aim direction")
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Use the project's native game window")
		if failed:
			return
		if index == 0:
			check(frame.save_png(ART + "sniper_aim_in_game.png") == OK, "Save scoped street view")
		var feet := Vector2i(root.get_final_transform() * game.player.get_global_transform_with_canvas().origin)
		frame.convert(Image.FORMAT_RGB8)
		strip.blit_rect(frame, Rect2i(feet - tile / 2 - Vector2i(0, 22), tile), Vector2i(index * tile.x, 0))
	check(strip.save_png(ART + "sniper_facings_in_game.png") == OK, "Save four native crops")


const Parts := Game.Arsenal.SniperParts
const WORKBENCH_ART := "res://buildings/ridge_arms/workbench/art/"


func hand_error(local_point: Vector2) -> float:
	var palm := game.player.hands[CharacterRig.Hand.LEFT].position
	return palm.distance_to(game.player.to_local(game.sidearm.to_global(local_point)))


func part_in_slot(slot: int, variant: int) -> void:
	var i := game.Arsenal.slot_part(game.arsenal.sniper_fitted,slot,Parts.PARTS)
	if variant:
		game.arsenal.install(slot*3+variant-1,true,game.SNIPER)
	elif i>=0:
		game.arsenal.install(i,false,game.SNIPER)


func hand_frame(strip: Image, col: int, row: int) -> void:
	await RenderingServer.frame_post_draw
	var shot := root.get_texture().get_image()
	check(shot.get_size()==Vector2i(2304,1280),"Full-size scoped hand captures")
	shot.convert(Image.FORMAT_RGB8)
	var tile := Vector2i(260,176)
	var center := Vector2i(root.get_final_transform()*game.player.get_global_transform_with_canvas().origin)
	strip.blit_rect(shot,Rect2i(center-tile/2-Vector2i(0,28),tile),Vector2i(col,row)*tile)


func glass_frame(sheet: Image, col: int, row: int) -> void:
	await RenderingServer.frame_post_draw
	var shot := root.get_texture().get_image()
	check(shot.get_size()==Vector2i(2304,1280),"Capture reticle at delivery resolution")
	shot.convert(Image.FORMAT_RGB8)
	var tile := Vector2i(84,72)
	var center := Vector2i(root.get_final_transform()*game.aim_cursor.get_global_transform_with_canvas().origin)
	sheet.blit_rect(shot,Rect2i(center-tile/2,tile),Vector2i(col,row)*tile)


func fitted_facings(sheet: Image, row: int) -> void:
	var directions := [Vector2.RIGHT,Vector2.LEFT,Vector2.UP,Vector2.DOWN]
	var tile := Vector2i(244,252)
	for i in directions.size():
		game.touch.aim_direction = directions[i]
		game._set_aim_cursor(true)
		game.aim_at(game._aim_target())
		await frames(16)
		await RenderingServer.frame_post_draw
		var shot := root.get_texture().get_image()
		check(shot.get_size()==Vector2i(2304,1280),"Native fitted rifle facings")
		shot.convert(Image.FORMAT_RGB8)
		var center := Vector2i(root.get_final_transform()*game.player.get_global_transform_with_canvas().origin)
		sheet.blit_rect(shot,Rect2i(center-tile/2-Vector2i(0,30),tile),Vector2i(i,row)*tile)
	game.touch.aim_direction = Vector2.RIGHT


func check_parts() -> void:
	var inv := game.arsenal
	var gun := game.SNIPER
	var ammo := inv.Ammo.RIFLE
	inv.wallet.collect(4000)
	game.player.position += Vector2(212,41)
	game.touch.aim_direction = Vector2.RIGHT
	await frames(12)
	game.set_process(false)
	var strip: Image
	if "--sniper-art" in OS.get_cmdline_user_args():
		strip = Image.create_empty(260*5,176*4,false,Image.FORMAT_RGB8)
	var worst := 0.0
	for mag in 4:
		part_in_slot(Parts.Slot.MAGAZINE,mag)
		for fore in 4:
			part_in_slot(Parts.Slot.FOREND,fore)
			for dir: Vector2 in [Vector2.RIGHT,Vector2.LEFT,Vector2.UP,Vector2.DOWN]:
				game.touch.aim_direction = dir
				game.aim_at(game._aim_target())
				var support: Vector2 = Parts.PALMS[fore] - game.RIFLE_ART[gun].grip
				worst = maxf(worst,hand_error(support))
				var picture := strip!=null and fore==mag and dir==Vector2.RIGHT
				if picture:
					await hand_frame(strip,0,mag)
				inv.loaded[gun]=0
				inv.reserve[ammo]=9
				game._start_reload()
				var seq := game._reload
				seq.pause()
				var loop := mag==3
				var speed := game.RELOAD_DURATION/float(game._scoped.reload)
				var saving := Parts.EMPTY_PULL_SAVING if loop else 0.0
				var total := float(game._scoped.reload)-saving
				var seat := game.CARBINE_SEAT/speed-saving
				check(game.reload_magazine.texture==game.SCOPED_MAGAZINES[mag],"Correct detachable magazine")
				seq.custom_step(0.20)
				check(game.reload_magazine.visible,"Left palm extracts magazine")
				var grab: Vector2 = Parts.GRABS[mag]
				var hidden := game.reload_magazine.region_rect.position.y
				var held_point := Vector2(grab.x*2,grab.y*2-hidden)
				var error := game.player.to_local(game.reload_magazine.to_global(held_point)).distance_to(game.player.hands[CharacterRig.Hand.LEFT].position)
				check(error<0.01,"Visible magazine contact follows fingers under rotation and mirroring")
				if picture:
					await hand_frame(strip,1,mag)
				seq.custom_step(seat-0.30)
				check(game.reload_magazine.visible and inv.loaded[gun]==0 and inv.reserve[ammo]==9,"Visible advancing magazine, no early credit")
				if picture:
					await hand_frame(strip,2,mag)
				seq.custom_step(0.12)
				check(not game.reload_magazine.visible and inv.loaded[gun]==inv.capacity(gun),"Seat credits fitted magazine only once")
				if picture:
					await hand_frame(strip,3,mag)
				seq.custom_step(total-seat-0.04)
				check(game._reload!=null,"Return lasts to advertised duration")
				seq.custom_step(0.03)
				check(not game._reload and inv.reserve[ammo]==9-inv.capacity(gun),"Reload completes and conserves shared reserve")
				worst = maxf(worst,hand_error(support))
				if picture:
					await hand_frame(strip,4,mag)
	check(worst<=0.71,"Four grips, four magazines and four facings return to the drawn fore-end (%.3f)"%worst)
	if strip:
		check(strip.save_png(WORKBENCH_ART+"sniper_reload_contacts.png")==OK,"Native hand sequence")
	# A nonempty loop magazine uses the base timing. Interrupt on either side of the seat.
	for elapsed in [0.40,1.40]:
		inv.loaded[gun]=1
		inv.reserve[ammo]=8
		game._start_reload()
		check(not game._pull_loop,"Nonempty loop uses normal pull")
		game._reload.pause()
		game._reload.custom_step(elapsed)
		game._equip(game.PISTOL)
		var seated: int = inv.capacity(gun) if elapsed>1.3 else 1
		check(inv.loaded[gun]==seated and inv.reserve[ammo]==9-seated and not game.reload_magazine.visible,"Weapon switch during reload")
		game._equip(gun)
	var cursor := game.aim_cursor
	var glasses: Image
	var facings: Image
	if strip:
		glasses = Image.create_empty(5*84,2*72,false,Image.FORMAT_RGB8)
		glasses.fill(Color("#323e3c"))
		facings = Image.create_empty(4*244,3*252,false,Image.FORMAT_RGB8)
	game.touch.aim_direction = Vector2.RIGHT
	for v in range(1,4):
		part_in_slot(Parts.Slot.OPTIC,v)
		part_in_slot(Parts.Slot.STOCK,v)
		part_in_slot(Parts.Slot.FOREND,v)
		part_in_slot(Parts.Slot.RETICLE,v)
		part_in_slot(Parts.Slot.FINISH,v)
		part_in_slot(Parts.Slot.MAGAZINE,v)
		if facings:
			await fitted_facings(facings,v-1)
		game._set_aim_cursor(true)
		var camera := game.camera
		check(is_equal_approx(camera.target_zoom(),[0.58,0.44,0.50][v-1]),"Lens zoom")
		check(is_equal_approx(camera.scoped_lead,[94,194,132][v-1]),"Combined camera lead")
		check(is_equal_approx(game._scoped.move,[1.08,0.89,1.03][v-1]),"Combined aiming walk speed")
		check(is_equal_approx(camera.enter_time,[0.85,1.0,0.864][v-1]),"Stacked opening time factors")
		check(is_equal_approx(camera.leave_time,0.75 if v==3 else 1.0),"Release response")
		check(is_equal_approx(camera.settle_time,0.75 if v==2 else 1.0),"Pan settling")
		check(is_equal_approx(camera.micro_lead,0.8 if v==3 else 1.0),"Small-input lead")
		check(cursor.glass==v and game._spread_angle()==0.0,"Equipped HUD reticle, zero spread")
		if v==1 and glasses:
			await glass_frame(glasses,0,1)
		if v==2:
			for phase in 5:
				game._shot_cooldown[gun] = maxf(0.0,1.05*(1.0-phase/4.0)-0.0001)
				game._set_aim_cursor(true)
				check(cursor.glass_state==phase,"Cooldown ring advances each quarter")
				if glasses:
					await glass_frame(glasses,phase,0)
		if v==3:
			for n in 4:
				inv.loaded[gun]=n
				game._set_aim_cursor(true)
				check(cursor.glass_state==n,"Reticle follows actual loaded rounds")
				if glasses:
					await glass_frame(glasses,4-n,1)
			camera.touch_scope_pressure = 0.2
			camera._process(2.0)
			var displacement := camera._subject.global_transform.basis_xform(camera.position-camera._anchor)
			check(absf(displacement.length()-132*0.2*0.8)<0.05,"Canvas attenuates small camera motions")
			camera.touch_scope_pressure = 1.0
			camera._process(2.0)
			displacement = camera._subject.global_transform.basis_xform(camera.position-camera._anchor)
			check(absf(displacement.length()-132)<0.05 and absf(camera.zoom.x-0.50)<0.001,"Full stick retains the optical lead and zoom")
	if glasses:
		check(facings.save_png(WORKBENCH_ART+"sniper_fitted_facings.png")==OK,"All three fitted sets in four directions")
		check(glasses.save_png(WORKBENCH_ART+"sniper_reticles.png")==OK,"Native reticle states")
	for slot in 6:
		part_in_slot(slot,0)
	inv.loaded[gun]=5
	inv.reserve[ammo]=0
	game._shot_cooldown[gun]=0
	game.touch.aim_direction=Vector2.ZERO
	game._set_aim_cursor(false)
	game.set_process(true)
	print("Scoped rifle: 64 magazine/fore-end/facing combinations, maximum return error %.3f local pixels." % worst)


func add_sedan(at: Vector2) -> VehicleChassis:
	var car: VehicleChassis = Sedan.instantiate()
	car.position = at
	game.get_node("Objects").add_child(car)
	return car


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.arsenal.ammo_upgrade_path = ""
	root.add_child(game)
	current_scene = game
	game.get_node("Wanted").set_physics_process(false)
	# Keep passing traffic and reactions to raised weapons out of the pose fixture.
	game.traffic.set_physics_process(false)
	game.get_node("Pedestrians").set_physics_process(false)
	game.set_physics_process(false)
	var inv := game.arsenal
	inv.wallet.collect(inv.GUNS[game.SNIPER].price)
	check(inv.buy_weapon(game.SNIPER), "Purchase the sniper rifle")
	var key := InputEventAction.new()
	key.action = &"equip_long_gun"
	key.pressed = true
	root.push_input(key, true)
	check(game._equipped == game.SNIPER, "Select the purchased rifle")
	await hold_aim(Vector2.RIGHT, 150)
	check(game.sniper_art.is_visible_in_tree() and game.sniper_art.texture == game.SNIPER, "Show the loaded rifle")
	check(game.sniper_art.to_global(Vector2(176, 24)).is_equal_approx(game.muzzle.global_position), "Drawn barrel meets the shot origin")
	check(is_equal_approx(game.camera.zoom.x, game.camera.SCOPED_ZOOM), "Scope settles at wider zoom")
	check(game.camera.position.x * game.player.global_scale.x > game.camera.MAX_AIM_LEAD * 3, "Scope leads farther")
	if "--capture" in OS.get_cmdline_user_args():
		await capture()
	game.touch.aim_direction = Vector2.ZERO
	await frames(120)
	check(is_equal_approx(game.camera.zoom.x, game.camera.WALK_ZOOM), "Releasing aim restores walking zoom")

	await check_parts()

	# Isolate ordered intersections from the map and population simulation.
	game.player.global_position = Vector2(30000, 30000)
	var start := game.player.to_global(game.player.aim_center)
	var front := add_sedan(start + Vector2(180, 8))
	var second := add_sedan(start + Vector2(480, 8))
	var behind := add_sedan(start + Vector2(1100, 8))
	var far := add_sedan(start + Vector2(game.SNIPER_RANGE + 120, 8))
	var actor: CharacterRig = Resident.instantiate()
	actor.position = game.player.position + Vector2(920, 0)
	game.get_node("Objects").add_child(actor)
	var npc: Game.NpcCombat = actor.get_node("Combat")
	npc.health = 150
	var target := actor.to_global(actor.aim_center)
	await frames(2)
	game.touch.aim_direction = Vector2.RIGHT
	game.touch.firing = true
	game._try_fire(target)
	game._try_fire(target)
	await frames(75)
	game.touch.firing = false
	game.touch.aim_direction = Vector2.ZERO
	var damage: int = game.SHOT_DAMAGE[game.SNIPER]
	var body_damage := roundi(damage * front.condition.GUNFIRE_DAMAGE_SCALE)
	check(inv.loaded[game.SNIPER] == 4, "Holding fire through the cooldown still spends only one round")
	check(front.condition.health == front.condition.max_health - body_damage and second.condition.health == second.condition.max_health - body_damage, "Each pierced chassis takes one hit")
	check(npc.health == 150 - damage and behind.condition.health == behind.condition.max_health, "First character stops the long-range shot")

	actor.free()
	var wall := StaticBody2D.new()
	var collider := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(8, 160)
	collider.shape = rect
	wall.add_child(collider)
	wall.position = start + Vector2(740, 0)
	game.add_child(wall)
	await frames(70)
	game._try_fire(target)
	check(behind.condition.health == behind.condition.max_health, "Solid wall stops a piercing shot")
	wall.free()
	await frames(70)
	game._try_fire(target)
	check(behind.condition.health == behind.condition.max_health - body_damage and far.condition.health == far.condition.max_health, "Long-range hit respects maximum range")

	inv.reserve[inv.Ammo.RIFLE] = 2
	game._start_reload()
	await frames(22)
	check(game.sniper_art.texture == game.MAGAZINE_ART[game.SNIPER].empty and game.reload_magazine.visible, "Magazine leaves the rifle during reload")
	check(game.reload_magazine.scale.abs().is_equal_approx(game.sniper_art.scale), "Detached magazine uses the held artwork density")
	await frames(110)
	check(game.sniper_art.texture == game.SNIPER, "Restore the loaded rifle after seating the magazine")
	check(inv.loaded[game.SNIPER] == 4 and inv.reserve[inv.Ammo.RIFLE] == 0 and not game._reload, "Partial reload conserves shared ammunition")
	game.free()
	if not failed:
		print("Sniper rifle checks passed.")
	quit(int(failed))
