extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Patrol := preload("res://characters/police/patrol_armor.gd")
const Officer := Game.Traffic.CruiserDriver.Officer
const OfficerScene := Game.Traffic.CruiserDriver.OfficerScene
var game: Game
var failed := false


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func check_issued_armor() -> void:
	const Model := Patrol.Armor.Model
	var expected := [-1, -1, Model.B01, Model.B01, Model.D24, Model.P30, Model.P30]
	for stars in expected.size():
		for appearance_seed in [1, 8043]:
			var actor: Officer = OfficerScene.instantiate()
			actor.appearance_seed = appearance_seed
			actor.prepare_appearance(stars)
			check(actor.combat.armor.equipped == expected[stars], "Fixed armor for rank %d" % stars)
			var twin: Officer = OfficerScene.instantiate()
			twin.appearance_seed = appearance_seed
			twin.prepare_appearance(stars)
			check(twin.walk_texture == actor.walk_texture and twin.fall_parts_texture == actor.fall_parts_texture,
				"Matching uniforms share their generated textures")
			check(twin.combat.armor != actor.combat.armor, "Each officer owns the condition of their vest")
			twin.free()
			actor.free()


func check_seated_preparation() -> void:
	var actor: Officer = OfficerScene.instantiate()
	actor.appearance_seed = 19732
	actor.prepare_seated(3)
	check(actor.uniform_image != null and actor.needs_gait(), "Recruit has cabin artwork before generating gait")
	var vest := actor.combat.armor
	check(actor.advance_gait() and actor.needs_gait(), "Walk and run textures use separate jobs")
	actor.prepare_appearance()
	check(not actor.needs_gait() and actor.run_texture != null and actor.combat.armor == vest,
		"Immediate dismount completes the uniform and preserves the issued vest")
	actor.free()


func run() -> void:
	check_seated_preparation()
	check_issued_armor()
	game = load("res://world/IslandGame.tscn").instantiate()
	game.arsenal.ammo_upgrade_path = ""
	root.add_child(game)
	current_scene = game
	var wanted := game.get_node("Wanted")
	var crowd := game.get_node("Pedestrians")
	wanted.set_physics_process(false)
	game.traffic.set_physics_process(false)
	crowd.set_physics_process(false)
	await physics_frame
	var previous := -1
	for rank in range(preload("res://world/main_island/wanted.gd").MAX_LEVEL + 1):
		game.traffic._rng.seed = 19893
		var armored := 0
		for roll in 10000:
			armored += int(game.traffic._cruiser_for_rank(rank) == Game.Traffic.ArmoredCruiser)
		check(armored == 0 if rank == 0 else armored > previous, "Armored dispatch increases at each rank")
		check(absf(armored / 100.0 - Game.Traffic.ARMORED_PERCENT[rank]) < 1.5, "Armored dispatch percentage")
		previous = armored
	wanted.level = 6
	game.traffic._rng.seed = 325
	var trip := game.traffic.dispatch_cruiser(game.player.position, Rect2(game.player.position - Vector2(300,160),Vector2(600,320)))
	if not trip:
		push_error("Dispatch did not find a road")
		quit(1)
		return
	check(trip.car.scene_file_path == Game.Traffic.ArmoredCruiser.resource_path, "Live six-star armored dispatch")
	check(trip.car.condition.max_health == 673, "Dispatched armored cruiser uses the stock health rating")
	var cabin := trip.car.driver_view as Game.Traffic.CruiserDriver
	for occupant in [cabin.officer, cabin.passenger]:
		if occupant:
			var expected := Patrol.Armor.Model.P30
			check(occupant.get_node("Combat").armor.equipped == expected, "Dispatch uses the live rank for each seat")
	# Offscreen dispatch issues equipment immediately and finishes the first card on a later frame.
	check(cabin.texture == null, "Offscreen dispatch deferred its driver portrait")
	for frame in 12:
		await process_frame
		if cabin.texture:
			break
	check(cabin.texture != null, "The deferred driver portrait finished")
	var seated_texture := cabin.texture
	var officer := cabin.release_officer()
	var combat: Game.NpcCombat = officer.get_node("Combat")
	var armor := combat.armor
	check(armor.equipped >= 0, "Fixture dispatches an armored officer")
	if armor.equipped >= 0:
		game.player.position = Vector2(-3200,-3200)
		var location := game.player.position + Vector2(85,0)
		crowd.disembark_driver(location, trip.car, officer.appearance_seed, {}, officer)
		await physics_frame
		var raw := int(game._pistol.damage)
		var health := combat.health
		var capacity := armor.remaining[armor.equipped]
		var reduction := float(Patrol.Armor.MODELS[armor.equipped].resist[0]) * 0.01
		game._try_fire(officer.to_global(officer.aim_center))
		check(is_equal_approx(health - combat.health, raw * (1.0 - reduction)), "Live pistol damage reaches the actual vest")
		check(is_equal_approx(armor.remaining[armor.equipped], capacity - raw * 0.4), "Live bullet consumes 40% of raw damage in durability")
		crowd.board_officer(officer)
		cabin.seat_officer(officer)
		check(cabin.texture == seated_texture, "Reboarding reuses the driver's window texture")
		wanted.level = 1
		officer = cabin.release_officer()
		crowd.disembark_driver(location, trip.car, officer.appearance_seed, {}, officer)
		var walker = crowd.active.back()
		var preserved_health := combat.health
		walker.condition = combat.save_condition()
		crowd.active.erase(walker)
		officer.free()
		walker.actor = null
		crowd._activate(walker)
		combat = walker.actor.get_node("Combat")
		check(combat.armor == armor and combat.health == preserved_health, "Streamed officer keeps the same vest, wear and wounds")
		check(is_equal_approx(armor.remaining[armor.equipped], capacity - raw * 0.4), "Changing stars and reboarding never repair a vest")
		armor.remaining[armor.equipped] = 2.0
		health = combat.health
		combat.take_hit(game.player, 10, true, game.PISTOL)
		check(is_equal_approx(health - combat.health, 10.0 - 5.0 * reduction), "Final hit prorates insufficient durability")
		check(armor.remaining[armor.equipped] == 0, "Broken vest is exhausted")
	else:
		officer.free()
	if "--police-armor-art" in OS.get_cmdline_user_args():
		await capture_models()
	game.free()
	if not failed:
		print("Police armor issue, dispatch, damage and streaming passed")
	quit(int(failed))


func capture_models() -> void:
	game.player.global_position = Vector2(7350, -6864)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	for tick in 30:
		await physics_frame
	var tile := Vector2i(120,148)
	var sheet := Image.create_empty(tile.x*4,tile.y*Patrol.Armor.MODELS.size(),false,Image.FORMAT_RGB8)
	var faces := [CharacterRig.Facing.FRONT,CharacterRig.Facing.RIGHT,CharacterRig.Facing.BACK,CharacterRig.Facing.LEFT]
	for model in Patrol.Armor.MODELS.size():
		var actor: Officer = OfficerScene.instantiate()
		actor.appearance_seed = 1
		actor.get_node("Combat").armor = Patrol.issue(model)
		actor.prepare_appearance()
		actor.position = game.player.position + Vector2(44,0)
		game.get_node("Objects").add_child(actor)
		actor.get_node("Stroll").set_physics_process(false)
		for i in faces.size():
			actor.facing = faces[i]
			await RenderingServer.frame_post_draw
			var frame := root.get_texture().get_image()
			check(frame.get_size() == Vector2i(2304,1280), "Native game capture resolution")
			frame.convert(Image.FORMAT_RGB8)
			var feet := Vector2i(root.get_final_transform() * actor.get_global_transform_with_canvas().origin)
			sheet.blit_rect(frame, Rect2i(feet-Vector2i(60,125),tile), Vector2i(i*tile.x,model*tile.y))
		actor.free()
	check(sheet.save_png("res://characters/police/art/armor_in_game.png") == OK, "Save native facing crops")
