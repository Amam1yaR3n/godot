extends Node

const JewelryRoom := preload("res://buildings/jewelry/jewelry_interior.gd")

const Traffic := preload("res://world/main_island/traffic.gd")
const Combat := preload("res://characters/npc_combat.gd")
const GunContact := preload("res://characters/npc_gun_contact.gd")
const Map := preload("res://ui/minimap/minimap.gd")
const Crowd := preload("res://world/main_island/pedestrians.gd")
const BASE_PATROL_RADIUS := 1600.0
const PATROL_RADIUS_PER_STAR := 240.0
const BEAT_LENGTH := 360.0
const SEARCH_RADIUS := 960.0
const PURSUIT_RADIUS := 1080.0
const SIGHT_RADIUS := 200.0
const SEARCH_SECONDS := 24.0
const ESCAPE_SECONDS := 12.0
const MAX_LEVEL := 6
const INCIDENT_WINDOW := 30.0
const FOUR_STAR_INCIDENTS := 5
const FIVE_STAR_INCIDENTS := 8
const SIX_STAR_INCIDENTS := 12
const Charge := preload("res://characters/items/explosives/charge.gd")
const MAJOR_ROBBERY := "重大抢劫案"
const CAMERA_ALARM_WINDOW := 3.0
const DELAYED_ROBBERY_REPORT := 10.0
const MIN_CRIME_DELAY := 2.0
const MAX_CRIME_DELAY := 4.0
const DISPATCH_DELAY := 3.0
const REINFORCEMENT_INTERVAL := 2.75
const Weapons := preload("res://characters/police/police_weapons.gd")
enum Phase { CLEAR, SEARCH, PURSUIT, PATROL }

class Crime:
	var delay: float
	var place: Vector2
	var severity: int
	var sequence: int
	var offense := ""
	var is_shop_report := false


class Unit extends "res://characters/police/officer_firearm.gd":
	var trip: Traffic.Trip
	var officer: Combat
	var goal := Vector2.INF
	var patrol_time := 0.0
	var other_end := Vector2.INF
	var chase_time := 0.0
	var dispatched := false
	var passenger_seat := false
	var ride_check_in := 0.0

	func body() -> PhysicsBody2D:
		return officer.rig if is_instance_valid(officer) else trip.car

var level := 0
var shop_report := Vector2.INF
var shop_offense := ""
var _inside_unit: Unit
var _responding_bodies: Dictionary[PhysicsBody2D, int] = {}
var _outside_parent: Node
var _outside_layer := 0
var _outside_mask := 0
var _outside_z := 0
var _search_stop := 0
var _inside_seen := Vector2.INF
var _inside_visible := false
var _sight_in := 0.0
var phase := Phase.CLEAR
var center := Vector2.ZERO
var units: Array[Unit] = []
var pending_crimes: Array[Crime] = []
var escape_time := 0.0
var _report_origin := Vector2.ZERO
var _escaped_level := 0
var _patrol_radius := 0.0
var _road_stations := []
var _foot_stations := []
var _last_known := Vector2.ZERO
var _search_time := 0.0
var _dispatch_in := 0.0
var _on_scene := false
var _new_search_zone := false
var _check_local_in := 0.0
var _elapsed := 0.0
var _crime_sequence := 0
var _latest_alert_sequence := 0
var _recent_incidents: Dictionary[int, float] = {}

@onready var crowd: Crowd = $"../Pedestrians"
@onready var game := get_parent()
@onready var traffic: Traffic = $"../Traffic"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	add_to_group(&"wanted_reports")
	game.crime_committed.connect(_on_crime)


func _suspect() -> PhysicsBody2D:
	return game.car if game._driving else game.player


func report_player_explosion(wreck: Node2D) -> void:
	_on_crime(2, [wreck], "炸毁车辆")


func _on_crime(severity: int, victims: Array, offense: String) -> void:
	_queue_report(_suspect().global_position, _incident_severity(severity, victims), offense,
			randf_range(MIN_CRIME_DELAY, MAX_CRIME_DELAY), false)


func report_shop_robbery(place: Vector2, camera_broken: bool) -> int:
	return _queue_report(place, 2, "抢劫", 8.0 if camera_broken else 3.0, true)


func report_major_robbery(place: Vector2, cameras_disabled: bool) -> int:
	return _queue_report(place, JewelryRoom.ROBBERY_STARS, MAJOR_ROBBERY, DELAYED_ROBBERY_REPORT if cameras_disabled else CAMERA_ALARM_WINDOW, true)


func pending_shop_report(sequence: int) -> Crime:
	for crime in pending_crimes:
		if crime.sequence == sequence:
			return crime
	return null


func delay_major_robbery(sequence: int) -> void:
	var crime := pending_shop_report(sequence)
	if crime and crime.offense == MAJOR_ROBBERY:
		crime.delay += DELAYED_ROBBERY_REPORT - CAMERA_ALARM_WINDOW


func _queue_report(place: Vector2, rank: int, offense: String, delay: float, is_shop_report: bool) -> int:
	var crime := Crime.new()
	_crime_sequence += 1
	crime.sequence = _crime_sequence
	crime.place = place
	crime.severity = rank
	crime.offense = offense
	crime.is_shop_report = is_shop_report
	crime.delay = delay
	pending_crimes.append(crime)
	return crime.sequence


func upgrade_shop_murder(sequence: int, place: Vector2, victim: Combat) -> void:
	var rank := _incident_severity(3, [victim])
	for crime in pending_crimes:
		if crime.sequence == sequence:
			crime.severity = maxi(crime.severity, rank)
			crime.offense = "杀人抢劫"
			return
	# The robbery was already reported. Upgrade it without resetting the search.
	if level == 0:
		_accept_report(rank, place)
	else:
		level = maxi(level, rank)
	shop_offense = "杀人抢劫"
	$"../HUD/WantedStars".show_level(level)
	$"../HUD/WantedStars".announce_offense(shop_offense)


func _incident_severity(rank: int, victims: Array) -> int:
	var serious_incident := false
	for victim in victims:
		if (victim is Combat and victim.behavior == Combat.Behavior.DEAD) or victim is Charge or victim.is_in_group(&"vehicle_wrecks"):
			_recent_incidents.get_or_add(victim.get_instance_id(), _elapsed)
			serious_incident = true
	if not serious_incident:
		return rank
	# Count by offense time so independent alert delays cannot change a crime's rank.
	for id in _recent_incidents.keys():
		if _elapsed - _recent_incidents[id] > INCIDENT_WINDOW:
			_recent_incidents.erase(id)
	var count := _recent_incidents.size()
	if count >= SIX_STAR_INCIDENTS:
		return MAX_LEVEL
	if count >= FIVE_STAR_INCIDENTS:
		return maxi(rank, 5)
	if count >= FOUR_STAR_INCIDENTS:
		return maxi(rank, 4)
	if count >= 2:
		return maxi(rank, 3)
	return rank


func _advance_crimes(delta: float) -> void:
	var i := 0
	while i < pending_crimes.size():
		var crime := pending_crimes[i]
		crime.delay -= delta
		if crime.delay > 0:
			i += 1
			continue
		pending_crimes.remove_at(i)
		if level > 0 and crime.sequence < _latest_alert_sequence:
			# An older offense can raise the stars after a newer location is known.
			if crime.severity <= level:
				continue
			level = clampi(crime.severity, 1, MAX_LEVEL)
		else:
			_latest_alert_sequence = crime.sequence
			_accept_report(crime.severity, crime.place)
			if crime.is_shop_report:
				shop_report = crime.place
				shop_offense = crime.offense
				_check_local_in = 0.0
				if phase == Phase.SEARCH:
					center = crime.place
					_report_origin = crime.place
					_last_known = crime.place
					_new_search_zone = true
		$"../HUD/WantedStars".announce_offense(crime.offense)


func _accept_report(rank: int, place: Vector2) -> void:
	if phase == Phase.PATROL:
		_clear()
	if phase == Phase.CLEAR:
		_report_origin = place
	level = clampi(maxi(level, rank), 1, MAX_LEVEL)
	if phase != Phase.PURSUIT or escape_time > 0:
		if phase == Phase.CLEAR or center.distance_to(place) > SEARCH_RADIUS:
			_release_units()
			_new_search_zone = true
			_dispatch_in = DISPATCH_DELAY
			_check_local_in = DISPATCH_DELAY
		if phase != Phase.SEARCH or _new_search_zone:
			escape_time = 0.0
		phase = Phase.SEARCH
		center = place
		_search_time = 0.0
		_last_known = place


func _physics_process(delta: float) -> void:
	game.advance_shop_recovery(delta)
	_elapsed += delta
	_advance_crimes(delta)
	if phase == Phase.CLEAR:
		return
	if game._shop:
		if game._shop is JewelryRoom or (shop_report.is_finite() and game._shop_door.global_position == shop_report):
			_advance_shop_search(delta)
		elif shop_report.is_finite() and game._shop_door.global_position.distance_to(center) > SEARCH_RADIUS:
			escape_time += delta
			if escape_time >= ESCAPE_SECONDS:
				if phase == Phase.PURSUIT:
					_begin_patrol()
				else:
					_clear()
			else:
				$"../HUD/WantedStars".show_level(level, fmod(escape_time, 0.7) < 0.35)
		else:
			$"../HUD/WantedStars".show_level(level)
		return
	_update_roster(delta)
	if phase == Phase.PATROL and not _advance_patrol(delta):
		return
	var suspect := _suspect()
	var nearest: Unit
	var best := INF
	var inside := center.distance_squared_to(suspect.global_position) <= SEARCH_RADIUS * SEARCH_RADIUS
	for unit in units:
		var distance := unit.body().global_position.distance_squared_to(suspect.global_position)
		if distance < best:
			best = distance
			nearest = unit
		if phase == Phase.SEARCH and inside:
			if distance <= SIGHT_RADIUS * SIGHT_RADIUS and _sees(unit.body(), suspect):
				phase = Phase.PURSUIT
				_last_known = suspect.global_position

	if phase == Phase.PURSUIT:
		if nearest:
			center = nearest.body().global_position
		inside = nearest != null and best <= PURSUIT_RADIUS * PURSUIT_RADIUS
		if inside:
			_last_known = suspect.global_position
	elif inside:
		_search_time += delta
		# Allow distant cars time to arrive before starting the local search clock.
		if _search_time >= (SEARCH_SECONDS if _on_scene else 90.0):
			_clear()
			return
	escape_time = 0.0 if inside else escape_time + delta
	if escape_time >= ESCAPE_SECONDS:
		if phase == Phase.PURSUIT:
			_begin_patrol()
		else:
			_clear()
		return
	for unit in units:
		_advance_unit(unit, delta)
	var pursuit := phase == Phase.PURSUIT
	game.minimap.set_police_zone(center, PURSUIT_RADIUS if pursuit else SEARCH_RADIUS, Map.Zone.PURSUIT if pursuit else Map.Zone.SEARCH, _new_search_zone)
	_new_search_zone = false
	var blink_off := escape_time > 0 and fmod(escape_time, 0.7) < 0.35
	$"../HUD/WantedStars".show_level(level, blink_off)


func _begin_patrol() -> void:
	shop_report = Vector2.INF
	shop_offense = ""
	_escaped_level = level
	_patrol_radius = BASE_PATROL_RADIUS + (level - 1) * PATROL_RADIUS_PER_STAR
	_release_units()
	level = 0
	phase = Phase.PATROL
	center = _report_origin
	escape_time = 0.0
	_dispatch_in = 0.0
	_new_search_zone = false
	_road_stations = traffic.patrol_stations(center, _patrol_radius)
	var bounds := Rect2(center - Vector2.ONE * _patrol_radius, Vector2.ONE * _patrol_radius * 2)
	_foot_stations = crowd._nearby_stations(bounds).filter(func(station: Array):
		return center.distance_squared_to(station[2]) < _patrol_radius ** 2)
	game.minimap.set_police_zone(center, _patrol_radius, Map.Zone.PATROL, true)
	$"../HUD/WantedStars".show_level(0)


func _advance_patrol(delta: float) -> bool:
	_dispatch_in -= delta
	if _dispatch_in <= 0.0:
		_dispatch_in = 0.5
		var walkers := 0
		var cruisers := 0
		for unit in units:
			if unit.officer:
				walkers += 1
			elif not unit.passenger_seat:
				cruisers += 1
		var needs_car := cruisers < ceili(_escaped_level / 2.0)
		var needs_walker := walkers < _escaped_level + 1
		if needs_car or needs_walker:
			var view := get_viewport().get_canvas_transform().affine_inverse() * get_viewport().get_visible_rect()
			if needs_car:
				_spawn_patrol(true, view)
			if needs_walker:
				_spawn_patrol(false, view)
	var suspect := _suspect()
	for unit in units:
		if unit.passenger_seat or (unit.trip and unit.trip.contested):
			continue
		var body := unit.body()
		var seen := suspect
		if not _patrol_sees(body, seen):
			seen = null
			if not game._driving and is_instance_valid(game.car) and not game.car.condition.wrecked and _patrol_sees(body, game.car):
				seen = game.car
		if seen:
			phase = Phase.PURSUIT
			level = _escaped_level
			_last_known = seen.global_position
			center = body.global_position
			_check_local_in = 0.0
			_dispatch_in = REINFORCEMENT_INTERVAL
			_road_stations.clear()
			_foot_stations.clear()
			for patroller in units:
				patroller.goal = Vector2.INF
				if patroller.trip and not patroller.passenger_seat:
					traffic.assign_response(patroller.trip, _last_known)
			return true
		unit.patrol_time -= delta
		if body.global_position.distance_squared_to(unit.goal) < 20.0 ** 2 or unit.patrol_time <= 0.0:
			var previous := unit.goal
			unit.goal = unit.other_end
			unit.other_end = previous
			unit.patrol_time = 16.0
		if unit.officer:
			# The beat repeats indefinitely. Its starting post is enough for the return trip.
			unit.officer.patrol_step(unit.goal, 45.0, delta, false, null, false, false)
		else:
			unit.trip.response_target = unit.goal
	return false


func _patrol_sees(observer: PhysicsBody2D, target: PhysicsBody2D) -> bool:
	return (is_instance_valid(target) and target.is_visible_in_tree()
			and target.get_world_2d() == observer.get_world_2d()
			and observer.global_position.distance_squared_to(target.global_position) <= SIGHT_RADIUS ** 2
			and _sees(observer, target))


func _spawn_patrol(driving: bool, view: Rect2) -> void:
	var stations := _road_stations if driving else _foot_stations
	for attempt in 8:
		var station: Array = stations.pick_random() if not stations.is_empty() else _open_ground_beat(driving)
		var start: Vector2 = station[2]
		if view.grow(80.0).has_point(start):
			continue
		var length := minf(BEAT_LENGTH, _patrol_radius - center.distance_to(start) - 40.0)
		var at: float = station[1]
		var end_at := at + length if station[0].length - at > at else at - length
		end_at = clampf(end_at, 0.0, station[0].length)
		if length < 80.0 or absf(end_at - at) < 80.0:
			continue
		var unit: Unit
		if driving:
			var trip := traffic._spawn(station, true, false, view, Traffic.Cruiser, true)
			if not trip:
				continue
			unit = _add_cruiser(trip, true)
			unit.goal = trip.lane.path.sample_baked(end_at)
			traffic.assign_response(trip, unit.goal, true)
		else:
			if not crowd._clear(start) or not crowd._spaced(start):
				continue
			unit = Unit.new()
			unit.officer = crowd.spawn_patrol_officer(station)
			unit.officer.start_police_duty(game.player)
			unit.goal = station[0].sample(end_at)
			units.append(unit)
		unit.other_end = start
		unit.patrol_time = 16.0
		return


# A report in open country can have no mapped road or sidewalk within its radius.
func _open_ground_beat(driving: bool) -> Array:
	var bounds: Rect2 = game._map_bounds.grow(-80)
	var axis := Vector2.from_angle(randf() * TAU)
	var start := (center + axis * (_patrol_radius * randf_range(0.15, 0.72))).clamp(bounds.position, bounds.end)
	var finish := (start + axis.orthogonal() * BEAT_LENGTH).clamp(bounds.position, bounds.end)
	if driving:
		var lane := Traffic.Lane.new()
		lane.path.add_point(start)
		lane.path.add_point(finish)
		lane.length = lane.path.get_baked_length()
		lane.junction = finish
		return [lane, 0.0, start]
	var route := Crowd.Walkway.new()
	route.points = PackedVector2Array([start, finish])
	route.length = start.distance_to(finish)
	route.distances = PackedFloat64Array([0.0, route.length])
	return [route, 0.0, start]


func _sees(observer: PhysicsBody2D, suspect: PhysicsBody2D) -> bool:
	return Combat.sight_clear(observer, suspect)


func _update_roster(delta: float) -> void:
	for i in range(units.size() - 1, -1, -1):
		var unit := units[i]
		if is_instance_valid(unit.officer):
			if unit.officer.behavior == Combat.Behavior.POLICE_DUTY:
				continue
			(unit.officer.rig as Traffic.CruiserDriver.Officer).holster_weapon()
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
				if phase == Phase.PATROL:
					if not unit.passenger_seat:
						partner.goal = unit.goal
						partner.other_end = unit.other_end
				else:
					traffic.assign_response(unit.trip, _last_known)
		elif unit.trip:
			traffic.release_response(unit.trip)
	if phase == Phase.PATROL:
		return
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
	_dispatch_in = REINFORCEMENT_INTERVAL
	var view := get_viewport().get_canvas_transform().affine_inverse() * get_viewport().get_visible_rect()
	var trip := traffic.dispatch_cruiser(_last_known, view)
	if trip:
		_add_cruiser(trip, true)


func _add_cruiser(trip: Traffic.Trip, dispatched: bool) -> Unit:
	var driver := Unit.new()
	driver.trip = trip
	driver.dispatched = dispatched
	units.append(driver)
	if trip.car.driver_view.passenger:
		var passenger := Unit.new()
		passenger.trip = trip
		passenger.passenger_seat = true
		units.append(passenger)
	return driver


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
	var candidates: Array[Combat] = []
	if game._shop:
		for node in get_tree().get_nodes_in_group(&"npc_combat"):
			var npc := node as Combat
			if npc and npc.rig is Traffic.CruiserDriver.Officer and npc.rig.visible and npc.rig.get_parent() == game.get_node("Objects"):
				candidates.append(npc)
	else:
		candidates = GunContact.residents(game.player)
	for npc in candidates:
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
		if not unit.passenger_seat:
			if phase == Phase.PURSUIT:
				traffic.update_pursuit(trip, _suspect() if escape_time == 0 else null, _last_known, delta)
			elif trip.quarry:
				traffic.update_pursuit(trip, null, _last_known, delta)
		if vehicle_chase:
			if unit.passenger_seat:
				_passenger_fire(unit, delta)
			return
		var arrived := position.distance_to(trip.response_target) < 48.0
		if arrived or trip.stopped > 3.0 or (pursuing and position.distance_to(_last_known) < SIGHT_RADIUS):
			_dismount(unit)
		return
	var officer := unit.officer.rig as Traffic.CruiserDriver.Officer
	var armed := pursuing and level >= 2 and escape_time == 0
	var aim_at := Vector2.INF
	var fire_range := 0.0
	if armed and unit.officer.ready_to_engage():
		_prepare_loadout(unit, officer)
		var chest := officer.to_global(officer.aim_center)
		var target := _fire_target()
		fire_range = _police_range(unit.loadout.gun, target, chest)
		var hold_range := fire_range
		if officer.weapon and officer.weapon.visible:
			hold_range += Weapons.HOLSTER_MARGIN
		aim_at = _visible_fire_target(officer, chest, target, hold_range)
	var can_aim := aim_at.is_finite()
	if not can_aim:
		unit.lower_weapon(officer)
	if vehicle_chase and not can_aim:
		var rider_nearby: bool = (pursuing and not armed and escape_time == 0 and game.player.exposed_mount != null
				and position.distance_squared_to(game.car.rider_ground_position()) <= Combat.Contact.MAX_REACH ** 2)
		if not rider_nearby and not officer.is_in_group(&"security_guards") and _return_to_cruiser(unit, delta):
			return
	if pursuing:
		unit.chase_time += delta
		var endurance := 5.0 + 4.0 * level
		var fatigue := smoothstep(endurance, endurance + 3.0, unit.chase_time)
		var speed := lerpf(117.0 + 3.0 * level, 55.0 + 2.5 * level, fatigue)
		var target := _suspect() if escape_time == 0 else null
		if can_aim and officer.to_global(officer.aim_center).distance_squared_to(aim_at) <= 96.0 ** 2:
			officer.advance_walk(0)
		else:
			unit.officer.patrol_step(_last_known, speed, delta, target != null and not armed, target, true)
		if can_aim:
			_aim_and_fire(unit, officer, delta, aim_at, fire_range)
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
		unit.officer.patrol_step(unit.goal, 74.0, delta, false)


func _prepare_loadout(unit: Unit, officer: Traffic.CruiserDriver.Officer) -> void:
	unit.issue(officer, level, unit.officer != null)


func _passenger_fire(unit: Unit, delta: float) -> void:
	var car := unit.trip.car
	var cabin := car.driver_view as Traffic.CruiserDriver
	if level < 2 or escape_time > 0 or not cabin.officer or not cabin.passenger:
		unit.shot_in = Weapons.DRAW_TIME
		return
	_prepare_loadout(unit, cabin.passenger)
	var muzzle := cabin.passenger_window(car)
	var target := _fire_target()
	var reach := _police_range(unit.loadout.gun, target, muzzle)
	# Cull distant cars before tracing the first visible surface of a long vehicle.
	var suspect: VehicleChassis = game.car
	var margin := suspect.body_extents[suspect.heading].length()
	if muzzle.distance_squared_to(target) > (reach + margin) ** 2:
		unit.shot_in = Weapons.DRAW_TIME
		return
	unit.shot_in -= delta
	if unit.shot_in > 0:
		return
	target = _visible_fire_target(car, muzzle, target, reach)
	if not target.is_finite():
		unit.shot_in = Weapons.DRAW_TIME
		return
	unit.shot_in = unit.loadout.interval
	var ray := muzzle.direction_to(target).rotated(randf_range(-unit.loadout.spread, unit.loadout.spread))
	_resolve_shot(unit, car, muzzle, muzzle, ray, reach)


func _fire_target() -> Vector2:
	if game._driving:
		var vehicle: VehicleChassis = game.car
		return vehicle.driver_aim_point() if vehicle.has_targetable_driver() else vehicle.global_position
	return game.player.body.to_global(game.player.aim_center)


func _police_range(gun: Texture2D, target: Vector2, chest: Vector2) -> float:
	# View-dependent guns use the player's end of the encounter, even for an offscreen officer.
	var direction := target.direction_to(chest)
	if direction.is_zero_approx():
		direction = Vector2.RIGHT
	return game.firearm_range(gun, target, direction) * Weapons.RANGE_FACTOR


func _visible_fire_target(shooter: PhysicsBody2D, chest: Vector2, target: Vector2, hold_range: float) -> Vector2:
	var vehicle: VehicleChassis = game.car if game._driving else null
	var body_target := vehicle != null and not vehicle.has_targetable_driver()
	var distance := chest.distance_to(target)
	if not body_target and distance > hold_range:
		return Vector2.INF
	var seats: Array[VehicleChassis] = []
	if vehicle and not body_target:
		seats.append(vehicle)
	var wall := GunContact.obstacle(shooter, chest, chest.direction_to(target), minf(hold_range, distance), seats)
	if not wall.is_empty():
		# A long vehicle can present a hittable surface before its center enters range.
		if body_target and wall.collider == vehicle:
			return wall.position
		return Vector2.INF
	return target if distance <= hold_range else Vector2.INF


func _aim_and_fire(unit: Unit, officer: Traffic.CruiserDriver.Officer, delta: float,
		actual_target := Vector2.INF, fire_range := -1.0) -> void:
	var chest := officer.to_global(officer.aim_center)
	if not actual_target.is_finite():
		actual_target = _fire_target()
	if fire_range < 0:
		fire_range = _police_range(unit.loadout.gun, actual_target, chest)
	unit.aim_and_fire(officer, delta, actual_target, fire_range, _resolve_shot)


func _resolve_shot(unit: Unit, shooter: PhysicsBody2D, chest: Vector2, muzzle: Vector2,
		center_ray: Vector2, fire_range: float) -> void:
	var player: CharacterRig = game.player
	var vehicle: VehicleChassis = game.car if game._driving else null
	var aim_at_driver := vehicle != null and vehicle.has_targetable_driver()
	var occupied := traffic.vehicles_with_targetable_drivers()
	if shooter is VehicleChassis:
		occupied.erase(shooter)
	if aim_at_driver:
		occupied.append(vehicle)
	var nearby := GunContact.residents(shooter)
	nearby.erase(unit.officer)
	var player_damage := 0
	var vehicle_damage: Dictionary[GunContact.VehicleCondition, int] = {}
	var angles: Array = game.PELLET_ANGLES if unit.loadout.gun == game.SHOTGUN else [0.0]
	var streaks := PackedVector2Array()
	var damage := unit.loadout.damage
	for angle: float in angles:
		var ray := center_ray.rotated(angle)
		var reach := maxf(0.0, (muzzle - chest).dot(ray))
		var start := muzzle - ray * reach
		# Clip each muzzle ray to the same chest-centered radius used for opening fire.
		var limit := sqrt(maxf(0.0, fire_range * fire_range - chest.distance_squared_to(start)))
		var wall := GunContact.obstacle(shooter, start, ray, limit, occupied)
		if not wall.is_empty():
			limit = start.distance_to(wall.position)
		var contact := INF
		if aim_at_driver:
			contact = GunContact.driver_contact(vehicle, start, ray, limit)
		elif not vehicle:
			contact = GunContact.rig_contact(player, start, ray, limit)
		var bystander := GunContact.trace(nearby, start, ray, minf(contact, limit), occupied)
		if bystander.npc or (bystander.rider and bystander.rider != vehicle):
			return
		streaks.append(ray * maxf(0.0, minf(contact, limit) - reach))
		if is_finite(contact):
			player_damage += damage
		elif not wall.is_empty():
			var struck := wall.collider.get_node_or_null("Condition") as GunContact.VehicleCondition
			if struck:
				vehicle_damage[struck] = vehicle_damage.get(struck, 0) + damage
	var officer := shooter as Traffic.CruiserDriver.Officer
	var origin := shooter.global_position if officer else muzzle
	if officer:
		officer.fire_weapon()
	else:
		(unit.trip.car.driver_view as Traffic.CruiserDriver).play_passenger_shot(unit.loadout, muzzle)
	game.gunshot_fired.emit(origin)
	for witness in nearby:
		if witness.rig.global_position.distance_to(origin) <= Combat.SHOT_RADIUS:
			witness.hear_shot(officer, origin)
	for streak in streaks:
		if not streak.is_zero_approx():
			game._add_streak(muzzle, streak.normalized(), streak.length())
	if player_damage > 0:
		if game._seated:
			game._stand_up()
		game.play_player_hit(player_damage, unit.loadout.gun)
	for struck in vehicle_damage:
		struck.take_damage(vehicle_damage[struck])


func _return_to_cruiser(unit: Unit, delta: float) -> bool:
	var officer := unit.officer.rig as Traffic.CruiserDriver.Officer
	var view := get_viewport().get_canvas_transform().affine_inverse() * get_viewport().get_visible_rect()
	var trip := unit.trip
	if trip and trip.contested:
		return true
	if trip and (not is_instance_valid(trip.car) or trip.car.condition.wrecked or (game._driving and game.car == trip.car)):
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
		unit.officer.patrol_step(door, 120.0, delta, false, car, true)
		return true
	unit.officer.end_police_duty(true)
	game.get_node("Pedestrians").board_officer(officer)
	car.driver_view.seat_officer(officer, unit.passenger_seat)
	if not unit.passenger_seat:
		trip.driver_seed = officer.appearance_seed
	trip.claimed = false
	unit.officer = null
	unit.aim_point = Vector2.INF
	unit.shot_in = Weapons.DRAW_TIME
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
	if game._shop:
		officer.disable_mode = CollisionObject2D.DISABLE_MODE_KEEP_ACTIVE
	var occupied := driver.officer != null or driver.passenger != null
	car.emergency_response = false
	car.show_driver(occupied)
	trip.claimed = not occupied
	trip.waiting_for_crew = occupied
	trip.road_speed = 0.0
	game.get_node("Pedestrians").disembark_driver(exit, car, officer.appearance_seed, {}, officer)
	unit.officer = officer.get_node("Combat")
	unit.shot_in = Weapons.DRAW_TIME
	unit.officer.start_police_duty(game.player)
	if not _on_scene:
		_on_scene = true
		_search_time = 0


func _release_units() -> void:
	for unit in units:
		if is_instance_valid(unit.officer):
			(unit.officer.rig as Traffic.CruiserDriver.Officer).holster_weapon()
			unit.officer.end_police_duty()
		if unit.trip:
			if not unit.officer and unit.passenger_seat:
				_make_driver(unit)
			traffic.release_response(unit.trip)
	units.clear()
	_on_scene = false


func _clear() -> void:
	shop_report = Vector2.INF
	shop_offense = ""
	_release_units()
	_escaped_level = 0
	_road_stations.clear()
	_foot_stations.clear()
	level = 0
	phase = Phase.CLEAR
	escape_time = 0.0
	game.minimap.set_police_zone(Vector2.ZERO, 0.0, Map.Zone.SEARCH)
	$"../HUD/WantedStars".show_level(0)

# The player's street rig stays at the threshold during a visit. Only the units
# responding to this address advance. The hidden street rig cannot be sighted.
func _advance_shop_search(delta: float) -> void:
	var shop = game._shop
	var entrance: Vector2 = game._shop_door.threshold_position()
	$"../HUD/WantedStars".show_level(level)
	var pursuing := phase == Phase.PURSUIT
	game.minimap.set_police_zone(center, PURSUIT_RADIUS if pursuing else SEARCH_RADIUS, Map.Zone.PURSUIT if pursuing else Map.Zone.SEARCH, _new_search_zone)
	_new_search_zone = false
	if shop is JewelryRoom:
		var room := shop as JewelryRoom
		if room.robbed and not room.high_value and level < room.risk_ceiling:
			room.pressure += delta
			if room.pressure >= 22.0:
				room.pressure -= 22.0
				_accept_report(level + 1, game._shop_door.global_position)
		if not _inside_unit:
			if room.warning.advance(delta, level, room.exit_point, room.visitor.position):
				_enter_jewelry_shop(room, entrance)
			return
	if _inside_unit:
		_search_room(shop, delta)
		return
	_update_roster(delta)
	for unit in units:
		var body := unit.body()
		if not _responding_bodies.has(body):
			_responding_bodies[body] = body.process_mode
			body.process_mode = Node.PROCESS_MODE_PAUSABLE
		if not unit.officer:
			if not unit.passenger_seat and not unit.trip.contested and not unit.trip.claimed:
				traffic._drive_response(unit.trip, delta)
			if unit.body().global_position.distance_to(entrance) < 60.0 or unit.trip.stopped > 3.0:
				_dismount(unit)
		if not unit.officer:
			continue
		unit.officer.patrol_step(entrance, 86.0, delta, false)
		if unit.body().global_position.distance_to(entrance) <= 14.0:
			_enter_shop_search(unit, shop)
			return


func _enter_jewelry_shop(shop: JewelryRoom, threshold: Vector2) -> void:
	var unit: Unit
	for candidate in units:
		if candidate.officer and not candidate.officer.fallen():
			unit = candidate
			break
	if not unit:
		var route := Crowd.Walkway.new()
		route.points = PackedVector2Array([threshold,threshold+Vector2(0,48)])
		route.distances = PackedFloat64Array([0,48])
		route.length = 48
		unit = Unit.new()
		unit.officer = crowd.spawn_patrol_officer([route,0.0,threshold])
		units.append(unit)
	_enter_shop_search(unit, shop)
	shop.warning.hide()
	shop.warning.siren.stop()


func _enter_shop_search(unit: Unit, shop) -> void:
	_inside_unit = unit
	var rig := unit.officer.rig
	_outside_parent = rig.get_parent()
	_outside_layer = rig.collision_layer
	_outside_mask = rig.collision_mask
	_outside_z = rig.z_index
	rig.reparent(shop.get_node("Room"), false)
	rig.position = shop.exit_point - shop.exit_outward * 8.0
	rig.collision_mask = shop.visitor.collision_mask
	rig.collision_layer = shop.visitor.collision_mask
	rig.z_index = shop.visitor.z_index
	shop._add_indoor_shadow(rig)
	unit.officer.start_police_duty(shop.visitor)
	if shop is JewelryRoom:
		if shop.security:
			shop.security.officer = unit.officer
	else:
		shop.robbery.officer = unit.officer
	_search_stop = 0
	_inside_seen = Vector2.INF
	_sight_in = 0.0
	_inside_visible = false


func _search_room(shop, delta: float) -> void:
	var npc := _inside_unit.officer
	if npc.fallen():
		return
	var visitor: CharacterRig = shop.visitor
	_sight_in -= delta
	if _sight_in <= 0:
		_sight_in = 0.12
		_inside_visible = npc.rig.position.distance_to(visitor.position) <= SIGHT_RADIUS and Combat.sight_clear(npc.rig, visitor, visitor.collision_mask)
	if _inside_visible:
		phase = Phase.PURSUIT
		_inside_seen = visitor.position
	var points := PackedVector2Array([shop.register_area.get_center(), shop.customer_spot, shop.exit_point - shop.exit_outward * 18])
	var target: Vector2 = _inside_seen if _inside_seen.is_finite() else points[_search_stop]
	if not _inside_visible and npc.rig.position.distance_to(target) < 10:
		_search_stop = (_search_stop + 1) % points.size()
		_inside_seen = Vector2.INF
	npc.patrol_step(target, 98.0 if _inside_visible else 65.0, delta, _inside_visible, visitor if _inside_visible else null, _inside_visible, false)


func leave_shop_search(shop, door: StorefrontDoor) -> void:
	for body in _responding_bodies:
		if is_instance_valid(body):
			body.process_mode = _responding_bodies[body]
	_responding_bodies.clear()
	if not _inside_unit:
		return
	var npc := _inside_unit.officer
	var rig := npc.rig
	if shop is JewelryRoom:
		if shop.security:
			shop.security.officer = null
	else:
		shop.robbery.officer = null
	rig.reparent(_outside_parent, false)
	rig.position = _outside_parent.to_local(door.to_global(door.approach * 2.0))
	rig.collision_layer = _outside_layer if not npc.fallen() else Combat.PRONE_LAYER
	rig.collision_mask = _outside_mask
	rig.z_index = _outside_z
	rig.get_node("IndoorShadow").free()
	rig.get_node("SunShadow").visible = not npc.fallen()
	rig.get_node("BodyOccluder").show()
	if not npc.fallen():
		npc.start_police_duty(game.player)
	if phase == Phase.PURSUIT:
		_last_known = door.global_position
		escape_time = 0
	_inside_unit = null
	_outside_parent = null
