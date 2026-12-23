extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_vehicle_health.gd.

const Game := preload("res://world/main_island/island_game.gd")
const Chunks := preload("res://world/main_island/scenery_chunks.gd")
const ParkedPickup := preload("res://street_props/parking/ParkedPickup.tscn")
const Wanted := preload("res://world/main_island/wanted.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const BoatTow := preload("res://vehicles/boat_tow/BoatTow.tscn")
const SpecialVehicles := [
	preload("res://vehicles/optimus_prime/OptimusPrime.tscn"), preload("res://vehicles/optimus_prime/OptimusConvoy.tscn"),
	preload("res://vehicles/bumblebee/Bumblebee.tscn"), preload("res://vehicles/batmobile_1989/Batmobile1989.tscn"),
	preload("res://vehicles/hell_cycle/HellCycle.tscn"), preload("res://vehicles/red_hare/RedHare.tscn"),
	preload("res://vehicles/chocobo/Chocobo.tscn"), preload("res://vehicles/flying_nimbus/FlyingNimbus.tscn"),
	preload("res://vehicles/magic_carpet/MagicCarpet.tscn"), preload("res://vehicles/witch_broom/WitchBroom.tscn"),
]
const Motorcycle := preload("res://vehicles/dirt_bike/DirtBike.tscn")
const Bicycle := preload("res://vehicles/beach_cruiser/BeachCruiser.tscn")
const Resident := preload("res://characters/crowd/Resident.tscn")
const Shots := preload("res://characters/npc_gun_contact.gd")
var game: Game
var failed := false


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func vehicle(model: PackedScene, at: Vector2) -> VehicleChassis:
	var car: VehicleChassis = model.instantiate()
	car.position = at
	car.heading = 0
	game.get_node("Objects").add_child(car)
	return car


func check_special_vehicles(at: Vector2) -> void:
	var player := game.player
	var original_position := player.global_position
	game._equip(game.PISTOL)
	var rounds: int = game._rounds[game.PISTOL]
	var traffic_weight := 0.0
	for scene: PackedScene in SpecialVehicles:
		var index := Game.Traffic.Fleet.MODELS.find_custom(func(row: Array): return row[0] == scene.resource_path)
		check(index >= 0 and Game.Traffic.Fleet._traffic_weights[index] > 0, "Traffic can select " + scene.resource_path)
		if index >= 0:
			traffic_weight += Game.Traffic.Fleet._traffic_weights[index]
		var trip := traffic_vehicle(at, scene)
		check(trip != null, "Spawn an occupied special vehicle: " + scene.resource_path)
		if not trip:
			continue
		var special := trip.car
		var condition := special.condition
		var speed := special.drive_speed
		condition.take_impact(300.0)
		condition.take_damage(maxi(1, condition.max_health / 2))
		condition.take_damage(1000000)
		condition.restore(0)
		check(condition.invulnerable and condition.health == condition.max_health and not condition.wrecked
				and not condition.smoke and special.drive_speed == speed, "Invulnerable vehicle: " + scene.resource_path)
		var trailer := special.get_node_or_null("Trailer") as Node2D
		if trailer:
			await physics_frame
			var from := trailer.global_position + Vector2.UP * 100
			var hit := Shots.obstacle(game.player, from, Vector2.DOWN, 200)
			check(hit.get("collider") == special, "The Optimus trailer intercepts shots for the invulnerable tractor")
		if not special.has_exposed_rider():
			player.position = at + Vector2(110, 13)
			fire_at(at)
			check(trip.rider_damage == 0 and condition.health == condition.max_health, "A bodywork hit spares the driver")
		var target := special.driver_aim_point()
		player.position = target + Vector2(100, 13)
		game._rounds[game.PISTOL] = rounds
		await physics_frame
		if condition.model == "bumblebee":
			var wall := StaticBody2D.new()
			var collider := CollisionShape2D.new()
			var shape := RectangleShape2D.new()
			shape.size = Vector2(3, 50)
			collider.shape = shape
			wall.add_child(collider)
			wall.position = target + Vector2(9, 0)
			game.add_child(wall)
			await physics_frame
			fire_at(target)
			check(trip.rider_damage == 0, "Cover between the cabin edge and the driver still stops a shot")
			wall.free()
		fire_at(target)
		check(trip.rider_damage == int(game._pistol.damage) and trip.occupied_by_npc(), "Aimed shot wounds the NPC driver: " + scene.resource_path)
		var victim := game.traffic.hit_rider(special, player, 1000, true) as Shots.Combat
		check(victim and victim.health == 0 and not special.condition.wrecked, "The driver can die independently of the vehicle")
		game._board_vehicle(special, true)
		var officer := Game.Traffic.CruiserDriver.OfficerScene.instantiate()
		game.get_node("Objects").add_child(officer)
		target = special.driver_aim_point()
		officer.position = target + Vector2(80, 13)
		var unit := Wanted.Unit.new()
		unit.officer = officer.get_node("Combat")
		unit.shot_in = 0
		unit.aim_point = target
		var health := game.vitals.health
		var wanted: Wanted = game.get_node("Wanted")
		var previous_rank := wanted.level
		wanted.level = 1
		var rounds_before := unit.loadout.rounds
		wanted._aim_and_fire(unit, officer, 1.0 / 60.0)
		check(wanted._fire_target(true) == special.global_position and game.vitals.health == health
				and unit.loadout.rounds == rounds_before - 1, "One-star fire spares even an exposed driver: " + scene.resource_path)
		wanted.level = 2
		unit.shot_in = 0
		unit.aim_point = target
		wanted._aim_and_fire(unit, officer, 1.0 / 60.0)
		wanted.level = previous_rank
		check(game.vitals.health == health - unit.loadout.damage and game._driving, "Police can wound the player driving " + scene.resource_path)
		game.vitals.restore(100, 0)
		var steps: AudioStreamPlayer2D
		if condition.model == "red_hare":
			steps = game.hoofbeats
		elif condition.model == "chocobo":
			steps = game.chocobo_footsteps
		if steps:
			for tick in 12:
				special.drive(Vector2.RIGHT, game._map_bounds, 1.0 / 60.0)
			check(steps.playing and steps.stream != null, "Riding a traffic-spawned " + condition.model + " plays its footsteps")
		game._leave_vehicle(original_position)
		officer.free()
		game.traffic.trips.erase(special)
		special.free()
		at.y -= 250
	check(traffic_weight > 0 and traffic_weight < 1, "All special vehicles together are rarer than one collector car")
	game._rounds[game.PISTOL] = rounds
	player.global_position = original_position


func traffic_vehicle(at: Vector2, model: PackedScene) -> Game.Traffic.Trip:
	var lane := Game.Traffic.Lane.new()
	lane.path.add_point(at - Vector2(120, 0))
	lane.path.add_point(at + Vector2(120, 0))
	lane.length = lane.path.get_baked_length()
	return game.traffic._spawn([lane, 120.0, at], true, false, Rect2(), model)


func check_contested_wreck(at: Vector2) -> void:
	var trip := traffic_vehicle(at, Sedan)
	check(trip != null, "Spawn an occupied traffic sedan")
	if not trip:
		return
	var crowd := game.get_node("Pedestrians")
	var before: int = crowd.active.size()
	game._board_vehicle(trip.car)
	trip.car.condition.take_damage(trip.car.condition.max_health)
	check(trip.claimed and not trip.contested and not trip.responding and not game._struggle and not game._driving,
			"Destruction cancels a takeover and retires the NPC trip")
	check(crowd.active.size() == before + 1 and game.player.visible, "Both occupants leave the wreck")
	game._board_vehicle(trip.car)
	check(not game._driving, "A wreck cannot be boarded again")


func fire_at(target: Vector2) -> void:
	game._shot_cooldown[game._equipped] = 0
	game._burst[game._equipped] = 0
	game._try_fire(target)


func punch(trip: Game.Traffic.Trip) -> void:
	var event := InputEventAction.new()
	event.action = &"melee_attack"
	event.pressed = true
	game._unhandled_input(event)
	for frame in 34:
		await physics_frame
		if trip.claimed:
			break


func check_traffic_rider(at: Vector2, model: PackedScene, melee: bool) -> void:
	var trip := traffic_vehicle(at, model)
	check(trip != null, "Spawn a traffic rider")
	if not trip:
		return
	var bike := trip.car
	var player := game.player
	player.global_position = at - Vector2(85, 0)
	var seat: CharacterRig = bike.driver_view.rig
	var target: Vector2 = bike.driver_view.aim_point()
	check(seat.body.is_pixel_opaque(seat.body.to_local(target)), "An occupied cycle has a hittable torso")
	if not target.is_finite():
		return
	var crowd := game.get_node("Pedestrians")
	var before: int = crowd.active.size()
	var behind: CharacterRig = Resident.instantiate()
	var chest_height := player.to_global(player.aim_center).y - player.global_position.y
	player.global_position.y = at.y - chest_height
	behind.position = player.global_position + Vector2(155, 0)
	game.get_node("Objects").add_child(behind)
	var bystander: Shots.Combat = behind.get_node("Combat")
	fire_at(behind.to_global(behind.aim_center))
	check(bystander.health < bystander.max_health and trip.rider_damage == 0, "A shot through the occupied frame can hit someone behind it")
	behind.free()
	player.global_position = at - Vector2(85, 0)
	fire_at(target)
	check(not trip.claimed and trip.rider_damage == int(game._pistol.damage), "A bullet wounds the mounted rider without ejecting them")
	var bullet_damage := trip.rider_damage
	# Both models face east with the saddle behind the chassis origin.
	player.global_position = at + Vector2(29, 0)
	player.facing = CharacterRig.Facing.LEFT
	await punch(trip)
	check(trip.rider_damage == bullet_damage, "Punching just the front of a cycle misses the rider")
	player.global_position = at - Vector2(32, 0)
	player.facing = CharacterRig.Facing.RIGHT
	var wall := StaticBody2D.new()
	var collider := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(3, 24)
	collider.shape = shape
	wall.add_child(collider)
	wall.position = at - Vector2(24, 0)
	game.add_child(wall)
	await punch(trip)
	check(trip.rider_damage == bullet_damage, "A wall blocks a punch aimed at the rider")
	wall.free()
	await punch(trip)
	check(trip.rider_damage > bullet_damage and trip.occupied_by_npc(), "A punch within reach of the saddle wounds the rider")
	if melee:
		for i in 10:
			if trip.claimed:
				break
			await punch(trip)
	else:
		# A short-range shotgun blast resolves all pellets before dismounting once.
		var wound := trip.rider_max_health - trip.rider_damage - 1
		game.traffic.hit_rider(bike, player, wound, true)
		check(trip.occupied_by_npc() and trip.rider_damage == trip.rider_max_health - 1, "Gunfire leaves a rider mounted at one HP")
		game.arsenal.buy_weapon(game.SHOTGUN)
		game._equip(game.SHOTGUN)
		player.global_position = at - Vector2(30, 0)
		fire_at(target)
		game._equip(game.PISTOL)
	check(crowd.active.size() == before + 1 and trip.claimed and not bike.driver_view.visible, "One rider falls and leaves one empty cycle")
	if not trip.claimed:
		return
	var fallen: Shots.Combat = crowd.active.back().actor.get_node("Combat")
	check(fallen.fallen() and fallen._flight_duration > 0 and not bike.condition.wrecked, "The fallen rider separates from a reusable cycle")
	if melee:
		check(fallen.health > 0 and fallen.behavior == Shots.Combat.Behavior.DOWN, "Melee can knock a mounted rider unconscious")
	else:
		check(fallen.behavior == Shots.Combat.Behavior.DEAD, "Lethal gunfire kills the mounted rider")
	var start := fallen.rig.global_position
	for frame in 32:
		await physics_frame
	check(fallen.rig.global_position.distance_to(start) > 10 and fallen.fallen(), "The rider lands away from the seat and stays down")


func check_takeover_injuries(at: Vector2) -> void:
	var trip := traffic_vehicle(at, Bicycle)
	check(trip != null, "Spawn an occupied bike for takeover")
	if not trip:
		return
	var cycle := trip.car
	game.traffic.hit_rider(cycle, game.player, 7, true)
	game.player.global_position = cycle.global_position + cycle.door_offset()
	game._board_vehicle(cycle)
	game.vitals.health = 24
	game.play_player_hit(8)
	check(game.vitals.health == 16 and game._struggle == trip and game._driving and not game._player_fallen(),
			"A surviving player can continue the takeover after a low-health hit")
	game._finish_struggle(true)
	var driver: Shots.Combat = game.get_node("Pedestrians").active.back().actor.get_node("Combat")
	check(driver.health == driver.max_health - 7, "Surviving rider keeps existing wounds when leaving the bike")
	game._leave_vehicle(game.player.global_position)
	game.vitals.restore(100, 0)


func parked_at(block: Node2D, job: Chunks.Installation) -> Node:
	var source := Node.new()
	var pickup := ParkedPickup.instantiate()
	pickup.name = "ParkingBay"
	pickup.set_meta(&"placement_order", 1)
	source.add_child(pickup)
	var placed: Node = game.get_node("SceneryChunks")._mount_item(job, block, pickup)
	source.free()
	return placed


func check_wreck_cleanup(convoy: VehicleChassis, traffic_car: VehicleChassis) -> void:
	var camera := Camera2D.new()
	game.add_child(camera)
	camera.make_current()
	camera.zoom = Vector2.ONE * 0.75
	camera.global_position = convoy.global_position
	camera.force_update_scroll()
	var block := Node2D.new()
	game.add_child(block)
	block.position = convoy.global_position
	var job := Chunks.Installation.new()
	var pickup := parked_at(block, job)
	pickup.get_node("Condition").take_damage(9999)
	check(job.mounted.is_empty() and not parked_at(block, job), "Streaming leaves the live wreck in place without cloning it")
	var traffic_id := traffic_car.get_instance_id()
	var trip: Game.Traffic.Trip = game.traffic.trips[traffic_car]
	trip.stopped = 15
	# Ordinary traffic may recycle earlier. Wrecks use their own visibility checks.
	game.traffic._update_population(Rect2(-100, -100, 200, 200), Rect2(-300,-300,600,600))
	check(not traffic_car.is_queued_for_deletion(), "Traffic eviction respects the wreck timer")
	traffic_car.position = convoy.position
	var timer := convoy.condition.find_children("*", "Timer", false, false)[0] as Timer
	var remaining := timer.time_left
	paused = true
	for i in 4:
		await process_frame
	check(is_equal_approx(timer.time_left, remaining), "Pausing freezes wreck lifetime")
	paused = false
	for i in ceili((convoy.condition.WRECK_MIN_AGE + 2.1) * 60):
		await process_frame
	check(is_instance_valid(convoy) and is_instance_valid(pickup) and is_instance_valid(traffic_car),
			"Looking at wrecks beyond thirty seconds preserves parked, traffic and articulated vehicles")
	if not is_instance_valid(convoy):
		return

	# Put only the rear of the trailer inside the padded edge, with the cab farther out.
	var trailer := convoy.get_node("Trailer/Sprite") as Sprite2D
	var rear := (trailer.get_global_transform_with_canvas() * trailer.get_rect()).position.x
	var edge := root.get_visible_rect().end.x + convoy.condition.WRECK_VIEW_MARGIN
	camera.global_position.x -= (edge - rear - 2.0) / camera.zoom.x
	camera.force_update_scroll()
	for i in 140:
		await process_frame
	check(is_instance_valid(convoy), "The trailer still protects the whole wreck at the edge of the camera")

	var edge_position := camera.global_position
	camera.global_position.y += 2400
	camera.force_update_scroll()
	for i in 61:
		await process_frame
		if convoy.condition._outside_at_last_check:
			break
	camera.global_position = edge_position
	camera.force_update_scroll()
	for i in 130:
		await process_frame
	check(is_instance_valid(convoy), "Looking back before the second offscreen check preserves the trailer")
	camera.global_position.y += 2400
	camera.force_update_scroll()
	for i in 150:
		await process_frame
	check(not is_instance_valid(convoy) and not is_instance_valid(pickup) and not is_instance_id_valid(traffic_id),
			"Offscreen cleanup releases the chassis, its trailer, parked props and traffic vehicles")
	check(not game.traffic.trips.values().has(trip) and not parked_at(block, job), "Cleanup removes the traffic trip and keeps a streamed bay vacant")


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.arsenal.ammo_upgrade_path = ""
	root.add_child(game)
	game.traffic.set_physics_process(false)
	game.get_node("Pedestrians").set_physics_process(false)
	var player := game.player
	player.position = Vector2(-2400, -2400)
	var start := player.to_global(player.aim_center)
	var car := vehicle(Sedan, start + Vector2(90, 10))
	var bike := vehicle(Bicycle, start + Vector2(0, 160))
	var convoy := vehicle(BoatTow, start + Vector2(280, 160))
	await check_special_vehicles(start + Vector2(480, 300))
	var rider := Resident.instantiate() as CharacterRig
	rider.position = player.position + Vector2(163, 0)
	game.get_node("Objects").add_child(rider)
	var npc: Shots.Combat = rider.get_node("Combat")
	game._equip(game.PISTOL)
	await physics_frame
	var target := rider.to_global(rider.aim_center)
	var upper := car.global_position + Vector2(-90, -16)
	var upper_hit := Shots.obstacle(player, upper, Vector2.RIGHT, 155)
	check(upper_hit.get("collider") == car, "Shots can hit the cabin above the wheels")
	fire_at(target)
	var pistol_damage := int(game._pistol.damage)
	check(car.condition.health == car.condition.max_health - 11 and npc.health == npc.max_health, "The sedan takes 11 damage from a stock pistol hit and shields the resident")

	var top := car.drive_speed
	for hit in 8:
		car.condition.take_gunfire(pistol_damage)
	check(car.condition.smoke != null and car.drive_speed < top and car.power < 1.0, "Half health starts steam and cuts propulsion")
	var first := car.condition.smoke.position
	car.heading = 4
	check(car.condition.smoke.position.x < first.x, "The smoke follows the engine through a turn")
	var blasts := [0]
	car.condition.destroyed.connect(func(): blasts[0] += 1)
	for hit in 6:
		car.condition.take_gunfire(pistol_damage)
	check(not car.condition.wrecked and car.can_board(car.global_position + car.door_offset()), "The sedan remains drivable after 15 stock pistol hits")
	car.condition.take_gunfire(pistol_damage)
	check(car.condition.wrecked, "The 16th stock pistol hit wrecks the sedan")
	car.condition.take_damage(9999)
	check(blasts[0] == 1 and car.condition.wrecked and not car.can_board(car.global_position + car.door_offset()), "Critical damage triggers one permanent wreck")
	fire_at(target)
	check(npc.health < npc.max_health, "The very next shot passes the wreck and hits the resident")

	var trailer: Node2D = convoy.get_node("Trailer")
	var behind := trailer.global_position - Vector2(0, 100)
	var trailer_hit := Shots.obstacle(player, behind, Vector2.DOWN, 200)
	check(trailer_hit.get("collider") == convoy, "The trailer belongs to the same vehicle for gunfire")
	convoy.condition.take_damage(convoy.condition.health)
	check(Shots.obstacle(player, behind, Vector2.DOWN, 200).is_empty(), "The wrecked trailer lets shots through")
	convoy.drive(Vector2.RIGHT, game._map_bounds, 1.0/60.0, true)
	check(convoy.velocity.is_zero_approx(), "The articulated drive cannot move a wreck")

	var officer := Game.Traffic.CruiserDriver.OfficerScene.instantiate()
	officer.position = bike.position - Vector2(72, 0)
	game.get_node("Objects").add_child(officer)
	var unit := Wanted.Unit.new()
	unit.officer = officer.get_node("Combat")
	game._board_vehicle(bike, true)
	bike.condition.take_damage(99999)
	bike.condition.take_impact(200)
	var ray_start := bike.global_position - Vector2(55, 0)
	check(Shots.obstacle(player, ray_start, Vector2.RIGHT, 110).is_empty(), "Bullets pass through the cycle's ground footprint")
	check(not bike.condition.wrecked and not bike.condition.smoke, "An occupied bicycle cannot explode or smoke")
	var health := game.vitals.health
	unit.aim_point = bike.position
	unit.shot_in = 0
	game.get_node("Wanted")._aim_and_fire(unit, officer, 1.0 / 60.0)
	check(game.vitals.health == health, "A police shot below the saddle misses the rider")
	var wanted: Wanted = game.get_node("Wanted")
	wanted.phase = Wanted.Phase.PURSUIT
	wanted.level = 1
	wanted.center = officer.position
	wanted._last_known = bike.position
	unit.officer.start_police_duty(player)
	wanted._prepare_loadout(unit, officer)
	var rounds_before := unit.loadout.rounds
	unit.shot_in = 0
	unit.aim_point = bike.driver_aim_point()
	wanted._advance_unit(unit, 1.0 / 60.0)
	check(unit.loadout.rounds == rounds_before - 1 and game.vitals.health == health
			and Shots.obstacle(officer, ray_start, Vector2.RIGHT, 110, [], null, bike).get("collider") == bike,
			"A one-star shot hits the bicycle chassis and spares the rider even when its ray lines up with the saddle")
	officer.position = bike.position - Vector2(33, 0)
	wanted._advance_unit(unit, 1.0 / 60.0)
	var seat_at := bike.position
	bike.position += Vector2(40, 0)
	unit.officer.advance(0.18)
	check(game.vitals.health == health, "A cyclist who moves out of reach during the swing evades the hit")
	unit.officer.advance(0.4)
	bike.position = seat_at
	wanted._advance_unit(unit, 1.0)
	unit.officer.advance(0.18)
	check(game.vitals.health == health - 12 and game._driving, "A nearby officer can punch the mounted player at the saddle")
	unit.officer.advance(0.4)
	officer.position = bike.position - Vector2(72, 0)
	health = game.vitals.health
	wanted.level = 2
	wanted._prepare_loadout(unit, officer)
	bike.velocity = Vector2.RIGHT * 95.0
	unit.aim_point = bike.driver_view.aim_point()
	unit.shot_in = 0
	wanted._advance_unit(unit, 1.0 / 60.0)
	check(game.vitals.health == health - unit.loadout.damage and game._driving, "Police can wound a moving cyclist without destroying the bike")
	wanted._clear()
	game.vitals.health = unit.loadout.damage
	unit.aim_point = bike.driver_view.aim_point()
	unit.shot_in = 0
	game.get_node("Wanted")._aim_and_fire(unit, officer, 1.0 / 60.0)
	check(game.vitals.health == 0 and not game._driving and player.visible and player.ejecting() and not bike.condition.wrecked, "A lethal police shot throws the player from an intact bicycle")
	game._player_bounds = Rect2(-10000, -10000, 20000, 20000)
	for frame in 32:
		await physics_frame
	check(not player.ejecting() and game._player_fallen() and absf(player.body.rotation) > 1, "The dead player remains down after landing")
	# Continue the other ride checks after the global hospital transition.
	for frame in 210:
		if not game._death_pending and game.vitals.health > 0:
			break
		await physics_frame
	check(not game._player_fallen() and player.position.distance_to(Vector2(4533,-1191))<16,
			"The hospital restores the thrown rider after the death sequence")
	await check_traffic_rider(start + Vector2(0, 680), Motorcycle, true)
	await check_traffic_rider(start + Vector2(0, 960), Bicycle, false)
	check_takeover_injuries(start + Vector2(0, 1200))
	check_contested_wreck(start + Vector2(0, 400))
	await check_wreck_cleanup(convoy, game.car)
	game.free()
	if not failed:
		print("Vehicle health checks passed.")
	quit(int(failed))
