extends SceneTree

const Combat := preload("res://characters/npc_combat.gd")
const Contact := preload("res://characters/npc_gun_contact.gd")
const Resident := preload("res://characters/crowd/Resident.tscn")

var game
var player: CharacterRig
var failed := false


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func spawn(offset: Vector2, appearance_seed: int, pistol_chance := 0.0) -> Combat:
	var actor := Resident.instantiate()
	actor.get_node("Combat").pistol_chance = pistol_chance
	actor.appearance_seed = appearance_seed
	actor.position = player.global_position+offset
	game.get_node("Objects").add_child(actor)
	return actor.get_node("Combat")


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.arsenal.ammo_upgrade_path = ""
	var wallet_path := "user://test_npc_gunfire_%d_%d.cfg" % [OS.get_process_id(), Time.get_ticks_usec()]
	game.vehicle_registry.save_path = wallet_path
	root.add_child(game)
	current_scene = game
	game.get_node("Pedestrians").set_physics_process(false)
	player = game.player
	var cursor = game.aim_cursor
	var base_texture: Texture2D = cursor.texture
	var flash: ColorRect = game.get_node("HUD/NpcDeathFlash")
	# Isolate the fixture from existing buildings and pedestrians.
	player.global_position = Vector2(-2000,-2000)
	var aimed := spawn(Vector2(80,0),11)
	var nearby := spawn(Vector2(10,60),22)
	var distant := spawn(Vector2(-235,0),33)
	var outside := spawn(Vector2(-425,0),44)
	var target := aimed.rig.to_global(aimed.rig.aim_center)
	var start := aimed.rig.position
	var near_start := nearby.rig.position
	Contact.observe(player,target)
	check(aimed.behavior == Combat.Behavior.STARTLED and nearby.behavior == Combat.Behavior.WARY,"Direct aim and peripheral warning differ")
	for i in 15:
		Contact.observe(player,target)
		await physics_frame
	check(aimed.rig.position == start and nearby.rig.position.distance_to(near_start) > 2,"Target freezes while bystander backs away")
	for i in 27:
		Contact.observe(player,target)
		await physics_frame
	check(aimed.behavior == Combat.Behavior.FLEE and aimed.rig.position.distance_to(start) > 2,"Continuous aim lets the startled target escape")
	for hand in aimed.rig.hands:
		check(hand.position.y < aimed.rig.front_hand_offset.y - 12, "Both hands rise when the aimed resident flees")
	check(distant.behavior == Combat.Behavior.CALM,"Raising the gun has a local radius")

	game.arsenal.carry(game.PISTOL)
	game._equip(game.PISTOL)
	aimed.health = 31
	var in_line := spawn(Vector2(170,0),55)
	target = aimed.rig.to_global(aimed.rig.aim_center)
	game._try_fire(target)
	check(not aimed.fallen() and aimed.health == 9 and in_line.health == in_line.max_health, "The first body stops the shot and stays up at low health")
	check(not flash.visible and not cursor.marker.visible, "A surviving gunshot shows no death flash or knockout marker")
	check(distant.behavior == Combat.Behavior.STARTLED and outside.behavior == Combat.Behavior.CALM,"Gunfire alerts a larger bounded area")
	check(not is_equal_approx(nearby._startle_time, distant._startle_time) and not is_equal_approx(nearby._escape_speed, distant._escape_speed), "Witnesses differ in reaction and running speed")
	game._shot_cooldown[game.PISTOL] = 0
	game._try_fire(target)
	check(aimed.behavior == Combat.Behavior.DEAD and aimed.health == 0, "The next shot kills the standing resident at zero health")
	check(cursor.texture == base_texture and cursor.self_modulate == Color.WHITE and cursor.marker.visible and cursor.marker.self_modulate == cursor.KILL_COLOR, "Lethal follow-up shows the red marker")
	check(flash.visible and flash.color.a > 0 and flash.color.a < 0.2, "Death produces a subtle screen flash")
	for i in 115:
		await physics_frame
	check(distant.rig.position.distance_to(player.position) > 240,"Distant witness actually flees")
	check(distant._attention > 30.0, "The witness stays away after escaping")
	distant.hear_shot(player)
	check(distant._attention == distant._quiet_seconds, "A later shot renews the wait")
	while distant.behavior == Combat.Behavior.STUMBLING:
		await physics_frame
	distant._attention = 0.0
	await physics_frame
	for hand in distant.rig.hands:
		check(absf(hand.position.y - distant.rig.front_hand_offset.y) <= 6, "Returning resident lowers both hands")
	check(cursor.texture == base_texture and not cursor.marker.visible, "Only the overlay disappears when the marker expires")
	await create_timer(0.25).timeout
	check(not flash.visible, "The flash clears after death")
	aimed.take_hit(player, 25, true)
	var restored := spawn(Vector2(0,160),11)
	restored.restore_condition(aimed.save_condition())
	check(restored.behavior == Combat.Behavior.DEAD and restored.rig.body.texture.get_image().get_data() == aimed.rig.body.texture.get_image().get_data(),"Death and final pixels survive restoration")
	check(not flash.visible, "Hitting or restoring a dead pedestrian leaves the screen clear")
	var blocked := spawn(Vector2(0,-86),66)
	var wall := StaticBody2D.new()
	var collider := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(80,8)
	collider.shape = shape
	wall.add_child(collider)
	game.add_child(wall)
	wall.position = player.position+Vector2(0,-42)
	await physics_frame
	await physics_frame
	target = blocked.rig.to_global(blocked.rig.aim_center)
	Contact.observe(player,target)
	check(blocked.behavior == Combat.Behavior.CALM,"Wall hides a raised weapon")
	game._shot_cooldown[game.PISTOL] = 1
	game._try_fire(target)
	check(blocked.behavior == Combat.Behavior.CALM,"Rejected fire emits no scare")
	game._shot_cooldown[game.PISTOL] = 0
	game._try_fire(target)
	check(blocked.health == blocked.max_health and blocked.behavior == Combat.Behavior.STARTLED,"Cover stops damage but the gunshot is heard")
	var runner := spawn(Vector2(-60, 30), 77)
	runner.hear_shot(player)
	var runner_cash := runner.carried_cash
	runner._stumble_after = 10.0
	for i in 120:
		if runner.behavior == Combat.Behavior.STUMBLING:
			break
		await physics_frame
	check(runner.behavior == Combat.Behavior.STUMBLING, "A running witness can trip")
	var tripped_at := runner.rig.position
	for i in 32:
		await physics_frame
	check(runner.rig.get_node("Feet").shape is ConvexPolygonShape2D, "The fallen witness reaches the ground")
	runner.hear_shot(player)
	for i in 75:
		await physics_frame
	check(runner.behavior == Combat.Behavior.FLEE and runner.rig.position.distance_to(tripped_at) > 10 and runner.rig.get_node("Feet").shape is CircleShape2D,
			"The witness gets up and continues running after another shot")
	check(runner.health == runner.max_health and runner.carried_cash == runner_cash, "Tripping preserves health and cash")
	# Exercise the same fire entry point for every weapon. A shotgun resolves
	# its spread before applying damage, so adjacent residents can share a shot.
	player.position += Vector2(1000,0)
	for weapon: Texture2D in [game.PISTOL, game.REVOLVER, game.UZI, game.CARBINE, game.AK47, game.SHOTGUN]:
		if not game.arsenal.owned.has(weapon):
			game.arsenal.wallet.collect(game.arsenal.GUNS[weapon].price)
			check(game.arsenal.buy_weapon(weapon), "Purchase test weapon")
		game.arsenal.carry(weapon)
		game._equip(weapon)
		var victim := spawn(Vector2(220,0),11)
		var neighbor: Combat
		if weapon == game.SHOTGUN:
			neighbor = spawn(Vector2(220,27),22)
		game._try_fire(victim.rig.to_global(victim.rig.aim_center))
		check(victim.health < victim.max_health,"Weapon hits a resident: "+weapon.resource_path)
		if neighbor:
			check(neighbor.health < neighbor.max_health,"Pellets can hit separate residents")
			neighbor.rig.free()
		victim.rig.free()
	# Verify the shop changes the live hit trace, damage and nearby witness response.
	player.position += Vector2(1000,0)
	game.arsenal.carry(game.PISTOL)
	game._equip(game.PISTOL)
	game._shot_cooldown[game.PISTOL] = 0
	await create_timer(0.8).timeout
	var far_target := spawn(Vector2(425,0),88)
	var far_center := far_target.rig.to_global(far_target.rig.aim_center)
	game._try_fire(far_center)
	check(far_target.health == far_target.max_health, "Factory pistol cannot reach this target")
	for part in [game.Arsenal.Part.OPTIC, game.Arsenal.Part.SLIDE, game.Arsenal.Part.SUPPRESSOR]:
		game.arsenal.wallet.collect(game.Arsenal.PARTS[part].price)
		check(game.arsenal.install(part,true), "Buy performance fixture part")
	await create_timer(0.8).timeout
	var quiet_witness := spawn(Vector2(0,225),99)
	var close_witness := spawn(Vector2(0,75),101)
	game._shot_cooldown[game.PISTOL] = 0
	game._try_fire(far_center)
	check(far_target.health == far_target.max_health - 28, "Equipped pistol reaches target and deals upgraded damage")
	check(quiet_witness.behavior == Combat.Behavior.CALM and close_witness.behavior == Combat.Behavior.STARTLED, "Suppressor narrows witness hearing")
	player.position += Vector2(1000,0)
	game.arsenal.carry(game.REVOLVER)
	game._equip(game.REVOLVER)
	var long_barrel: int = game.Rev.Part.LONG
	game.arsenal.wallet.collect(game.Rev.PARTS[long_barrel].price)
	check(game.arsenal.install(long_barrel,true,game.REVOLVER), "Buy long revolver barrel")
	var revolver_target := spawn(Vector2(140,0), 58)
	game._shot_cooldown[game.REVOLVER] = 0.0
	game._try_fire(revolver_target.rig.to_global(revolver_target.rig.aim_center))
	check(revolver_target.health == revolver_target.max_health - 35, "Long barrel changes actual revolver hit damage")
	# At full burst, a round can miss the reticle center and hit the resident on its ray.
	player.position += Vector2(1000,0)
	game.arsenal.carry(game.UZI)
	game._equip(game.UZI)
	await create_timer(0.8).timeout
	var burst_center := player.to_global(player.aim_center) + Vector2.RIGHT * 345.0
	for i in 5:
		game._try_fire(burst_center)
		await create_timer(0.13).timeout
	game.aim_at(burst_center)
	var origin: Vector2 = game.muzzle.global_position
	var spread: float = game._spread_angle()
	var sample := RandomNumberGenerator.new()
	# This seed places the next sample near the edge, clear of the center resident.
	sample.seed = 14
	game._spread_rng.seed = sample.seed
	var offset := sample.randf_range(-spread, spread)
	var impact := origin + (burst_center-origin).rotated(offset)
	var centered := spawn(Vector2.ZERO, 81)
	var off_center := spawn(Vector2.ZERO, 82)
	centered.rig.global_position = burst_center - centered.rig.aim_center
	off_center.rig.global_position = impact - off_center.rig.aim_center
	game._try_fire(burst_center)
	check(centered.health == centered.max_health and off_center.health == off_center.max_health - 15, "Burst deviation changes actual contact")
	var tracer: Node2D = game.shot_effects.get_child(-1)
	check(absf(tracer.global_transform.x.angle_to(impact-origin)) < 0.001, "Tracer follows the same ray as damage")
	# Exercise all three carbine barrels against actual contacts, with their live tracer origins.
	game.arsenal.carry(game.CARBINE)
	game._equip(game.CARBINE)
	for i in 3:
		player.position += Vector2(1000,0)
		var part: int = game.CarbineParts.Part.SHORT_BARREL + i
		game.arsenal.wallet.collect(game.CarbineParts.PARTS[part].price)
		check(game.arsenal.install(part,true,game.CARBINE),"Install carbine barrel fixture")
		var victim := spawn(Vector2(150,0), 75+i)
		game._shot_cooldown[game.CARBINE] = 0
		game._burst.erase(game.CARBINE)
		game._try_fire(victim.rig.to_global(victim.rig.aim_center))
		var line: Node2D = game.shot_effects.get_child(-1)
		check(victim.max_health-victim.health == [24,29,26][i] and line.global_position.distance_to(game.muzzle.global_position)<0.1, "Selected barrel sets real damage and tracer start")
	for sound: AudioStreamPlayer in [game.shot_sound,game.revolver_shot,game.uzi_shot,game.carbine_shot,game.ak47_shot,game.shotgun_shot,game.shotgun_cycle]:
		sound.stop()
	await create_timer(0.25).timeout
	if not failed:
		print("NPC aim, retreat, panic, gunshot contact, cover, knockout, death and restoration passed.")
	game.queue_free()
	await process_frame
	await process_frame
	if FileAccess.file_exists(wallet_path):
		DirAccess.remove_absolute(wallet_path)
	quit(int(failed))
