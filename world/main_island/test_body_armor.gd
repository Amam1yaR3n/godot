extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Armor := preload("res://characters/armor/body_armor.gd")
const Guns := Armor.Guns
const ART := "res://characters/armor/art/"
const TILE := Vector2i(136, 144)
var game: Game
var failed := false
var capture := false


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, description: String) -> void:
	if not ok:
		failed = true
		push_error(description)


func frame_image() -> Image:
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	check(frame.get_size() == Vector2i(2304, 1280), "Native target window is 2304 × 1280")
	frame.convert(Image.FORMAT_RGB8)
	return frame


func verify_damage() -> void:
	var wallet := Guns.Wallet.new()
	wallet.balance = 0
	var armor := Armor.new()
	check(not armor.choose(Armor.Model.H90, wallet), "Unaffordable armor leaves inventory untouched")
	wallet.collect(50000)
	for i in Armor.MODELS.size():
		var data: Dictionary = Armor.MODELS[i]
		for gun: Texture2D in Guns.WEAPONS:
			armor.remaining.erase(i)
			check(armor.choose(i, wallet), "Can equip " + data.name)
			var raw := float(Guns.SHOT_DAMAGE[gun])
			var wear := minf(raw * 0.4, data.capacity)
			var expected := raw - wear / 0.4 * float(data.resist[Armor.GUN_GROUP[gun]]) / 100.0
			check(is_equal_approx(armor.damage_after_hit(raw, gun), expected), "Matched damage group")
			check(is_equal_approx(armor.remaining[i], data.capacity - wear), "Wear uses raw damage")
		check(is_equal_approx(100.0 / armor.sprint_drain(10), data.sprint), "Full sprint time")
	armor.remaining[Armor.Model.R16] = 5.2
	armor.choose(Armor.Model.R16, wallet)
	check(is_equal_approx(armor.damage_after_hit(26, Guns.CARBINE), 16.25), "Partial final hit")
	check(armor.damage_after_hit(26, Guns.CARBINE) == 26 and armor.remaining[Armor.Model.R16] == 0, "Broken vest")
	armor.choose(Armor.Model.R16, wallet)
	check(armor.damage_after_hit(12, null) == 12 and armor.remaining[Armor.Model.R16] == 50, "Unrelated damage bypasses armor")
	wallet.free()


func verify_poses() -> void:
	var player := game.player
	var bike := preload("res://vehicles/delivery_scooter/DeliveryScooter.tscn").instantiate()
	game.get_node("Objects").add_child(bike)
	var at := player.global_position + Vector2(86, -38)
	var bench := preload("res://street_props/slab_bench/SlabBench.tscn").instantiate()
	game.get_node("Objects").add_child(bench)
	bench.global_position = at - bench.get_node("Seat1").position
	bench.hide()
	player.global_position = at
	bike.global_position = at
	bike.hide()
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.set_physics_process(false)
	game.actions.advance(1)
	await create_timer(0.12).timeout
	game.sidearm.hide()
	var tile := Vector2i(192, 210)
	var strip := Image.create_empty(tile.x*6, tile.y*Armor.MODELS.size(), false, Image.FORMAT_RGB8) if capture else null
	for i in Armor.MODELS.size():
		var id: String = Armor.MODELS[i].id
		game.vitals.armor.choose(i, game.arsenal.wallet)
		player.facing = CharacterRig.Facing.FRONT
		for state in 6:
			match state:
				0, 1:
					player.advance_walk(0)
					player.advance_walk(28, state == 1)
					var sheet := "run" if state == 1 else "walk"
					check(player.body.texture.resource_path.ends_with(id + "/" + sheet + ".png"), "Animated gait sheet")
				2, 3:
					game.actions.play(Game.ActionPoses.Action.MELEE if state == 2 else Game.ActionPoses.Action.HIT)
					game.actions.advance(0.16)
					var sheet := "melee" if state == 2 else "hit"
					check(player.body.texture.resource_path.ends_with(id + "/" + sheet + ".png"), "Animated action sheet")
				4:
					game.actions.advance(1)
					bench.show()
					game._sit_down(bench.get_node("Seat1"))
					check(player.body.texture.resource_path.ends_with(id + "/seated.png"), "Seated outfit")
				5:
					game._stand_up()
					bench.hide()
					bike.show()
					game._board_vehicle(bike)
					bike.heading = 1
					var material := bike.mounted_rig.body.material as ShaderMaterial
					check(material.get_shader_parameter("vest").resource_path.ends_with(id + "/vest.png"), "Mounted outfit")
			if capture:
				var shot := await frame_image()
				var feet := Vector2i(root.get_final_transform() * player.get_global_transform_with_canvas().origin)
				strip.blit_rect(shot, Rect2i(feet - Vector2i(96,159), tile), Vector2i(state*tile.x,i*tile.y))
		game._leave_vehicle(at, false)
		bike.hide()
		check(bike.mounted_rig.body.material == bike.driver_view.base_material, "Empty seat restores resident rendering")
	if capture:
		strip.save_png(ART+"poses_in_game.png")


func run() -> void:
	capture = "--armor-art" in OS.get_cmdline_user_args()
	verify_damage()
	game = load("res://world/IslandGame.tscn").instantiate()
	var wallet_path := "user://test_body_armor_%d.cfg" % OS.get_process_id()
	game.vehicle_registry.save_path = wallet_path
	game.arsenal.ammo_upgrade_path = ""
	root.add_child(game)
	current_scene = game
	game.get_node("Wanted").set_physics_process(false)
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
		push_error("Ridge Arms entrance not streamed")
		quit(1)
		return
	game._show_shop(door)
	var shop := game._shop as Game.GunCounter
	shop.visitor.position = Vector2(210,147)
	check(shop._interact(), "Reachable counter opens")
	var talk := shop.dialogue
	game.arsenal.wallet.balance = 0
	var counters := Image.create_empty(3*384, ceili(Armor.MODELS.size() / 3.0)*416, false, Image.FORMAT_RGB8) if capture else null
	talk.choices[3].pressed.emit()
	check(talk.choices.size() == Armor.MODELS.size(), "All armor models appear at the purchase counter")
	talk.choices.back().pressed.emit()
	check(talk.choices[0].disabled and "余额不足" in talk.prompt.text, "Unaffordable armor is previewable with purchase disabled")
	talk._back()
	game.arsenal.wallet.collect(10000)
	for i in Armor.MODELS.size():
		var model: Dictionary = Armor.MODELS[i]
		talk.choices[i].pressed.emit()
		check(talk.armor_image.texture.resource_path.ends_with(model.id + "/counter.png"), "Native shop preview for " + model.name)
		var balance := game.arsenal.wallet.balance
		talk.choices[0].pressed.emit()
		check(game.arsenal.wallet.balance == balance - int(model.price), "Counter price")
		check(shop.visitor.front_texture == game.player.front_texture and game.player.front_texture.resource_path.ends_with(model.id + "/front.png"), "Street and shop share equipped art")
		if capture:
			await process_frame
			await process_frame
			var shot := await frame_image()
			var rect := root.get_final_transform() * talk.armor_image.get_global_rect()
			check(Vector2i(rect.size) == Vector2i(384,416), "Counter pitch equals the gun preview pitch")
			counters.blit_rect(shot, Rect2i(rect), Vector2i(i%3*384, floori(i/3.0)*416))
			if i == Armor.Model.C40:
				shot.save_png(ART+"counter_in_game.png")
		talk._back()
	if capture:
		counters.save_png(ART+"counter_models_in_game.png")
	shop._close()
	game._show_street()
	# Test actual entry and normalized angle selection on the street.
	var directions := [Vector2.DOWN, Vector2.RIGHT, Vector2.UP, Vector2.LEFT]
	var faces := [CharacterRig.Facing.FRONT, CharacterRig.Facing.RIGHT, CharacterRig.Facing.BACK, CharacterRig.Facing.LEFT]
	var atlas := Image.create_empty(TILE.x*4, TILE.y*Armor.MODELS.size(), false, Image.FORMAT_RGB8) if capture else null
	for i in Armor.MODELS.size():
		game.vitals.armor.choose(i, game.arsenal.wallet)
		for j in directions.size():
			game.touch.aim_direction = directions[j]
			for tick in 3:
				await process_frame
			check(game.player.facing == faces[j], "Actual aim selects the armor facing")
			if capture:
				var shot := await frame_image()
				var feet := Vector2i(root.get_final_transform() * game.player.get_global_transform_with_canvas().origin)
				atlas.blit_rect(shot, Rect2i(feet - Vector2i(TILE.x/2,110), TILE), Vector2i(j*TILE.x,i*TILE.y))
				if i == Armor.Model.C40 and j == 0:
					shot.save_png(ART+"street_in_game.png")
	if capture:
		atlas.save_png(ART+"worn_models_in_game.png")
	game.touch.aim_direction = Vector2.ZERO
	game.vitals.armor.choose(Armor.Model.R16, game.arsenal.wallet)
	var worn_pose := game.player.body.texture
	game.play_player_hit(26, Guns.CARBINE)
	check(game.vitals.health == 93.5 and is_equal_approx(game.vitals.armor.remaining[Armor.Model.R16], 39.6), "Live hit routes caliber, damage and wear")
	check(game.actions.current == Game.ActionPoses.Action.IDLE and game.player.body.texture == worn_pose,
			"A hit preserves the armored player's pose and control")
	var wallet_before := game.arsenal.wallet.balance
	game.vitals.armor.choose(0, game.arsenal.wallet)
	game.vitals.armor.choose(Armor.Model.R16, game.arsenal.wallet)
	check(game.arsenal.wallet.balance == wallet_before and is_equal_approx(game.vitals.armor.remaining[Armor.Model.R16], 39.6), "Switching models retains wear and ownership")
	game.vitals.armor.choose(-1, game.arsenal.wallet)
	check(game.player.front_texture.resource_path.ends_with("polo_man/front.png"), "Undressing restores player art")
	await verify_poses()
	game.free()
	if FileAccess.file_exists(wallet_path):
		DirAccess.remove_absolute(wallet_path)
	await process_frame
	if not failed:
		print("ARMOR: all counter purchases, four-way wear, weapon resistances, sprint and fractional durability passed")
	quit(int(failed))
