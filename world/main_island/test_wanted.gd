extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_wanted.gd.

const Game := preload("res://world/main_island/island_game.gd")
const Wanted := preload("res://world/main_island/wanted.gd")
const Resident := preload("res://characters/crowd/Resident.tscn")
var game: Game
var wanted: Wanted
var failed := false


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func frames(n: int) -> void:
	for i in n:
		await physics_frame


func pedestrian(offset: Vector2) -> CharacterRig:
	var actor := Resident.instantiate()
	actor.position = game.player.position + offset
	game.get_node("Objects").add_child(actor)
	return actor


func aim_for(seconds: float, point: Vector2) -> void:
	for i in ceili(seconds * 60):
		game._observe_aim(point, 1.0 / 60.0)


func check_threats() -> void:
	game.player.position = Vector2(-2400, -2400)
	var target := pedestrian(Vector2(80, 0))
	var point := target.to_global(target.aim_center)
	aim_for(3.3, point)
	check(wanted.reports.is_empty(), "The threatened NPC cannot report as a bystander")
	var witness := pedestrian(Vector2(0, 70))
	game._reset_aim_threat()
	aim_for(2.0, point)
	aim_for(0.3, witness.to_global(witness.aim_center))
	aim_for(1.8, point)
	check(wanted.reports.is_empty(), "Switching targets breaks a continuous threat")
	game._reset_aim_threat()
	aim_for(2.0, point)
	check(wanted.reports.is_empty(), "Lowering the weapon resets the threat timer")
	aim_for(1.3, point)
	var report := wanted.reports.get(witness.get_node("Combat").get_instance_id()) as Wanted.Report
	check(report != null and report.severity == 1 and wanted.level == 0, "Only a witness schedules a one-star threat report")
	await frames(250)
	check(wanted.level == 1, "A completed call reports the sustained threat")
	wanted._clear()
	game._reset_aim_threat()
	target.free()
	witness.free()


func capture(label: String) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		await process_frame
		RenderingServer.force_draw(false)
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Unexpected gameplay render dimensions")
		frame.save_png("res://ui/wanted/art/%s_in_game.png" % label)


func check_police_report(witness: CharacterRig, attack: String) -> void:
	var report: Wanted.Report = wanted.reports.get(witness.get_node("Combat").get_instance_id())
	check(wanted.level == 0 and report != null and report.severity == 3, attack + " schedules a three-star witness call")
	wanted._receive_calls(Wanted.MAX_CALL_DELAY)
	check(wanted.level == 3, attack + " reaches three stars when the call completes")
	wanted._clear()


func check_attacking_police() -> void:
	wanted._clear()
	game.player.position = Vector2(-3200, -3200)
	game.player.facing = CharacterRig.Facing.RIGHT
	var officer: CharacterRig = Game.Traffic.CruiserDriver.OfficerScene.instantiate()
	officer.position = game.player.position + Vector2(21, 0)
	game.get_node("Objects").add_child(officer)
	officer.get_node("Stroll").set_physics_process(false)
	var combat: Game.NpcCombat = officer.get_node("Combat")
	await frames(2)
	game._strike_npc(0)
	check(combat.health < combat.max_health and wanted.reports.is_empty(), "An unwitnessed punch to an officer produces no call")
	var witness := pedestrian(Vector2(-40, 0))
	game._strike_npc(0)
	check_police_report(witness, "Punching an officer")
	officer.position = game.player.position + Vector2(85, 0)
	combat.health = combat.max_health
	game._try_fire(officer.to_global(officer.aim_center))
	check(combat.health > 0 and combat.health < combat.max_health, "The officer survived the gunshot")
	check_police_report(witness, "Wounding an officer with a shot")
	combat.health = 1
	game._try_fire(officer.to_global(officer.aim_center))
	check(combat.health == 0, "The second shot killed the officer")
	check_police_report(witness, "Killing an officer")
	officer.free()
	var car := game.car
	car.position = game.player.position + Vector2(0, 220)
	car.heading = 0
	game._board_vehicle(car, true)
	officer = Game.Traffic.CruiserDriver.OfficerScene.instantiate()
	officer.position = car.position + Vector2(51, 0)
	game.get_node("Objects").add_child(officer)
	officer.get_node("Stroll").set_physics_process(false)
	combat = officer.get_node("Combat")
	witness.position = car.position + Vector2(0, 70)
	car.velocity = Vector2(110, 0)
	for i in 20:
		await physics_frame
		car.drive(Vector2.RIGHT, game._map_bounds, 1.0 / 60.0, true)
		if combat.health < combat.max_health:
			break
	check(combat.health > 0 and combat.health < combat.max_health, "The officer survived the vehicle impact")
	check_police_report(witness, "Injuring an officer with a vehicle")


func measure_pursuit(unit: Wanted.Unit, rank: int, seconds: float) -> float:
	var start := Vector2(-2100, -2100)
	unit.officer.rig.position = start
	game.player.position = start + Vector2(120, 0)
	wanted.center = start
	wanted._last_known = game.player.position
	wanted.level = rank
	unit.chase_time = seconds
	wanted._advance_unit(unit, 0.1)
	return start.distance_to(unit.officer.rig.position) / 0.1


func check_police_pistol() -> void:
	var player := game.player
	player.position = Vector2(-2400, -2400)
	var officer := Game.Traffic.CruiserDriver.OfficerScene.instantiate()
	officer.position = player.position - Vector2(78, 0)
	game.get_node("Objects").add_child(officer)
	officer.get_node("Stroll").set_physics_process(false)
	var unit := Wanted.Unit.new()
	unit.officer = officer.get_node("Combat")
	unit.officer.start_police_duty(player)
	wanted.units.append(unit)
	wanted.phase = Wanted.Phase.PURSUIT
	wanted.center = officer.position
	wanted._last_known = player.position
	wanted.set_physics_process(false)
	var shots: Array[Vector2] = []
	var record := func(at: Vector2): shots.append(at)
	game.gunshot_fired.connect(record)
	var start: Vector2 = officer.position
	wanted.level = 1
	for i in 36:
		wanted._advance_unit(unit, 1.0 / 60.0)
		officer.position = start
	check(shots.is_empty() and not officer.pistol, "One-star pursuit keeps the pistol holstered")
	wanted.level = 2
	for i in 36:
		wanted._advance_unit(unit, 1.0 / 60.0)
	check(shots == [start] and officer.pistol.visible and game.actions.current == game.ActionPoses.Action.HIT,
			"A two-star officer draws, fires from their position and hits the player")
	var wall := StaticBody2D.new()
	var collision := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(8, 100)
	collision.shape = shape
	wall.add_child(collision)
	wall.position = start.lerp(player.position, 0.5)
	game.add_child(wall)
	await frames(2)
	wanted.level = 3
	for i in 90:
		wanted._advance_unit(unit, 1.0 / 60.0)
		officer.position = start
	check(shots.size() == 1 and not officer.pistol.visible, "Cover blocks three-star police fire")
	wall.free()
	for i in 120:
		wanted._advance_unit(unit, 1.0 / 60.0)
	check(shots.size() == 3, "Higher-star police resume spaced shots after regaining sight")
	var parked := game.car.position
	game.car.position = player.position
	game._board_vehicle(game.car, true)
	await frames(2)
	for i in 90:
		wanted._advance_unit(unit, 1.0 / 60.0)
	check(shots.size() == 4 and unit.officer != null, "An officer on foot fires at the occupied stationary car")
	game._leave_vehicle(game.car.exit_position(player, game._player_bounds))
	game.car.position = parked
	wanted.level = 1
	wanted._advance_unit(unit, 1.0 / 60.0)
	check(not officer.pistol.visible, "Dropping below two stars holsters an already drawn pistol")
	wanted._clear()
	check(not officer.pistol.visible and wanted.reports.is_empty(), "Ending pursuit holsters the pistol without reporting police shots")
	game.gunshot_fired.disconnect(record)
	officer.free()
	wanted.set_physics_process(true)
	await frames(60)


func check_reboarding(unit: Wanted.Unit) -> void:
	var officer := unit.officer.rig
	var cruiser := unit.trip.car
	var siren: AudioStreamPlayer2D = cruiser.get_node("Sprite/Beacon/Siren")
	check(not siren.playing, "The parked patrol car falls silent when the officer dismounts")
	var health: int = unit.officer.health
	game._board_vehicle(game.car, true)
	await frames(2)
	check(unit.officer != null and officer.is_visible_in_tree(), "A visible officer must reach the door before boarding")
	var saw_running := false
	for i in 300:
		await physics_frame
		if not unit.officer:
			break
		if officer._running and officer.body.texture == officer.run_texture:
			if not saw_running:
				await capture("return_to_cruiser")
			saw_running = true
	check(saw_running, "The officer uses the uniformed running animation to reach the cruiser")
	check(not unit.officer and cruiser.driver_view.officer == officer and not officer.is_inside_tree() and siren.playing,
			"The same officer boards the responding cruiser and its siren resumes")
	if unit.officer:
		game._leave_vehicle(game.car.exit_position(game.player, game._player_bounds))
		return
	var before := cruiser.position
	var partner := wanted._crewmate(unit)
	if partner:
		for i in 360:
			if not partner.officer:
				break
			await physics_frame
		check(not partner.officer and cruiser.driver_view.passenger != null, "The cruiser collects its passenger before departing")
	await frames(14)
	check(cruiser.position.distance_to(before) > 2 and not unit.trip.claimed, "The cruiser drives after the player's vehicle")
	await capture("vehicle_pursuit")
	game._leave_vehicle(game.car.exit_position(game.player, game._player_bounds))
	await frames(5)
	check(unit.officer and unit.officer.rig == officer and unit.officer.health == health, "The same officer resumes foot pursuit")
	if not unit.officer:
		return
	# Place the officer beyond the camera, well away from both doors.
	officer.position = game.player.position + Vector2(0, 800)
	game._board_vehicle(game.car, true)
	await frames(2)
	check(not unit.officer and cruiser.driver_view.officer == officer, "An offscreen officer boards immediately")
	game._leave_vehicle(game.car.exit_position(game.player, game._player_bounds))
	await frames(5)


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	game.set_process_unhandled_input(false)
	current_scene = game
	game.traffic._rng.seed = 8042
	game.get_node("Pedestrians").set_physics_process(false)
	game.melee_help_chance = 0.0
	wanted = game.get_node("Wanted")
	var home := game.player.position
	await check_police_pistol()
	await check_threats()
	game.player.position = Vector2(-2200, -2200)
	var victim := pedestrian(Vector2(21, 0))
	victim.get_node("Combat").counter_chance = 0.0
	game.player.facing = CharacterRig.Facing.RIGHT
	await frames(2)
	game._strike_npc(0)
	check(wanted.reports.is_empty(), "An unwitnessed assault starts no report")
	var caller := pedestrian(Vector2(-40, 0))
	var wall := StaticBody2D.new()
	var collider := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(5, 90)
	collider.shape = shape
	wall.add_child(collider)
	wall.position = game.player.position + Vector2(-20, 0)
	game.add_child(wall)
	await frames(2)
	game._strike_npc(0)
	check(wanted.reports.is_empty() and not wanted._sees(caller, game.player),
			"A wall conceals the crime from witnesses and the suspect from a patrol")
	wall.free()
	game.player.position = home
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	victim.position = home + Vector2(21, 0)
	caller.position = home + Vector2(-40, 0)
	await frames(2)
	game._strike_npc(0)
	check(not wanted.reports.is_empty() and wanted.level == 0, "A witness takes time to call in the punch")
	for i in 250:
		await physics_frame
		if not wanted.units.is_empty():
			break
	check(wanted.level == 1 and wanted.phase == Wanted.Phase.SEARCH and wanted.center == home, "One star and a fixed blue search area")
	check(not wanted.units.is_empty(), "Dispatch created an occupied patrol car")
	if wanted.units.is_empty():
		quit(1)
		return
	var unit := wanted.units[0]
	var spawn := unit.body().global_position
	check(unit.trip.car.get_node("Sprite/Beacon/Siren").playing, "The dispatched cruiser starts its siren")
	var view := root.get_canvas_transform().affine_inverse() * root.get_visible_rect()
	check(not view.has_point(spawn), "Police start offscreen")
	await capture("search")
	for i in 1800:
		await physics_frame
		if unit.officer and wanted.phase == Wanted.Phase.PURSUIT:
			break
	check(unit.officer != null and unit.body().global_position.distance_to(spawn) > 150, "Cruiser drives in and its officer dismounts")
	await frames(2)
	var nearest := INF
	for responder in wanted.units:
		nearest = minf(nearest, responder.body().position.distance_to(game.player.position))
	check(wanted.phase == Wanted.Phase.PURSUIT and absf(wanted.center.distance_to(game.player.position) - nearest) < 6,
			"Sight starts pursuit around the nearest officer")
	if not unit.officer:
		quit(1)
		return
	await capture("pursuit")
	var pursuer := unit.officer.rig
	var fresh := measure_pursuit(unit, 1, 0)
	var tired := measure_pursuit(unit, 1, 13)
	var serious := measure_pursuit(unit, 5, 13)
	check(tired > 0 and tired < fresh and serious >= fresh, "Officers slow down and severe offenses extend their endurance")
	# Reproduce the storefront obstruction with the two characters on opposite sides.
	var parked := game.car.global_position
	game.player.position = parked + Vector2.UP * 38
	pursuer.position = parked + Vector2.DOWN * 65
	wanted.level = 1
	unit.chase_time = 0
	var hits := [0]
	game.player.melee_hit.connect(func(): hits[0] += 1)
	var lateral := 0.0
	for i in 210:
		await physics_frame
		lateral = maxf(lateral, absf(pursuer.position.x - parked.x))
		if hits[0] > 0:
			break
	check(hits[0] > 0 and lateral > 32, "The dispatched officer rounds the parked car and strikes the player")
	await check_reboarding(unit)
	game.player.position = wanted.center + Vector2(600, 0)
	await frames(3)
	check(wanted.escape_time == 0 and game.minimap._zone_radius == Wanted.PURSUIT_RADIUS,
			"The expanded red zone covers a suspect 600 units away on the HUD and in pursuit logic")
	game.player.position = wanted.center + Vector2(Wanted.PURSUIT_RADIUS + 300, 0)
	var saw_lit := false
	var saw_dim := false
	for i in 48:
		await physics_frame
		var lit: int = game.get_node("HUD/WantedStars").lit
		saw_lit = saw_lit or lit == 1
		saw_dim = saw_dim or lit == 0
	check(saw_lit and saw_dim, "The wanted star flashes during evasion")
	check(wanted.escape_time > 0 and wanted.level == 1, "Leaving the red circle starts evasion")
	game.player.position = pursuer.position + Vector2(60, 0)
	await frames(3)
	check(wanted.escape_time == 0, "Re-entering the circle cancels evasion")
	game.player.position = wanted.center + Vector2(1750, 0)
	await frames(505)
	check(wanted.level == 0 and wanted.units.is_empty() and game.minimap._zone_radius == 0, "Escaping removes stars, radius and active assignments")

	game.player.position = Vector2(-2600, -2600)
	game._equip(game.PISTOL)
	var unseen_victim := pedestrian(Vector2(85, 0))
	unseen_victim.get_node("Combat").health = 1
	await frames(2)
	game._try_fire(unseen_victim.to_global(unseen_victim.aim_center))
	check(unseen_victim.get_node("Combat").health == 0 and wanted.reports.is_empty(),
			"A killing without a bystander produces no call and does not start a reported chain")
	game.player.position = Vector2(-2200, -2200)
	caller.position = game.player.position + Vector2(-40, 0)
	var second_caller := pedestrian(Vector2(0, 80))
	var civilian := pedestrian(Vector2(85, 0))
	civilian.get_node("Combat").health = 1
	await frames(2)
	game._try_fire(civilian.to_global(civilian.aim_center))
	await frames(325)
	var dispatched := wanted.units.filter(func(u: Wanted.Unit): return u.dispatched).size()
	check(wanted.level == 2 and dispatched == 2 and wanted._reported_deaths.size() == 1,
			"Multiple witnesses to one civilian's death report one two-star killing")

	var car := game.car
	car.position = game.player.position + Vector2(0, 220)
	car.heading = 0
	game._board_vehicle(car, true)
	second_caller.position = car.position + Vector2(0, 70)
	var collision_victim := pedestrian(Vector2(56, 0))
	collision_victim.get_node("Combat").health = 1
	car.velocity = Vector2(200, 0)
	for i in 20:
		await physics_frame
		car.drive(Vector2.RIGHT, game._map_bounds, 1.0 / 60.0, true)
	check(collision_victim.get_node("Combat").health == 0, "Player-driven collision was fatal")
	await frames(250)
	check(wanted.level == 3 and wanted._reported_deaths.size() == 2,
			"A second distinct reported death within thirty seconds raises the level to three")

	game._leave_vehicle(car.exit_position(game.player, game._player_bounds))
	for count in range(3, 6):
		game.player.position = Vector2(-2800, -2000 - count * 100)
		caller.position = game.player.position + Vector2(-45, 0)
		second_caller.position = game.player.position + Vector2(0, 75)
		var target := pedestrian(Vector2(80, 0))
		target.get_node("Combat").health = 1
		await frames(2)
		game._try_fire(target.to_global(target.aim_center))
		check(wanted.level == 3, "An unfinished call cannot raise the level")
		await frames(245)
		var expected := 4 if count == 5 else 3
		check(wanted._reported_deaths.size() == count and wanted.level == expected
				and game.get_node("HUD/WantedStars").lit == expected,
				"Distinct reported deaths at the mass-killing threshold: %d" % count)
	wanted._clear()
	wanted._elapsed += Wanted.KILL_CHAIN_SECONDS + 1
	game.player.position = Vector2(-2400, -2400)
	second_caller.position = game.player.position + Vector2(-40, 0)
	var late_victim := pedestrian(Vector2(80, 0))
	late_victim.get_node("Combat").health = 1
	await frames(2)
	game._try_fire(late_victim.to_global(late_victim.aim_center))
	await frames(250)
	check(wanted.level == 2, "A killing outside the consecutive-kill window starts at two stars")
	await check_attacking_police()
	if not failed:
		print("Wanted reports, dispatch, search, pursuit, evasion and escalation passed.")
	game.queue_free()
	await frames(4)
	quit(int(failed))
