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


func spawn(offset: Vector2, appearance_seed: int) -> Combat:
	var actor := Resident.instantiate()
	actor.appearance_seed = appearance_seed
	actor.position = player.global_position+offset
	game.get_node("Objects").add_child(actor)
	return actor.get_node("Combat")


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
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

	game._equip(game.PISTOL)
	aimed.health = 31
	var in_line := spawn(Vector2(170,0),55)
	target = aimed.rig.to_global(aimed.rig.aim_center)
	game._try_fire(target)
	check(aimed.behavior == Combat.Behavior.DOWN and aimed.health == 9 and in_line.health == in_line.max_health,"First visible body stops the shot and can survive downed")
	check(not flash.visible, "Nonlethal knockdown leaves the screen clear")
	check(cursor.texture == base_texture and cursor.self_modulate == Color.WHITE and cursor.marker.visible and cursor.marker.self_modulate == cursor.KNOCKOUT_COLOR, "Knockout shows the yellow marker")
	check(distant.behavior == Combat.Behavior.STARTLED and outside.behavior == Combat.Behavior.CALM,"Gunfire alerts a larger bounded area")
	check(not is_equal_approx(nearby._startle_time, distant._startle_time) and not is_equal_approx(nearby._escape_speed, distant._escape_speed), "Witnesses differ in reaction and running speed")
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
	var prior := aimed.rig.body.texture.get_image().get_data()
	aimed.take_hit(player,25)
	check(aimed.health == 9,"Downed resident is still immune to melee")
	game._try_fire(aimed.rig.global_position+Vector2(4,-5))
	check(aimed.behavior == Combat.Behavior.DEAD and aimed.health == 0,"The resting body can be hit by a second shot")
	check(aimed.rig.body.texture.get_image().get_data() != prior,"Death changes the settled portrait")
	check(cursor.texture == base_texture and cursor.self_modulate == Color.WHITE and cursor.marker.visible and cursor.marker.self_modulate == cursor.KILL_COLOR, "Lethal follow-up shows the red marker")
	check(flash.visible and flash.color.a > 0 and flash.color.a < 0.2, "Death produces a subtle screen flash")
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
	for sound: AudioStreamPlayer in [game.shot_sound,game.revolver_shot,game.uzi_shot,game.carbine_shot,game.ak47_shot,game.shotgun_shot,game.shotgun_cycle]:
		sound.stop()
	await create_timer(0.25).timeout
	if not failed:
		print("NPC aim, retreat, panic, gunshot contact, cover, knockout, death and restoration passed.")
	quit(int(failed))
