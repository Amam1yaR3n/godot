extends Node

const Traffic := preload("res://world/main_island/traffic.gd")
const Combat := preload("res://characters/npc_combat.gd")
const GunContact := preload("res://characters/npc_gun_contact.gd")
const SEARCH_RADIUS := 640.0
const PURSUIT_RADIUS := 720.0
const SIGHT_RADIUS := 200.0
const SEARCH_SECONDS := 24.0
const ESCAPE_SECONDS := 8.0
const KILL_CHAIN_SECONDS := 30.0
const MASS_KILL_COUNT := 5
const MAX_CALL_DELAY := 4.0
const PISTOL_RANGE := 235.0
const PISTOL_DRAW_TIME := 0.5
const PISTOL_INTERVAL := 1.25
enum Phase { CLEAR, SEARCH, PURSUIT }

class Report:
	var delay: float
	var place: Vector2
	var severity: int
	var caller: WeakRef
	var deaths: Dictionary[int, float] = {}

class Unit:
	var trip: Traffic.Trip
	var officer: Combat
	var goal := Vector2.INF
	var patrol_time := 0.0
	var chase_time := 0.0
	var dispatched := false
	var passenger_seat := false
	var ride_check_in := 0.0
	var shot_in := PISTOL_DRAW_TIME
	var aim_point := Vector2.INF

	func body() -> PhysicsBody2D:
		return officer.rig if is_instance_valid(officer) else trip.car

var level := 0
var phase := Phase.CLEAR
var center := Vector2.ZERO
var units: Array[Unit] = []
var reports: Dictionary[int, Report] = {}
var escape_time := 0.0
var _last_known := Vector2.ZERO
var _search_time := 0.0
var _dispatch_in := 0.0
var _on_scene := false
var _check_local_in := 0.0
var _elapsed := 0.0
var _reported_deaths: Dictionary[int, float] = {}

@onready var game := get_parent()
@onready var traffic: Traffic = $"../Traffic"


func _ready() -> void:
	game.crime_committed.connect(_on_crime)


func _suspect() -> PhysicsBody2D:
	return game.car if game._driving else game.player


func _on_crime(severity: int, victims: Array) -> void:
	var suspect := _suspect()
	var deaths: Dictionary[int, float] = {}
	for victim: Combat in victims:
		if victim.behavior == Combat.Behavior.DEAD:
			deaths[victim.get_instance_id()] = _elapsed
	for npc in GunContact.residents(game.player):
		if npc in victims or npc.fallen() or not npc.can_see(suspect, Combat.NOTICE_RADIUS):
			continue
		var id := npc.get_instance_id()
		var report := reports.get(id) as Report
		if not report:
			report = Report.new()
			report.delay = randf_range(2.0, MAX_CALL_DELAY)
			report.caller = weakref(npc)
			reports[id] = report
		report.severity = maxi(report.severity, severity)
		report.place = suspect.global_position
		report.deaths.merge(deaths)


func _reported_severity(report: Report) -> int:
	var rank := report.severity
	if report.deaths.is_empty():
		return rank
	# Keep enough history for witnesses whose calls arrive in a different order.
	for id in _reported_deaths.keys():
		if _elapsed - _reported_deaths[id] > KILL_CHAIN_SECONDS + MAX_CALL_DELAY:
			_reported_deaths.erase(id)
	_reported_deaths.merge(report.deaths)
	var times := _reported_deaths.values()
	times.sort()
	var first := 0
	var reported := -1
	var call_times := report.deaths.values()
	for last in times.size():
		while times[last] - times[first] > KILL_CHAIN_SECONDS:
			first += 1
		if call_times.has(times[last]):
			reported = last
		if reported < first:
			continue
		if last - first + 1 >= MASS_KILL_COUNT:
			return maxi(rank, 4)
		if last > first:
			rank = maxi(rank, 3)
	return rank


func _receive_calls(delta: float) -> void:
	for id: int in reports.keys():
		var report := reports[id]
		var caller := report.caller.get_ref() as Combat
		if caller and caller.fallen():
			reports.erase(id)
			continue
		report.delay -= delta
		if report.delay <= 0:
			# A streamed-out pedestrian can finish the call offscreen.
			reports.erase(id)
			_accept_report(_reported_severity(report), report.place)


func _accept_report(rank: int, place: Vector2) -> void:
	level = clampi(maxi(level, rank), 1, 5)
	if phase != Phase.PURSUIT or escape_time > 0:
		if phase != Phase.CLEAR and center.distance_to(place) > SEARCH_RADIUS:
			_release_units()
		phase = Phase.SEARCH
		escape_time = 0
		center = place
		_search_time = 0.0
		_last_known = place
	_dispatch_in = 0.0


func _physics_process(delta: float) -> void:
	_elapsed += delta
	_receive_calls(delta)
	if phase == Phase.CLEAR:
		return
	var suspect := _suspect()
	_update_roster(delta)
	var nearest: Unit
	var best := INF
	for unit in units:
		var distance := unit.body().global_position.distance_squared_to(suspect.global_position)
		if distance < best:
			best = distance
			nearest = unit
		if phase == Phase.SEARCH and center.distance_to(suspect.global_position) <= SEARCH_RADIUS:
			if distance <= SIGHT_RADIUS * SIGHT_RADIUS and _sees(unit.body(), suspect):
				phase = Phase.PURSUIT
				_last_known = suspect.global_position

	if phase == Phase.PURSUIT:
		if nearest:
			center = nearest.body().global_position
		var inside := nearest != null and best <= PURSUIT_RADIUS * PURSUIT_RADIUS
		if inside:
			_last_known = suspect.global_position
			escape_time = 0.0
		else:
			escape_time += delta
		if escape_time >= ESCAPE_SECONDS:
			_clear()
			return
	else:
		_search_time += delta
		# Allow distant cars time to arrive before starting the local search clock.
		if _search_time >= (SEARCH_SECONDS if _on_scene else 90.0):
			_clear()
			return
	for unit in units:
		_advance_unit(unit, delta)
	game.minimap.set_police_zone(center, PURSUIT_RADIUS if phase == Phase.PURSUIT else SEARCH_RADIUS, phase == Phase.PURSUIT)
	var blink_off := escape_time > 0 and fmod(escape_time, 0.7) < 0.35
	$"../HUD/WantedStars".show_level(0 if blink_off else level)


func _sees(observer: PhysicsBody2D, suspect: PhysicsBody2D) -> bool:
	var sight := PhysicsRayQueryParameters2D.create(observer.global_position, suspect.global_position, 1,
			[observer.get_rid(), suspect.get_rid()])
	sight.hit_from_inside = true
	return observer.get_world_2d().direct_space_state.intersect_ray(sight).is_empty()


func _update_roster(delta: float) -> void:
	for i in range(units.size() - 1, -1, -1):
		var unit := units[i]
		if is_instance_valid(unit.officer):
			if unit.officer.behavior == Combat.Behavior.POLICE_DUTY:
				continue
			(unit.officer.rig as Traffic.CruiserDriver.Officer).holster_pistol()
			unit.officer.end_police_duty()
		elif unit.trip and is_instance_valid(unit.trip.car) and not unit.trip.claimed:
			var cabin := unit.trip.car.driver_view as Traffic.CruiserDriver
			var occupant := cabin.passenger if unit.passenger_seat else cabin.officer
			if occupant:
				continue
		units.remove_at(i)
		var partner := _crewmate(unit)
		if partner:
			if unit.dispatched:
				partner.dispatched = true
			if not unit.passenger_seat:
				_make_driver(partner)
			unit.trip.waiting_for_crew = false
			if not partner.officer and is_instance_valid(unit.trip.car) and not unit.trip.claimed and not unit.trip.contested:
				traffic.assign_response(unit.trip, _last_known)
		elif unit.trip:
			traffic.release_response(unit.trip)
	_check_local_in -= delta
	if _check_local_in <= 0:
		_check_local_in = 0.4
		_recruit_nearby_police()
	_dispatch_in -= delta
	var dispatched := 0
	for unit in units:
		dispatched += int(unit.dispatched)
	if dispatched >= level or _dispatch_in > 0 or escape_time > 0:
		return
	_dispatch_in = 1.25
	var view := get_viewport().get_canvas_transform().affine_inverse() * get_viewport().get_visible_rect()
	var trip := traffic.dispatch_cruiser(_last_known, view)
	if trip:
		_add_cruiser(trip, true)


func _add_cruiser(trip: Traffic.Trip, dispatched: bool) -> void:
	var driver := Unit.new()
	driver.trip = trip
	driver.dispatched = dispatched
	units.append(driver)
	if trip.car.driver_view.passenger:
		var passenger := Unit.new()
		passenger.trip = trip
		passenger.passenger_seat = true
		units.append(passenger)


func _crewmate(unit: Unit) -> Unit:
	if unit.trip:
		for other in units:
			if other != unit and other.trip == unit.trip:
				return other
	return null


func _make_driver(unit: Unit) -> void:
	unit.passenger_seat = false
	if not unit.officer and is_instance_valid(unit.trip.car):
		var cabin := unit.trip.car.driver_view as Traffic.CruiserDriver
		if cabin.passenger and not cabin.officer:
			cabin.seat_officer(cabin.release_officer(true))
			unit.trip.driver_seed = cabin.officer.appearance_seed


func _recruit_nearby_police() -> void:
	var radius := SEARCH_RADIUS if phase == Phase.SEARCH else PURSUIT_RADIUS
	for npc in GunContact.residents(game.player):
		if not npc.rig is Traffic.CruiserDriver.Officer or npc.rig.interacting or npc.rig.ejecting():
			continue
		if npc.fallen() or npc.behavior == Combat.Behavior.STUMBLING or npc.rig.position.distance_to(center) > radius:
			continue
		var unit := Unit.new()
		unit.officer = npc
		npc.start_police_duty(game.player)
		units.append(unit)
	for trip: Traffic.Trip in traffic.trips.values():
		if trip.responding or trip.claimed or trip.contested or trip.car.position.distance_to(center) > radius:
			continue
		if trip.car.driver_view is Traffic.CruiserDriver and trip.car.driver_view.officer:
			traffic.assign_response(trip, _last_known)
			_add_cruiser(trip, false)


func _advance_unit(unit: Unit, delta: float) -> void:
	var position := unit.body().global_position
	var pursuing := phase == Phase.PURSUIT and position.distance_to(center) <= PURSUIT_RADIUS
	var vehicle_chase: bool = phase == Phase.PURSUIT and game._driving
	if not unit.officer:
		var trip := unit.trip
		if trip.contested:
			return
		if phase == Phase.PURSUIT:
			trip.response_target = _last_known
			trip.quarry = _suspect() if escape_time == 0 else null
		if vehicle_chase:
			return
		var arrived := position.distance_to(trip.response_target) < 48.0
		if arrived or trip.stopped > 3.0 or (pursuing and position.distance_to(_last_known) < SIGHT_RADIUS):
			_dismount(unit)
		return
	var officer := unit.officer.rig as Traffic.CruiserDriver.Officer
	var armed := pursuing and level >= 2 and escape_time == 0
	var can_aim := armed and unit.officer.ready_to_engage() and unit.officer.can_see(_suspect(), PISTOL_RANGE)
	if vehicle_chase and game.car.velocity.length() > 55.0:
		can_aim = false
	if not can_aim:
		officer.holster_pistol()
		unit.shot_in = PISTOL_DRAW_TIME
		unit.aim_point = Vector2.INF
	if vehicle_chase and not can_aim and _return_to_cruiser(unit, delta):
		return
	if pursuing:
		unit.chase_time += delta
		var endurance := 5.0 + 4.0 * level
		var fatigue := smoothstep(endurance, endurance + 3.0, unit.chase_time)
		var speed := lerpf(146.0 + 4.0 * level, 69.0 + 3.0 * level, fatigue)
		var target := _suspect() if escape_time == 0 else null
		if can_aim and position.distance_to(_last_known) <= 96:
			officer.advance_walk(0)
		else:
			unit.officer.patrol_step(_last_known, speed, delta, target != null and not armed, target, true)
		if can_aim:
			_aim_and_fire(unit, officer, delta)
	else:
		unit.patrol_time -= delta
		if unit.goal == Vector2.INF:
			unit.goal = _last_known
			unit.patrol_time = 6.0
		elif position.distance_to(unit.goal) < 12 or unit.patrol_time <= 0:
			var base := center if phase == Phase.SEARCH else _last_known
			unit.goal = base + Vector2.from_angle(randf() * TAU) * randf_range(45, SEARCH_RADIUS * 0.65)
			unit.goal = unit.goal.clamp(game._player_bounds.position, game._player_bounds.end)
			unit.patrol_time = randf_range(4.0, 7.0)
		unit.officer.patrol_step(unit.goal, 92.0, delta, false)


func _aim_and_fire(unit: Unit, officer: Traffic.CruiserDriver.Officer, delta: float) -> void:
	var player: CharacterRig = game.player
	# Commit to the aim shortly before firing so a moving player can dodge.
	if unit.shot_in > 0.18 or not unit.aim_point.is_finite():
		unit.aim_point = game.car.global_position if game._driving else player.to_global(player.aim_center)
	var muzzle := officer.aim_pistol(unit.aim_point)
	unit.shot_in -= delta
	if unit.shot_in > 0:
		return
	unit.shot_in = PISTOL_INTERVAL
	var chest := officer.to_global(officer.aim_center)
	var forward := chest.direction_to(unit.aim_point)
	var ray := muzzle.direction_to(unit.aim_point)
	if ray.dot(forward) <= 0:
		ray = forward
	var reach := maxf(0.0, (muzzle - chest).dot(ray))
	var start := muzzle - ray * reach
	var limit := GunContact.clear_length(officer, start, ray, PISTOL_RANGE + reach)
	var contact := INF if game._driving else GunContact.rig_contact(player, start, ray, limit)
	var nearby := GunContact.residents(officer)
	nearby.erase(unit.officer)
	if GunContact.trace(nearby, start, ray, minf(contact, limit)).npc:
		return
	officer.fire_pistol()
	game.gunshot_fired.emit(officer.global_position)
	for witness in nearby:
		if witness.rig.global_position.distance_to(officer.global_position) <= Combat.SHOT_RADIUS:
			witness.hear_shot(officer)
	var distance := minf(contact, limit) - reach
	if distance > 0:
		game._add_streak(muzzle, ray, distance)
	if is_finite(contact):
		if game._seated:
			game._stand_up()
		game.play_player_hit()


func _return_to_cruiser(unit: Unit, delta: float) -> bool:
	var officer := unit.officer.rig as Traffic.CruiserDriver.Officer
	var view := get_viewport().get_canvas_transform().affine_inverse() * get_viewport().get_visible_rect()
	var trip := unit.trip
	if trip and trip.contested:
		return true
	if trip and (not is_instance_valid(trip.car) or (game._driving and game.car == trip.car)):
		if not _crewmate(unit):
			traffic.release_response(trip)
		unit.trip = null
		unit.passenger_seat = false
		trip = null
	if not trip:
		unit.ride_check_in -= delta
		if unit.ride_check_in > 0:
			return false
		unit.ride_check_in = 0.6
		trip = traffic.reserve_cruiser(officer.global_position, view)
		unit.trip = trip
		if not trip:
			return false
	var car := trip.car
	var bounds := officer.body.global_transform * officer.body.get_rect()
	for hand in officer.hands:
		bounds = bounds.merge(hand.global_transform * hand.get_rect())
	if view.intersects(bounds) and not (car.can_board(officer.global_position) and _sees(officer, car)):
		var door := car.exit_position(officer, game._player_bounds, car.global_position.direction_to(officer.global_position))
		if not door.is_finite():
			door = car.to_global(car.door_offset())
		unit.officer.patrol_step(door, 150, delta, false, car, true)
		return true
	unit.officer.end_police_duty(true)
	game.get_node("Pedestrians").board_officer(officer)
	car.driver_view.seat_officer(officer, unit.passenger_seat)
	if not unit.passenger_seat:
		trip.driver_seed = officer.appearance_seed
	trip.claimed = false
	unit.officer = null
	var partner := _crewmate(unit)
	trip.waiting_for_crew = partner != null and partner.officer != null
	traffic.assign_response(trip, _last_known)
	car.show_driver(true)
	return true


func _dismount(unit: Unit) -> void:
	var trip := unit.trip
	var car := trip.car
	var side: Vector2 = car.door_offsets[car.heading]
	var exit := car.exit_position(game.player, game._player_bounds, -side if unit.passenger_seat else side)
	if not exit.is_finite():
		return
	var partner := _crewmate(unit)
	if partner and partner.officer and partner.body().position.distance_to(exit) < 12.0:
		return
	car.park()
	var driver := car.driver_view as Traffic.CruiserDriver
	var officer := driver.release_officer(unit.passenger_seat)
	var occupied := driver.officer != null or driver.passenger != null
	car.emergency_response = false
	car.show_driver(occupied)
	trip.claimed = not occupied
	trip.waiting_for_crew = occupied
	trip.road_speed = 0.0
	game.get_node("Pedestrians").disembark_driver(exit, car, officer.appearance_seed, {}, officer)
	unit.officer = officer.get_node("Combat")
	unit.officer.start_police_duty(game.player)
	if not _on_scene:
		_on_scene = true
		_search_time = 0


func _release_units() -> void:
	for unit in units:
		if is_instance_valid(unit.officer):
			(unit.officer.rig as Traffic.CruiserDriver.Officer).holster_pistol()
			unit.officer.end_police_duty()
		if unit.trip:
			if not unit.officer and unit.passenger_seat:
				_make_driver(unit)
			traffic.release_response(unit.trip)
	units.clear()
	_on_scene = false


func _clear() -> void:
	_release_units()
	level = 0
	phase = Phase.CLEAR
	escape_time = 0.0
	game.minimap.set_police_zone(Vector2.ZERO, 0.0, false)
	$"../HUD/WantedStars".show_level(0)
