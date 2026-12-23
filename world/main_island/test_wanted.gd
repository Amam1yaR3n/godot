extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_wanted.gd.

const Game := preload("res://world/main_island/island_game.gd")
const Wanted := preload("res://world/main_island/wanted.gd")
const Resident := preload("res://characters/crowd/Resident.tscn")
var game: Game
var wanted: Wanted
var failed := false
var wallet_path := "user://test_wanted_%d_%d.cfg" % [OS.get_process_id(), Time.get_ticks_usec()]


func _initialize() -> void:
	call_deferred("run")


func _finalize() -> void:
	if FileAccess.file_exists(wallet_path):
		DirAccess.remove_absolute(wallet_path)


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


func check_overlapping_crimes() -> void:
	var origin := game.player.position
	game.crime_committed.emit(3, [], "袭警")
	game.player.position += Vector2.RIGHT * 120
	game.crime_committed.emit(1, [], "非法开枪")
	var first := wanted.pending_crimes[0]
	var second := wanted.pending_crimes[1]
	for crime in [first, second]:
		check(crime.delay >= Wanted.MIN_CRIME_DELAY and crime.delay <= Wanted.MAX_CRIME_DELAY,
				"Each offense draws a delay in the configured interval")
	# Exercise the ordering where the newer offense becomes known first.
	first.delay = Wanted.MAX_CRIME_DELAY
	second.delay = Wanted.MIN_CRIME_DELAY
	wanted._advance_crimes(Wanted.MIN_CRIME_DELAY - 0.25)
	check(wanted.level == 0 and wanted.pending_crimes.size() == 2, "Neither offense can reveal stars early")
	wanted._advance_crimes(0.25)
	check(wanted.level == 1 and wanted.center == second.place, "Only the first expired timer reveals stars")
	var stars := game.get_node("HUD/WantedStars")
	check(stars._offense.visible and stars._offense.text == "非法开枪" and not wanted.shop_report.is_finite(),
			"A street report displays its own caption without starting a shop search")
	wanted._advance_crimes(Wanted.MAX_CRIME_DELAY - Wanted.MIN_CRIME_DELAY)
	check(wanted.level == 3 and wanted.center == second.place and wanted.pending_crimes.is_empty() and stars._offense.text == "袭警",
			"A later alert for an older offense raises stars and preserves the latest crime location")
	wanted._clear()
	game.player.position = origin


func check_threats() -> void:
	game.player.position = Vector2(-2400, -2400)
	var target := pedestrian(Vector2(80, 0))
	var point := target.to_global(target.aim_center)
	aim_for(3.3, point)
	check(wanted.pending_crimes.size() == 1 and wanted.level == 0, "Threatening a lone civilian starts a delayed alert")
	wanted._advance_crimes(Wanted.MAX_CRIME_DELAY)
	check(wanted.level == 1 and game.get_node("HUD/WantedStars")._offense.text == "持枪威胁", "A lone victim is sufficient for a sustained threat")
	wanted._clear()
	var witness := pedestrian(Vector2(0, 70))
	game._reset_aim_threat()
	aim_for(2.0, point)
	aim_for(0.3, witness.to_global(witness.aim_center))
	aim_for(1.8, point)
	check(wanted.pending_crimes.is_empty(), "Switching targets breaks a continuous threat")
	game._reset_aim_threat()
	aim_for(2.0, point)
	check(wanted.pending_crimes.is_empty(), "Lowering the weapon resets the threat timer")
	aim_for(1.3, point)
	check(wanted.pending_crimes.size() == 1 and wanted.pending_crimes[0].severity == 1 and wanted.level == 0,
			"A sustained threat schedules one delayed star")
	await frames(250)
	check(wanted.level == 1, "The sustained threat activates after its delay")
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


func check_explosions() -> void:
	# One civilian death is still in the window. The next player-caused blast must join it.
	var sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
	for i in 10:
		var vehicle: VehicleChassis = sedan.instantiate()
		vehicle.position = game.player.position + Vector2(80, 40)
		game.get_node("Objects").add_child(vehicle)
		if i == 0:
			vehicle.condition.take_damage(vehicle.condition.health)
			check(wanted.pending_crimes.is_empty(), "A wreck caused by other traffic or police produces no player report")
		else:
			vehicle.condition.take_damage(vehicle.condition.health - ceili(vehicle.condition.max_health * 0.1) - 1)
			await frames(2)
			game._rounds[game.PISTOL] = 2
			game._shot_cooldown[game.PISTOL] = 0.0
			game._burst[game.PISTOL] = 0.0
			game._try_fire(vehicle.global_position + Vector2.UP * 15)
			check(vehicle.condition.wrecked, "The player's shot caused a fresh explosion")
			wanted._advance_crimes(Wanted.MAX_CRIME_DELAY)
			if i == 1:
				check(wanted.level == 3, "A killing and an explosion count together")
				wanted._clear()
				wanted._elapsed += Wanted.INCIDENT_WINDOW + Wanted.MAX_CRIME_DELAY + 1
			elif i == 9:
				check(wanted.level == 5, "Eight separate explosions alone reach five stars")
		vehicle.free()
	# Four more distinct detonations in empty space complete the six-star streak.
	for i in 4:
		var kind := game.Arsenal.STICKY if i % 2 == 0 else game.Arsenal.GRENADE
		var at: Vector2 = game.player.global_position + Vector2(500, 0)
		var charge := game._new_charge(kind, at)
		if kind == game.Arsenal.GRENADE:
			charge.toss(at)
			charge.global_position = at
		charge.detonate()
		charge.detonate()
		check(wanted.pending_crimes.size() == (0 if i == 3 else 1), "Only non-escalating detonations wait for a report")
		check(wanted.level == (6 if i == 3 else 5), "The threshold detonation raises six stars immediately")
		wanted._advance_crimes(Wanted.MAX_CRIME_DELAY)
		check(wanted.level == (6 if i == 3 else 5), "A fresh detonation counts even without casualties")
	wanted._clear()


func check_police_report(attack: String) -> void:
	check(wanted.level == 0 and wanted.pending_crimes.any(func(crime): return crime.severity == 3),
			attack + " schedules three stars")
	wanted._advance_crimes(Wanted.MAX_CRIME_DELAY)
	check(wanted.level == 3, attack + " reaches three stars after the delay")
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
	check(combat.health < combat.max_health, "An unwitnessed punch hit the officer")
	check_police_report("Punching a lone officer")
	wanted._accept_report(1, game.player.position)
	game._strike_npc(0)
	var stars := game.get_node("HUD/WantedStars")
	check(wanted.level == 3 and stars.lit == 3 and stars._offense.text == "袭警" and wanted.pending_crimes.is_empty(),
			"Attacking an officer while wanted raises both the level and HUD immediately")
	wanted._clear()
	officer.position = game.player.position + Vector2(85, 0)
	combat.health = combat.max_health
	game._try_fire(officer.to_global(officer.aim_center))
	check(combat.health > 0 and combat.health < combat.max_health, "The officer survived the gunshot")
	check_police_report("Wounding an officer with a shot")
	combat.health = 1
	await frames(ceili(game._pistol.interval * 60) + 1)
	game._try_fire(officer.to_global(officer.aim_center))
	check(combat.health == 0, "The second shot killed the officer")
	check_police_report("Killing an officer")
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
	car.velocity = Vector2(110, 0)
	for i in 20:
		await physics_frame
		car.drive(Vector2.RIGHT, game._map_bounds, 1.0 / 60.0, true)
		if combat.health < combat.max_health:
			break
	check(combat.health > 0 and combat.health < combat.max_health, "The officer survived the vehicle impact")
	check_police_report("Injuring an officer with a vehicle")
	wanted._accept_report(1, car.position)
	combat.take_hit(game.player, 10000)
	check(combat.behavior == Game.NpcCombat.Behavior.DOWN and wanted._replacements_due == 1,
			"A nonlethal street knockout requests replacement police")
	var deadline := wanted._backup_available_at
	check(deadline >= wanted._elapsed + Wanted.MIN_OFFICER_REPLACEMENT_DELAY
			and deadline <= wanted._elapsed + Wanted.MAX_OFFICER_REPLACEMENT_DELAY,
			"Knockouts use the normal reinforcement response window")
	combat.take_hit(game.player, 10000, true, game.PISTOL)
	check(combat.behavior == Game.NpcCombat.Behavior.DEAD and wanted._replacements_due == 1
			and wanted._backup_available_at == deadline, "Killing an already downed officer does not order a second crew")
	wanted._clear()


func measure_pursuit(unit: Wanted.Unit, rank: int, seconds: float) -> float:
	var start := Vector2(-2100, -2100)
	unit.officer.rig.position = start
	game.player.position = start + Vector2(480, 0)
	wanted.center = start
	wanted._last_known = game.player.position
	wanted.level = rank
	unit.chase_time = seconds
	# Measure sustained pursuit after the walk-to-run transition.
	const DT := 1.0 / 60.0
	for i in 72:
		wanted._advance_unit(unit, DT)
	var previous := unit.officer.rig.position
	wanted._advance_unit(unit, DT)
	return previous.distance_to(unit.officer.rig.position) / DT


func check_police_pistol() -> void:
	var player := game.player
	player.position = Vector2(-2400, -2400)
	var officer := Game.Traffic.CruiserDriver.OfficerScene.instantiate()
	officer.appearance_seed = 8046 # Pistol at two stars, revolver at three for the timing checks.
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
	check(shots.is_empty() and not officer.weapon, "One-star pursuit keeps the pistol holstered")
	wanted.level = 2
	for i in 36:
		wanted._advance_unit(unit, 1.0 / 60.0)
	check(shots == [start] and officer.weapon.visible,
			"A two-star officer draws and fires from their position")
	check(unit.loadout.rounds == unit.loadout.capacity - 1, "One street shot consumes one round")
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
	check(shots.size() == 1 and not officer.weapon.visible, "Cover blocks three-star police fire")
	wall.free()
	for i in 120:
		wanted._advance_unit(unit, 1.0 / 60.0)
	check(shots.size() == 3, "Higher-star police resume spaced shots after regaining sight")
	var parked := game.car.position
	game.car.position = player.position
	var car_health := game.car.condition.health
	game._board_vehicle(game.car, true)
	await frames(2)
	# This shot checks vehicle damage; random accuracy is sampled separately below.
	unit.aim_point = game.car.global_position
	for i in 90:
		wanted._advance_unit(unit, 1.0 / 60.0)
	check(shots.size() == 4 and game.car.condition.health < car_health, "An officer on foot damages the occupied stationary car")
	game.car.velocity = Vector2.RIGHT * 95.0
	unit.aim_point = game.car.global_position
	unit.shot_in = 0.0
	car_health = game.car.condition.health
	wanted._advance_unit(unit, 1.0 / 60.0)
	check(game.car.condition.health < car_health, "An officer on foot can shoot the moving car")
	game._leave_vehicle(game.car.exit_position(player, game._player_bounds))
	game.car.position = parked
	# Flush the teleported collider before sampling shots in one tick.
	await frames(2)
	wanted.level = 1
	wanted._advance_unit(unit, 1.0 / 60.0)
	check(not officer.weapon.visible, "Dropping below two stars holsters an already drawn pistol")
	wanted.level = 2
	game.gunshot_fired.disconnect(record)
	var near_hits := sample_police_hits(unit, officer, 78.0, 1.0)
	var half_health_hits := sample_police_hits(unit, officer, 78.0, 0.5)
	var low_health_hits := sample_police_hits(unit, officer, 78.0, 0.25)
	var far_hits := sample_police_hits(unit, officer, 200.0, 1.0)
	check(near_hits > half_health_hits and half_health_hits > low_health_hits and low_health_hits > 0,
			"At the same distance police hit a healthier player more often")
	check(near_hits < 64 and near_hits > far_hits and far_hits >= near_hits * 0.7,
			"At 200 pixels police retain at least 70% of their close-range hits on a stationary player")
	check_police_weapons(unit, officer)
	wanted._clear()
	check(not officer.weapon.visible and wanted.pending_crimes.is_empty(), "Ending pursuit holsters the pistol without reporting police shots")
	officer.free()
	wanted.set_physics_process(true)
	await frames(60)


func check_police_ammo() -> void:
	const Weapons := Wanted.Weapons
	for rank in Weapons.LOADOUTS.size():
		var pool: Array = Weapons.LOADOUTS[rank].guns
		var seen := {}
		for appearance_seed in range(1, 129):
			var gun := Weapons.gun_for(rank, appearance_seed)
			seen[gun] = true
			check(gun in pool and Weapons.INTERVAL.has(gun), "Only supported weapons are issued")
		check(seen.size() == pool.size() and seen.size() > 1, "All gun choices occur at rank %d" % rank)
	var kit := Weapons.new()
	for gun: Texture2D in Game.Arsenal.WEAPONS + [Game.Arsenal.GATLING]:
		if gun in [Game.Arsenal.SNIPER, Game.Arsenal.GATLING]:
			var previous_gun := kit.gun
			var magazine := kit.save_magazine()
			kit.configure(gun, 6)
			check(kit.gun == previous_gun and kit.save_magazine() == magazine, "Excluded guns leave the equipped gun and magazine intact")
			continue
		for grade in 4:
			kit.configure(gun, 6, grade)
			var fitted: int = kit.fitted_stats.get("damage", Game.Arsenal.SHOT_DAMAGE[gun])
			var equivalent := Game.Arsenal.damage_at_ammo_level(gun, fitted, grade)
			check(kit.damage == roundi(equivalent * 0.9) and kit.damage < equivalent, "Police ammo shares player bonuses with reduced damage")
		for round_index in kit.capacity:
			check(kit.spend_round(), "An NPC can fire every round in its magazine")
		check(kit.rounds == 0 and not kit.spend_round(), "An empty NPC weapon cannot fire")
		var reload_step := kit.reload_left
		kit.configure(gun, 6, 0)
		kit.advance_reload(reload_step * 0.5)
		check(kit.rounds == 0 and not kit.spend_round(), "Reissuing the same model preserves an unfinished reload")
		kit.advance_reload(reload_step * 0.5)
		if gun == Game.Arsenal.SHOTGUN:
			check(kit.rounds == 1 and not kit.spend_round(), "The NPC loads one shell at a time")
			kit.advance_reload(reload_step * kit.capacity)
		check(kit.rounds == kit.capacity and kit.spend_round(), "The NPC can fire again after reloading")


func check_police_weapons(unit: Wanted.Unit, officer: Game.Traffic.CruiserDriver.Officer) -> void:
	const Weapons := Wanted.Weapons
	var target := wanted._fire_target()
	var shots := [0]
	var count_shot := func(_at: Vector2): shots[0] += 1
	game.gunshot_fired.connect(count_shot)
	var ammo_grades := [0, 1, 1, 1, 2]
	var mod_counts := [0, 0, 1, 1, 2]
	for rank in range(2, Wanted.MAX_LEVEL + 1):
		wanted.level = rank
		var gun := Weapons.gun_for(rank, officer.appearance_seed)
		var expected := Weapons.new()
		expected.configure(gun, 2 + int(mod_counts[rank - 2]), ammo_grades[rank - 2])
		wanted._advance_unit(unit, 0.0)
		check(unit.loadout.ammo_level == ammo_grades[rank - 2] and unit.loadout.parts == expected.parts,
				"Fixed service ammo and parts")
		check(officer.equipped == gun and officer.weapon.visible
				and officer.weapon.get_node("Artwork").texture == gun
				and officer.fitted == unit.loadout.parts
				and officer.weapon.get_node("Shot").stream == Weapons.SOUND[gun],
				"Each tier equips its officer with matching artwork and sound")
	var kit := unit.loadout
	kit.configure(game.CARBINE, 4)
	var service_parts := kit.parts
	var service_damage := kit.damage
	kit.configure(game.CARBINE, 5)
	check((kit.parts & service_parts) == service_parts and kit.parts != service_parts
			and kit.damage > service_damage, "The five-star carbine retains its fitted parts and adds barrel damage")
	kit.configure(game.SHOTGUN, 3)
	var service_spread := kit.spread
	var service_interval := kit.interval
	kit.configure(game.SHOTGUN, 5)
	check(kit.spread < service_spread and kit.interval < service_interval,
			"Internal upgrades improve accuracy and firing cadence on guns without catalog parts")
	var reach := float(game._pistol.reach) * Weapons.RANGE_FACTOR
	wanted.level = 2
	wanted._advance_unit(unit, 0.0)
	var at_limit := target - (officer.to_global(officer.aim_center) - officer.global_position) - Vector2.RIGHT * reach
	officer.position = at_limit + Vector2.RIGHT
	wanted.center = officer.position
	unit.shot_in = 0.0
	wanted._advance_unit(unit, 0.0)
	var fired_inside: int = shots[0]
	officer.position = at_limit - Vector2.RIGHT
	unit.shot_in = 0.0
	wanted._advance_unit(unit, 0.0)
	check(fired_inside > 0 and shots[0] == fired_inside and officer.weapon.visible,
			"An extra pixel outside pistol range keeps the raised weapon silent")
	officer.position = at_limit + Vector2.RIGHT
	wanted._advance_unit(unit, 0.0)
	check(shots[0] == fired_inside + 1, "Returning from the hold band does not restart the draw timer")
	officer.position = at_limit - Vector2.RIGHT * (Weapons.HOLSTER_MARGIN + 1.0)
	wanted._advance_unit(unit, 0.0)
	check(not officer.weapon.visible, "Leaving the hold band holsters the firearm")
	officer.position = at_limit - Vector2.RIGHT
	wanted._advance_unit(unit, 0.0)
	check(not officer.weapon.visible, "A holstered officer must enter firing range to draw")
	game.gunshot_fired.disconnect(count_shot)


func sample_police_hits(unit: Wanted.Unit, officer: Game.Traffic.CruiserDriver.Officer,
		distance: float, health_fraction: float) -> int:
	officer.position = game.player.position - Vector2(distance, 0)
	var previous_health := game.vitals.health
	var target_health := (game.vitals.BASE_CAP + game.vitals.extra_health) * health_fraction
	var hits := 0
	seed(8042)
	for shot in 64:
		game.actions.advance(1.0)
		if unit.loadout.reload_left > 0.0:
			var half_reload := unit.loadout.reload_left * 0.5
			unit.shot_in = 0.0
			wanted._aim_and_fire(unit, officer, half_reload)
			check(unit.loadout.rounds == 0 and not officer.weapon.visible, "An officer lowers an empty pistol to reload")
			wanted._aim_and_fire(unit, officer, half_reload)
			check(unit.loadout.rounds == unit.loadout.capacity, "The officer finishes reloading before shooting again")
		game.vitals.health = target_health
		unit.shot_in = 0.0
		wanted._aim_and_fire(unit, officer, 1.0 / 60.0)
		hits += int(game.vitals.health < target_health)
	game.vitals.health = previous_health
	return hits


func check_reboarding(unit: Wanted.Unit) -> void:
	var officer := unit.officer.rig
	var cruiser := unit.trip.car
	var siren: AudioStreamPlayer2D = cruiser.get_node("Sprite/Beacon/Siren")
	check(not siren.playing, "The parked patrol car falls silent when the officer dismounts")
	var health: int = unit.officer.health
	# Break sight to the getaway car regardless of the responding officer's gun.
	var street_view := root.canvas_transform
	game._board_vehicle(game.car, true)
	game.car.position += Vector2.RIGHT * 600
	var wall := StaticBody2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(12, 400)
	var collision := CollisionShape2D.new()
	collision.shape = shape
	wall.add_child(collision)
	wall.position = game.car.position - Vector2.RIGHT * 150
	game.add_child(wall)
	game.camera.enabled = false
	root.canvas_transform = street_view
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
	wall.free()
	game.camera.enabled = true
	if unit.officer:
		game._leave_vehicle(game.car.exit_position(game.player, game._player_bounds))
		return
	var partner := wanted._crewmate(unit)
	if partner:
		for i in 360:
			if not partner.officer:
				break
			await physics_frame
		check(not partner.officer and cruiser.driver_view.passenger != null, "The cruiser collects its passenger before departing")
	# Exercise a getaway here. A stationary suspect is handled by the vehicle-stop test.
	var forward := Vector2.from_angle(cruiser._travel_angle)
	game.car.position = cruiser.position + forward * 140
	var before := cruiser.position
	for i in 14:
		game.car.drive(forward, game._map_bounds, 1.0 / 60.0, true)
		await physics_frame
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


func check_vehicle_interception() -> void:
	const DT := 1.0 / 60.0
	game.set_physics_process(false)
	game.traffic.set_physics_process(false)
	wanted.set_physics_process(false)
	# Isolate the two chassis on a clear strip outside the populated island.
	game._map_bounds = Rect2(-20000, -20000, 40000, 40000)
	var sedan: VehicleChassis = preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate()
	sedan.position = Vector2(-15000, -15000)
	game.get_node("Objects").add_child(sedan)
	game._board_vehicle(sedan, true)
	var trip := Game.Traffic.Trip.new()
	trip.car = (load(Game.Traffic.CRUISER_PATH) as PackedScene).instantiate()
	var cruiser := trip.car
	cruiser.position = sedan.position + Vector2.LEFT * 165.0
	game.get_node("Objects").add_child(cruiser)
	var cabin := cruiser.driver_view as Game.Traffic.CruiserDriver
	cabin.assign_officer(111)
	cabin.assign_officer(222, true)
	game.traffic.assign_response(trip, sedan.position)
	wanted._add_cruiser(trip, true)
	wanted.phase = Wanted.Phase.PURSUIT
	wanted.level = 2
	var driver := wanted.units[0]
	var passenger := wanted.units[1]
	passenger.loadout.spread = 0.0
	var shots: Array[Vector2] = []
	var record := func(at: Vector2): shots.append(at)
	game.gunshot_fired.connect(record)
	var blocked := false
	var health := sedan.condition.health
	for i in 480:
		await physics_frame
		sedan.drive(Vector2.RIGHT * 0.38, game._map_bounds, DT, true)
		wanted.center = cruiser.position
		wanted._last_known = sedan.position
		wanted._advance_unit(driver, DT)
		wanted._advance_unit(passenger, DT)
		game.traffic._drive(trip, DT, [sedan, cruiser])
		var gap := cruiser.position - sedan.position
		if trip.blocking and gap.x > 45 and absf(gap.y) < 15 and cruiser.velocity.length() < 12:
			blocked = true
			break
	check(blocked, "A cruiser overtakes from behind, merges ahead and brakes across the route")
	check(not shots.is_empty() and sedan.condition.health < health and cruiser.condition.health == cruiser.condition.max_health,
			"The seated passenger shoots the moving car during the pass and clears its own cruiser")
	check(passenger.loadout.rounds == passenger.loadout.capacity - shots.size(), "Each passenger shot uses one round")
	var approach_speed := sedan.velocity.length()
	var stopped_by_cruiser := false
	for i in 120:
		await physics_frame
		sedan.drive(Vector2.RIGHT * 0.38, game._map_bounds, DT, true)
		wanted._advance_unit(driver, DT)
		game.traffic._drive(trip, DT, [sedan, cruiser])
		if sedan.velocity.length() < approach_speed * 0.2 and sedan.position.distance_to(cruiser.position) < 85.0:
			stopped_by_cruiser = true
			break
	check(stopped_by_cruiser, "The blocking cruiser physically slows the car despite continued throttle")
	var old_stop := trip.response_target
	var count := shots.size()
	passenger.shot_in = 0.0
	sedan.position += Vector2.DOWN * 1000
	wanted._advance_unit(driver, 0.2)
	check(trip.response_target.distance_to(old_stop) > 100.0, "A driver who evades the block gets a new interception")
	wanted._advance_unit(passenger, DT)
	check(shots.size() == count, "A passenger holds fire beyond weapon range")
	sedan.position = cruiser.position + Vector2.RIGHT * 105
	await physics_frame
	wanted._advance_unit(driver, 2.0)
	check(shots.size() == count, "The driver concentrates on steering while in range")
	wanted.level = 1
	sedan.velocity = Vector2.RIGHT * 85
	var driver_health := game.vitals.health
	var car_health := sedan.condition.health
	wanted._prepare_loadout(passenger, cabin.passenger)
	passenger.loadout.spread = 0.0
	passenger.shot_in = 0.0
	wanted._advance_unit(passenger, DT)
	check(shots.size() == count + 1 and sedan.condition.health < car_health and game.vitals.health == driver_health,
			"A one-star passenger fires at the moving vehicle and only the vehicle loses health")
	count = shots.size()
	wanted.level = 2
	var wall := StaticBody2D.new()
	var collision := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(8, 120)
	collision.shape = shape
	wall.add_child(collision)
	wall.position = cruiser.position.lerp(sedan.position, 0.5)
	game.add_child(wall)
	await physics_frame
	wanted._advance_unit(passenger, 2.0)
	check(shots.size() == count, "Cover blocks the passenger's shot")
	wall.free()
	cabin.release_officer(true).free()
	wanted._advance_unit(driver, 2.0)
	check(shots.size() == count, "A solo driver continues the interception without firing")
	game.gunshot_fired.disconnect(record)
	await check_cruiser_fatigue(driver, sedan)
	check_directional_search(driver, sedan)
	wanted._clear()
	check(is_inf(trip.pursuit_speed_limit), "Ending the response clears the pursuit speed limit")
	await check_stopped_vehicle(sedan, false)
	var roadster: VehicleChassis = preload("res://vehicles/roadster/Roadster.tscn").instantiate()
	game.get_node("Objects").add_child(roadster)
	await check_stopped_vehicle(roadster, true)
	await check_obstructed_vehicle_stop(sedan, true)
	await check_obstructed_vehicle_stop(sedan, false)


func check_stopped_vehicle(sedan: VehicleChassis, paired: bool) -> void:
	const DT := 1.0 / 60.0
	sedan.park()
	sedan.position = Vector2(-14000, -12000 if paired else -13000)
	if not game._driving:
		game._board_vehicle(sedan, true)
	var trip := Game.Traffic.Trip.new()
	trip.car = (load(Game.Traffic.CRUISER_PATH) as PackedScene).instantiate()
	trip.car.position = sedan.position + Vector2.RIGHT * 300
	game.get_node("Objects").add_child(trip.car)
	trip.car.driver_view.assign_officer(123)
	if paired:
		trip.car.driver_view.assign_officer(456, true)
	game.traffic.assign_response(trip, sedan.position)
	wanted._accept_report(1, sedan.position)
	wanted.phase = Wanted.Phase.PURSUIT
	wanted._backup_available_at = wanted._elapsed + 60.0
	var driver := wanted._add_cruiser(trip, true)
	var approach_time := 0.0
	for tick in 600:
		await physics_frame
		wanted._physics_process(DT)
		if trip.car.position.distance_to(sedan.position) <= Wanted.VEHICLE_STOP_RANGE:
			approach_time += DT
		if driver.officer:
			break
		game.traffic._drive(trip, DT, [sedan, trip.car])
	check(driver.officer != null and game._driving and approach_time + DT >= Wanted.VEHICLE_STOP_DELAY
			and trip.car.velocity.is_zero_approx(), "The one-star cruiser closes from ahead, waits through a brief stop and parks before deploying")
	if not driver.officer:
		wanted._clear()
		return
	var body_health := sedan.condition.health
	var player_health := game.vitals.health
	# Aim spread is tested separately. Here a clear shot must reach the vehicle damage path.
	for unit in wanted.units:
		if unit.officer:
			wanted._prepare_loadout(unit, unit.officer.rig)
			unit.loadout.spread = 0.0
			unit.aim_point = Vector2.INF
	var shots: Array[Vector2] = []
	var record := func(at: Vector2): shots.append(at)
	game.gunshot_fired.connect(record)
	for tick in 180:
		await physics_frame
		wanted._physics_process(DT)
		if sedan.condition.health < body_health:
			break
	check(not shots.is_empty() and sedan.condition.health < body_health and game.vitals.health == player_health
			and game._driving, "One-star officers damage the stopped car after deploying and spare its driver")
	if paired:
		# A returning driver can be aboard while the other officer still has a clear shot.
		var partner := wanted._crewmate(driver)
		sedan.position = trip.car.position + Vector2.DOWN * 145
		sedan.velocity = Vector2.DOWN * 60
		if not partner.officer:
			wanted._dismount(partner)
		partner.officer.rig.position = trip.car.position + Vector2.DOWN * 62
		driver.officer.rig.position = trip.car.exit_position(driver.officer.rig, game._player_bounds)
		wanted._return_to_cruiser(driver, DT)
		check(trip.waiting_for_crew and partner.officer != null, "The driver is waiting for the second officer")
		for tick in 120:
			await physics_frame
			wanted._physics_process(DT)
			if not trip.waiting_for_crew:
				break
		check(not trip.waiting_for_crew and trip.car.driver_view.passenger != null,
				"The second officer boards when the suspect drives away within firing range")
		var departure := trip.car.position
		game.traffic.trips[trip.car] = trip
		for tick in 45:
			await physics_frame
			sedan.drive(Vector2.DOWN * 0.4, game._map_bounds, DT, true)
			wanted._physics_process(DT)
			game.traffic._physics_process(DT)
		check(trip.car.position.distance_to(departure) > 8.0, "The reunited crew drives away from the stop")
		game.traffic.trips.erase(trip.car)
	sedan.position += Vector2.LEFT * 600
	sedan.velocity = Vector2.LEFT * 80
	for tick in 240:
		await physics_frame
		wanted._physics_process(DT)
		if not driver.officer and not trip.waiting_for_crew:
			break
	check(not driver.officer and game._driving and not trip.waiting_for_crew
			and (not paired or trip.car.driver_view.passenger != null), "Driving away interrupts the stop and the crew returns to the cruiser")
	sedan.park()
	body_health = sedan.condition.health
	for tick in 720:
		await physics_frame
		wanted._physics_process(DT)
		if sedan.condition.health < body_health and driver.officer:
			break
		if not trip.claimed and not trip.waiting_for_crew:
			game.traffic._drive(trip, DT, [sedan, trip.car])
	check(driver.officer and game._driving and wanted.phase == Wanted.Phase.PURSUIT, "Stopping again allows the officers to deploy again")
	game._leave_vehicle(sedan.exit_position(game.player, game._player_bounds))
	var before := shots.size()
	for tick in 100:
		await physics_frame
		wanted._physics_process(DT)
	check(shots.size() == before and wanted.phase == Wanted.Phase.PURSUIT, "Exiting the car immediately ends one-star gunfire")
	game.gunshot_fired.disconnect(record)
	wanted._clear()


func check_obstructed_vehicle_stop(sedan: VehicleChassis, doors_blocked: bool) -> void:
	const DT := 1.0 / 60.0
	sedan.position = Vector2(-14000, -11000 if doors_blocked else -10000)
	if not game._driving:
		game._board_vehicle(sedan, true)
	var trip := Game.Traffic.Trip.new()
	trip.car = (load(Game.Traffic.CRUISER_PATH) as PackedScene).instantiate()
	var parked := sedan.position + Vector2.RIGHT * 72
	trip.car.position = parked
	game.get_node("Objects").add_child(trip.car)
	trip.car._set_travel_angle(0.0)
	trip.car.driver_view.assign_officer(123)
	var posts := StaticBody2D.new()
	var obstacles := [Vector2(4, -23), Vector2(4, 23)] if doors_blocked else [Vector2(-40, 0)]
	for at: Vector2 in obstacles:
		var collider := CollisionShape2D.new()
		var shape := RectangleShape2D.new()
		shape.size = Vector2(20, 6) if doors_blocked else Vector2(3, 64)
		collider.shape = shape
		collider.position = at
		posts.add_child(collider)
	posts.position = parked
	game.add_child(posts)
	await physics_frame
	if doors_blocked:
		check(not trip.car.exit_position(game.player, game._player_bounds).is_finite(), "Both cruiser doors are obstructed at the first stop")
	else:
		check(not wanted._sees(trip.car, sedan), "A wall obscures the stopped suspect")
	game.traffic.assign_response(trip, sedan.position)
	wanted._accept_report(1, sedan.position)
	wanted.phase = Wanted.Phase.PURSUIT
	wanted._backup_available_at = wanted._elapsed + 60.0
	var driver := wanted._add_cruiser(trip, true)
	for tick in 360:
		await physics_frame
		wanted._physics_process(DT)
		if driver.officer:
			break
		game.traffic._drive(trip, DT, [sedan, trip.car])
	check(driver.officer != null, "Police continue on foot after an obstructed stop")
	if doors_blocked:
		check(trip.car.position.distance_to(parked) > 15, "The cruiser moves until a door is clear")
	wanted._clear()
	posts.free()


func check_directional_search(driver: Wanted.Unit, sedan: VehicleChassis) -> void:
	const DT := 1.0 / 60.0
	var origin := driver.trip.car.position
	game._player_bounds = game._map_bounds
	wanted.escape_time = DT
	wanted._accept_report(1, origin)
	wanted._check_local_in = 30.0
	wanted._dispatch_in = 30.0
	sedan.position = origin + Vector2.RIGHT * 600
	wanted._physics_process(DT)
	check(driver.trip.response_target.x > origin.x and driver.trip.response_target != sedan.position
			and driver.trip.quarry == null, "A searching cruiser heads toward the occupied car without starting interception")
	sedan.position = origin + Vector2.LEFT * 600
	wanted._physics_process(3.1)
	check(driver.trip.response_target.x < origin.x and wanted.phase == Wanted.Phase.SEARCH
			and wanted.center == origin, "The cruiser redirects its blue-zone search when the player changes sides")
	var radius := wanted._zone_radius(Wanted.Phase.SEARCH)
	sedan.position = origin + Vector2.RIGHT * radius * 2
	wanted._physics_process(3.1)
	var cruiser_goal := driver.trip.response_target - origin
	check(cruiser_goal.x > 0 and cruiser_goal.length() <= radius + 0.01 and wanted.escape_time > 0,
			"The cruiser searches the player's side of the circle while the player escapes outside it")
	wanted._dismount(driver)
	if not driver.officer:
		check(false, "The search officer can dismount on the clear strip")
		return
	sedan.position = origin + Vector2.DOWN * 600
	wanted._physics_process(3.1)
	check(driver.goal.y > origin.y and driver.goal != sedan.position and wanted._last_known == origin,
			"A foot officer searches toward the player while the report remains the last confirmed location")
	sedan.position = origin + Vector2.UP * radius * 2
	wanted._physics_process(3.1)
	var foot_goal := driver.goal - origin
	check(foot_goal.y < 0 and foot_goal.length() <= radius + 0.01 and wanted.phase == Wanted.Phase.SEARCH,
			"The foot officer turns toward the escaped player and keeps the waypoint inside the circle")
	wanted._physics_process(Wanted.ESCAPE_SECONDS - wanted.escape_time + DT)
	check(wanted.phase == Wanted.Phase.CLEAR and game.minimap._zone_radius == 0.0,
			"Directional searching still ends when the player stays outside for the escape countdown")


func check_cruiser_fatigue(driver: Wanted.Unit, sedan: VehicleChassis) -> void:
	const DT := 1.0 / 60.0
	var trip := driver.trip
	var cruiser := trip.car
	cruiser.park()
	cruiser.position = Vector2(-15000, -14000)
	sedan.park()
	sedan.position = cruiser.position + Vector2.RIGHT * 10000
	game.traffic.assign_response(trip, sedan.position)
	wanted.level = 1
	driver.chase_time = 0.0
	for tick in range(1, 28 * 60 + 1):
		await physics_frame
		wanted.center = cruiser.position
		wanted._last_known = sedan.position
		wanted._advance_unit(driver, DT)
		game.traffic._drive(trip, DT, [sedan, cruiser])
		if tick == 24 * 60:
			check(absf(trip.road_speed - cruiser.drive_speed) < 1.0, "The cruiser holds full speed for 24 seconds at one star")
	var early_ratio := lerpf(1.0, 57.5 / 120.0, 4.0 / Wanted.CHASE_FATIGUE_SECONDS)
	check(absf(trip.road_speed - cruiser.drive_speed * early_ratio) < 1.0, "The cruiser slows gradually during the first four seconds of fatigue")
	wanted.level = 6
	for tick in 90:
		await physics_frame
		wanted.center = cruiser.position
		wanted._advance_unit(driver, DT)
		game.traffic._drive(trip, DT, [sedan, cruiser])
	check(absf(trip.road_speed - cruiser.drive_speed * 1.06) < 1.0, "A six-star cruiser reaches its boosted speed after 28 seconds of pursuit")
	for rank in range(1, 7):
		driver.chase_time = 24.0 + (rank - 1) * 5.0
		var bonus := 1.0 + maxi(0, rank - 3) * 0.02
		check(is_equal_approx(driver.advance_chase_speed_ratio(rank, 0.0), bonus), "Full speed until the endurance threshold at rank %d" % rank)
		var tired_ratio := (55.0 + 2.5 * rank) / Wanted.Unit.fresh_foot_speed(rank)
		for quarter in range(1, 5):
			var speed_ratio := driver.advance_chase_speed_ratio(rank, Wanted.CHASE_FATIGUE_SECONDS / 4.0)
			var expected := lerpf(1.0, tired_ratio, quarter / 4.0) * bonus
			check(is_equal_approx(speed_ratio, expected), "Gradual fatigue at quarter %d, rank %d" % [quarter, rank])
		check(is_equal_approx(driver.advance_chase_speed_ratio(rank, 10.0), tired_ratio * bonus), "Sustained pursuit holds the exhausted speed at rank %d" % rank)


func check_patrol_sight(origin: Vector2) -> void:
	var foot: Array[Wanted.Unit] = []
	var cruiser: Wanted.Unit
	for unit in wanted.units:
		check(origin.distance_to(unit.body().position) < Wanted.BASE_PATROL_RADIUS, "Patrol starts within its marked area")
		if unit.officer:
			foot.append(unit)
		elif not unit.passenger_seat:
			cruiser = unit
	check(foot.size() == 2 and cruiser != null, "The area has both foot patrols and a staffed cruiser")
	if foot.is_empty() or not cruiser:
		return
	var before := cruiser.body().position
	var feet_before := foot[0].body().position
	await frames(120)
	check(cruiser.body().position.distance_to(before) > 1 and foot[0].body().position.distance_to(feet_before) > 1,
			"Both patrols move while stars are hidden")
	# Exercise sight in a clear area with a single known obstruction.
	var post := Vector2(-2400, -2400)
	foot[0].body().position = post
	game.player.position = post + Vector2.RIGHT * 90
	var wall := StaticBody2D.new()
	var collider := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(8, 160)
	collider.shape = shape
	wall.add_child(collider)
	wall.position = post + Vector2.RIGHT * 45
	game.add_child(wall)
	await frames(2)
	check(wanted.level == 0, "Cover prevents recognition")
	wall.free()
	await frames(2)
	check(wanted.phase == Wanted.Phase.PURSUIT and wanted.level == 1, "A foot patrol restores the lost star on sight")
	check(not game.minimap.patrol_countdown.visible, "Resuming pursuit hides the patrol countdown")
	# Escaping again after escalation retains the origin and the new level.
	wanted._accept_report(4, post)
	game.player.position = post + Vector2.RIGHT * 1410
	await frames(2)
	check(game.minimap._zone_radius == 1440.0 and wanted.escape_time == 0,
			"Escalating to four stars expands the active red zone on the map and in pursuit")
	game.player.position = origin + Vector2.RIGHT * 4000
	wanted._begin_patrol()
	await frames(90)
	check(wanted.center == origin and wanted.level == 0, "The second escape keeps the original report location")
	for unit in wanted.units:
		if not unit.officer and not unit.passenger_seat:
			cruiser = unit
			break
	cruiser.body().position = post
	game.car.position = post + Vector2.RIGHT * 85
	await frames(2)
	check(wanted.level == 4 and wanted.phase == Wanted.Phase.PURSUIT and cruiser.trip.car.emergency_response,
			"Recognizing the parked player vehicle returns the cruiser to pursuit at the last four-star level")


func check_patrol_levels(origin: Vector2) -> void:
	var expected_radius := 1600.0
	for rank in range(1, Wanted.MAX_LEVEL + 1):
		wanted._clear()
		wanted._accept_report(rank, origin)
		wanted._begin_patrol()
		var seconds := 60 + (rank - 1) * 15
		check(is_equal_approx(wanted._patrol_ends_at - wanted._elapsed, seconds)
				and game.minimap.patrol_countdown.visible, "Patrol duration scales with the escaped rank %d" % rank)
		if rank == 1:
			check(game.minimap.patrol_countdown.text == "1:00", "A one-star patrol starts at one minute")
		await frames(340)
		var drivers := 0
		var walkers := 0
		var passengers := 0
		for unit in wanted.units:
			if unit.officer:
				walkers += 1
			elif unit.passenger_seat:
				passengers += 1
			else:
				drivers += 1
			check(unit.body().position.distance_to(origin) <= expected_radius, "All patrols stay inside the marked area")
		check(wanted.phase == Wanted.Phase.PATROL and wanted.level == 0
				and game.minimap._zone_radius == expected_radius and game.minimap._zone_kind == Wanted.Map.Zone.PATROL,
				"Map shows the dormant patrol radius for rank %d" % rank)
		check(walkers == rank + 1 and drivers == ceili(rank / 2.0) and passengers == drivers,
				"Foot and vehicle staffing for rank %d" % rank)
		wanted._elapsed = wanted._patrol_ends_at - 0.08
		await frames(2)
		check(game.minimap.patrol_countdown.text == "0:01" and wanted.phase == Wanted.Phase.PATROL,
				"The last patrol second remains visible")
		await frames(6)
		check(wanted.phase == Wanted.Phase.CLEAR and wanted.units.is_empty() and wanted.level == 0
				and game.minimap._zone_radius == 0.0 and not game.minimap.patrol_countdown.visible,
				"Patrol expiry releases the officers and clears both the map zone and countdown")
		expected_radius += 240.0


func check_search_escape() -> void:
	wanted._clear()
	if game._driving:
		game._leave_vehicle(game.car.exit_position(game.player, game._player_bounds))
	var home := game.player.position
	var stars := game.get_node("HUD/WantedStars")
	wanted._accept_report(1, home)
	wanted._check_local_in = 30.0
	wanted._dispatch_in = 30.0
	await frames(3)
	check(game.minimap._zone_radius == Wanted.SEARCH_RADIUS, "The one-star blue zone uses the base search radius")
	if DisplayServer.accessibility_should_reduce_animation():
		check(game.minimap._zone_reveal == 1.0, "Reduced motion shows the full search zone immediately")
	else:
		check(game.minimap._zone_reveal < 1.0, "A new blue search zone expands onto the map")
	game.player.position = home + Vector2.RIGHT * (Wanted.SEARCH_RADIUS + 20)
	await frames(4)
	check(wanted.escape_time > 0 and stars.visible and stars.lit == 0, "Leaving the blue zone dims the stars")
	await frames(23)
	check(stars.lit == 1, "The stars light up again while escaping the blue zone")
	game.player.position = home + Vector2.RIGHT * (Wanted.SEARCH_RADIUS - 20)
	await frames(3)
	check(wanted.escape_time == 0 and stars.lit == 1, "Re-entering the blue zone cancels escape")
	game.player.position = home + Vector2.RIGHT * (Wanted.SEARCH_RADIUS + 20)
	# Leaving just before a local search expires still gives a full escape countdown.
	wanted._on_scene = true
	wanted._search_time = Wanted.SEARCH_SECONDS - 0.5
	await frames(floori(Wanted.ESCAPE_SECONDS * 60) - 3)
	check(wanted.phase == Wanted.Phase.SEARCH, "Escaping requires a fresh, uninterrupted countdown")
	await frames(6)
	check(wanted.phase == Wanted.Phase.CLEAR and wanted.level == 0 and wanted.units.is_empty()
			and game.minimap._zone_radius == 0 and not stars.visible, "Escaping the blue search clears the alert")
	game.player.position = home
	wanted._accept_report(4, home)
	game.player.position = home + Vector2.RIGHT * 1300
	await frames(2)
	check(game.minimap._zone_radius == 1320.0 and wanted.escape_time == 0,
			"The four-star blue zone includes the outer search area on the map and in escape logic")
	game.player.position = home + Vector2.RIGHT * 1340
	await frames(2)
	check(wanted.escape_time > 0, "Crossing the four-star search boundary starts evasion")
	game.player.position = home
	wanted._on_scene = true
	wanted._search_time = Wanted.SEARCH_SECONDS - 0.1
	await frames(12)
	check(wanted.phase == Wanted.Phase.CLEAR and wanted.level == 0 and wanted.units.is_empty()
			and game.minimap._zone_radius == 0 and not stars.visible, "An unsuccessful blue search expires without a patrol")


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = wallet_path
	game.arsenal.ammo_upgrade_path = ""
	# A fixed sedan survives the early police shot and gives later impact tests a stable footprint.
	game.get_node("Objects/StarterCar").remove_meta(&"parking_heading")
	root.add_child(game)
	game.set_process_unhandled_input(false)
	current_scene = game
	game.traffic._rng.seed = 8042
	game.get_node("Pedestrians").set_physics_process(false)
	game.melee_help_chance = 0.0
	wanted = game.get_node("Wanted")
	var stars := game.get_node("HUD/WantedStars")
	check(not stars.is_visible_in_tree(), "The wanted stars are hidden at startup")
	var home := game.player.position
	check_overlapping_crimes()
	check_police_ammo()
	await check_police_pistol()
	# Repeated damage samples can trigger the same hospital transition as a live pursuit.
	while game._death_pending:
		await physics_frame
	await check_threats()
	game.player.position = Vector2(-2200, -2200)
	var victim := pedestrian(Vector2(21, 0))
	victim.get_node("Combat").counter_chance = 0.0
	game.player.facing = CharacterRig.Facing.RIGHT
	await frames(2)
	game._strike_npc(0)
	check(wanted.pending_crimes.size() == 1 and wanted.level == 0, "An unwitnessed assault schedules one delayed alert")
	var scene_of_crime := game.player.position
	game.player.position += Vector2(0, 400)
	await frames(250)
	check(wanted.level == 1 and wanted.center == scene_of_crime, "Police search where the unwitnessed assault occurred")
	wanted._clear()
	game.player.position = scene_of_crime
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
	check(wanted.pending_crimes.size() == 1 and not wanted._sees(caller, game.player),
			"A wall blocks sight while the crime still triggers an alert")
	wanted._advance_crimes(Wanted.MAX_CRIME_DELAY)
	wanted._clear()
	wall.free()
	game.player.position = home
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	victim.position = home + Vector2(21, 0)
	caller.position = home + Vector2(-40, 0)
	await frames(2)
	game._strike_npc(0)
	check(not wanted.pending_crimes.is_empty() and wanted.level == 0, "A witnessed punch also waits for its alert")
	for i in 250:
		await physics_frame
		if wanted.level > 0:
			break
	check(wanted.level == 1 and stars.is_visible_in_tree() and wanted.phase == Wanted.Phase.SEARCH and wanted.center == home, "One visible star and a fixed blue search area")
	await frames(90)
	check(wanted.units.is_empty(), "The report gives the player time before police respond")
	wanted._accept_report(1, home)
	for i in 100:
		await physics_frame
		if not wanted.units.is_empty():
			break
	check(not wanted.units.is_empty(), "Dispatch created an occupied patrol car")
	if wanted.units.is_empty():
		quit(1)
		return
	var unit := wanted.units[0]
	var spawn := unit.body().global_position
	var siren := unit.trip.car.get_node("Sprite/Beacon/Siren") as AudioStreamPlayer2D
	var view := root.get_canvas_transform().affine_inverse() * root.get_visible_rect()
	check(siren.playing and siren.global_position.distance_to(game.player.position) < siren.max_distance,
			"The responding cruiser is within hearing distance when its siren starts")
	await frames(60)
	check(not view.grow(45).has_point(unit.body().global_position) and siren.playing,
			"The cruiser remains offscreen for at least a second with its siren sounding")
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
	# Isolate the endurance measurement from random gunfire and a hospital respawn.
	var previous_melee := Wanted.Combat.force_melee_counter
	Wanted.Combat.force_melee_counter = true
	game.vitals.restore(100, 0)
	var fresh := measure_pursuit(unit, 1, 0)
	var tired := measure_pursuit(unit, 1, 28)
	var serious := measure_pursuit(unit, 5, 28)
	Wanted.Combat.force_melee_counter = previous_melee
	check(tired > 0 and tired < fresh and absf(serious - 132.0 * 1.04) < 1.0,
			"One-star officers tire while five-star officers still run at their boosted pace")
	# Reproduce the storefront obstruction with the two characters on opposite sides.
	var parked := game.car.global_position
	game.player.position = parked + Vector2.UP * 38
	pursuer.position = parked + Vector2.DOWN * 65
	wanted.level = 1
	unit.chase_time = 0
	var hits := [0]
	game.player.melee_hit.connect(func(): hits[0] += 1)
	var car_half_width := game.traffic._footprint_extent(game.car, Vector2.RIGHT)
	var lateral := 0.0
	for i in 210:
		await physics_frame
		lateral = maxf(lateral, absf(pursuer.position.x - parked.x))
		if hits[0] > 0 and pursuer.position.y < parked.y:
			break
	check(hits[0] > 0 and pursuer.position.y < parked.y and lateral >= car_half_width - 1.0, "The dispatched officer rounds the parked car and strikes the player")
	await check_reboarding(unit)
	game.player.position = wanted.center + Vector2(900, 0)
	await frames(3)
	check(wanted.escape_time == 0 and game.minimap._zone_radius == Wanted.PURSUIT_RADIUS,
			"The expanded red zone covers a suspect 900 units away on the HUD and in pursuit logic")
	game.player.position = wanted.center + Vector2(Wanted.PURSUIT_RADIUS + 300, 0)
	var saw_lit := false
	var saw_dim := false
	for i in 48:
		await physics_frame
		var lit: int = stars.lit
		saw_lit = saw_lit or lit == 1
		saw_dim = saw_dim or (lit == 0 and stars.is_visible_in_tree())
	check(saw_lit and saw_dim, "The wanted star flashes during evasion")
	check(wanted.escape_time > 0 and wanted.level == 1, "Leaving the red circle starts evasion")
	game.player.position = pursuer.position + Vector2(60, 0)
	await frames(3)
	check(wanted.escape_time == 0, "Re-entering the circle cancels evasion")
	game.player.position = wanted.center + Vector2(4000, 0)
	var parked_at := game.car.position
	game.car.position = game.player.position + Vector2.DOWN * 90
	await frames(ceili(Wanted.ESCAPE_SECONDS * 60) + 25)
	check(wanted.level == 0 and not stars.visible and wanted.phase == Wanted.Phase.PATROL
			and game.minimap._zone_center == home and game.minimap._zone_radius == Wanted.BASE_PATROL_RADIUS,
			"Escaping the moving pursuit marks the initial report location and hides all stars")
	wanted._clear()
	game.car.position = parked_at

	game.player.position = Vector2(-2600, -2600)
	game._equip(game.PISTOL)
	var unseen_victim := pedestrian(Vector2(85, 0))
	unseen_victim.get_node("Combat").health = 1
	await frames(2)
	game._try_fire(unseen_victim.to_global(unseen_victim.aim_center))
	check(unseen_victim.get_node("Combat").health == 0 and not wanted.pending_crimes.is_empty(),
			"A killing without a bystander schedules an alert")
	wanted._advance_crimes(Wanted.MAX_CRIME_DELAY)
	check(wanted.level == 2, "An unwitnessed killing triggers two stars")
	wanted._clear()
	wanted._elapsed += Wanted.INCIDENT_WINDOW + 1
	game.player.position = Vector2(-2200, -2200)
	caller.position = game.player.position + Vector2(-40, 0)
	var second_caller := pedestrian(Vector2(0, 80))
	var civilian := pedestrian(Vector2(85, 0))
	civilian.get_node("Combat").health = 1
	await frames(ceili(game._pistol.interval * 60) + 1)
	game._try_fire(civilian.to_global(civilian.aim_center))
	await frames(ceili(60 * (Wanted.MAX_CRIME_DELAY + Wanted.DISPATCH_DELAY + Wanted.REINFORCEMENT_INTERVAL)) + 5)
	var dispatched := wanted.units.filter(func(u: Wanted.Unit): return u.dispatched).size()
	check(wanted.level == 2 and dispatched == 2 and wanted._recent_incidents.size() == 1,
			"A civilian death counts once regardless of nearby pedestrians")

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
	check(wanted.level == 3 and wanted._recent_incidents.size() == 2 and wanted.pending_crimes.is_empty(),
			"A second death in the window immediately raises two stars to three")

	game._leave_vehicle(car.exit_position(game.player, game._player_bounds))
	for count in range(3, Wanted.SIX_STAR_INCIDENTS + 1):
		game.player.position = Vector2(-2800, -2000 - count * 150)
		var target := pedestrian(Vector2(80, 0))
		target.get_node("Combat").health = 1
		await frames(ceili(game._pistol.interval * 60) + 1)
		game._rounds[game.PISTOL] = 3
		game._burst[game.PISTOL] = 0.0
		game._try_fire(target.to_global(target.aim_center))
		var expected := 3
		if count >= Wanted.SIX_STAR_INCIDENTS:
			expected = 6
		elif count >= 8:
			expected = 5
		elif count >= 5:
			expected = 4
		wanted._advance_crimes(Wanted.MAX_CRIME_DELAY)
		check(wanted._recent_incidents.size() == count and wanted.level == expected and wanted.pending_crimes.is_empty(),
				"Unwitnessed deaths count toward the escalation thresholds: %d" % count)
		await frames(2)
		var blink_off := wanted.escape_time > 0 and fmod(wanted.escape_time, 0.7) < 0.35
		check(stars._level == expected and stars.lit == (0 if blink_off else expected),
				"The HUD shows the new level and flashes during escape")
	wanted._clear()
	wanted._elapsed += Wanted.INCIDENT_WINDOW + 1
	game.player.position = Vector2(-2400, -2400)
	second_caller.position = game.player.position + Vector2(-40, 0)
	var late_victim := pedestrian(Vector2(80, 0))
	late_victim.get_node("Combat").health = 1
	await frames(2)
	game._rounds[game.PISTOL] = 3
	game._burst[game.PISTOL] = 0.0
	await frames(ceili(game._pistol.interval * 60) + 1)
	game._try_fire(late_victim.to_global(late_victim.aim_center))
	await frames(250)
	check(wanted.level == 2, "A killing outside the consecutive-kill window starts at two stars")
	await check_explosions()
	wanted._elapsed += Wanted.INCIDENT_WINDOW + Wanted.MAX_CRIME_DELAY + 1
	game._rounds[game.PISTOL] = 3
	await frames(ceili(game._pistol.interval * 60) + 1)
	await check_attacking_police()
	await check_search_escape()
	wanted._accept_report(1, home)
	game.player.position = home + Vector2.RIGHT * 4000
	game.car.position = game.player.position + Vector2.DOWN * 90
	wanted._begin_patrol()
	await frames(120)
	await check_patrol_sight(home)
	game.player.position = home + Vector2.RIGHT * 5000
	game.car.position = game.player.position + Vector2.DOWN * 90
	await check_patrol_levels(home)
	await check_vehicle_interception()
	if not failed:
		print("Wanted reports, dispatch, search, pursuit, evasion and escalation passed.")
	game.queue_free()
	await frames(4)
	quit(int(failed))
