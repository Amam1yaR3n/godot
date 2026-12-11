extends "res://world/main_island/test_npc_gunfire.gd"

const Civilian := preload("res://characters/civilian_combat.gd")
const Guns := Civilian.Guns


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.arsenal.ammo_upgrade_path = ""
	game.vehicle_registry.save_path = OS.get_temp_dir().path_join("civilian-sidearms-%d.cfg" % OS.get_process_id())
	root.add_child(game)
	current_scene = game
	player = game.player
	game.get_node("Pedestrians").set_physics_process(false)
	game.get_node("Wanted").set_physics_process(false)
	player.position = Vector2(-2200, -2200)
	player.facing = CharacterRig.Facing.RIGHT
	var victim := spawn(Vector2(20, 0), 34, 1.0) as Civilian
	var witness := spawn(Vector2(-65, 25), 82, 1.0) as Civilian
	var unarmed := spawn(Vector2(5, 70), 53)
	game.melee_help_chance = 0.0
	await physics_frame
	game._strike_npc(0)
	check(victim.health < victim.max_health and victim.behavior == Combat.Behavior.ARMED_COUNTER, "Melee victim draws")
	check(witness.health == witness.max_health and witness.behavior == Combat.Behavior.ARMED_COUNTER, "Uninvolved melee witness draws")
	check(unarmed.behavior == Combat.Behavior.WATCHING, "Unarmed witness watches")
	victim.rig.free()
	witness.rig.free()
	unarmed.rig.free()

	victim = spawn(Vector2(65, 0), 34, 1.0)
	witness = spawn(Vector2(-60, 30), 82, 1.0)
	Contact.observe(player, victim.rig.to_global(victim.rig.aim_center))
	check(victim.behavior == Combat.Behavior.ARMED_COUNTER and witness.behavior == Combat.Behavior.ARMED_COUNTER, "Both targeted and peripheral witnesses draw")
	victim.rig.free()
	witness.rig.free()

	victim = spawn(Vector2(70, 0), 34, 1.0)
	witness = spawn(Vector2(0, 96), 82, 1.0)
	var wall := StaticBody2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(8, 55)
	var collider := CollisionShape2D.new()
	collider.shape = shape
	wall.add_child(collider)
	game.add_child(wall)
	wall.position = player.position + Vector2(-45, 0)
	var blocked := spawn(Vector2(-85, 0), 42, 1.0)
	await physics_frame
	await physics_frame
	game._try_fire(victim.rig.to_global(victim.rig.aim_center))
	check(victim.health < victim.max_health and victim.behavior == Combat.Behavior.ARMED_COUNTER, "Gunshot victim draws")
	check(witness.health == witness.max_health and witness.behavior == Combat.Behavior.ARMED_COUNTER, "Visible shot alerts an untargeted witness")
	check(blocked.behavior == Combat.Behavior.STARTLED, "A witness behind cover only hears the shot")
	wall.free()
	blocked.rig.free()
	victim.rig.free()
	var health_before: float = game.vitals.health
	# Remove spread only when checking damage, so a random miss cannot invalidate the test.
	witness._pistol.loadout.spread = 0.0
	for i in 90:
		await physics_frame
		if game.vitals.health < health_before:
			break
	check(witness.rig.weapon.visible and witness.rig.equipped == Guns.PISTOL, "Pistol appears on the witness")
	check(game.vitals.health == health_before - witness._pistol.loadout.damage, "Witness pistol deals its configured damage")
	witness.take_hit(player, 10000)
	await physics_frame
	await physics_frame
	check(witness.fallen() and not witness.rig.weapon.visible, "Downed witness holsters")
	witness.rig.free()

	var carriers := 0
	var parts := {}
	var grades := {}
	for appearance in 100:
		var npc := spawn(Vector2(100, 70), appearance, 0.15) as Civilian
		if npc._pistol:
			carriers += 1
			var kit := npc._pistol.loadout
			check(kit.gun == Guns.PISTOL and kit.parts in Civilian.BASIC_PARTS and kit.ammo_level in [0, 1], "Weak pistol loadout")
			parts[kit.parts] = true
			grades[kit.ammo_level] = true
		npc.rig.free()
	check(carriers > 0 and carriers < 100 and parts.size() > 1 and grades.size() == 2, "Mixed population, fittings and ammunition")
	if not failed:
		print("Civilian sidearms, assault, bystanders, shot visibility and return fire passed.")
	await create_timer(0.5).timeout
	game.queue_free()
	await process_frame
	await create_timer(0.5).timeout
	quit(int(failed))
