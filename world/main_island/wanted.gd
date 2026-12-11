extends Node

const BankRoom := preload("res://buildings/city_bank/interior/bank_interior.gd")
const JewelryRoom := preload("res://buildings/jewelry/jewelry_interior.gd")

const Traffic := preload("res://world/main_island/traffic.gd")
const Combat := preload("res://characters/npc_combat.gd")
const GunContact := preload("res://characters/npc_gun_contact.gd")
const Map := preload("res://ui/minimap/minimap.gd")
const Crowd := preload("res://world/main_island/pedestrians.gd")
const BASE_PATROL_RADIUS := 1600.0
const PATROL_RADIUS_PER_STAR := 240.0
const BASE_PATROL_SECONDS := 60.0
const PATROL_SECONDS_PER_STAR := 15.0
const BEAT_LENGTH := 360.0
const SEARCH_RADIUS := 960.0
const PURSUIT_RADIUS := 1080.0
const ACTIVE_RADIUS_PER_STAR := PATROL_RADIUS_PER_STAR * 0.5
const SIGHT_RADIUS := 200.0
const SEARCH_SECONDS := 24.0
const ESCAPE_SECONDS := 12.0
const BASE_CHASE_ENDURANCE := 24.0
const CHASE_ENDURANCE_PER_STAR := 5.0
const CHASE_FATIGUE_SECONDS := 45.0
const HIGH_STAR_SPEED_BONUS := 0.02
const VEHICLE_STOP_RANGE := 128.0
const VEHICLE_STOP_DELAY := 1.25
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
const SHOP_DISPATCH_MAX := 7.0
const MAX_INDOOR_OFFICERS := 2
const SHOP_PARK_DISTANCE := 80.0
const REINFORCEMENT_INTERVAL := 2.75
const MIN_OFFICER_REPLACEMENT_DELAY := 5.0
const MAX_OFFICER_REPLACEMENT_DELAY := 9.0
const StreetFirearm := preload("res://characters/police/officer_firearm.gd")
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
	var shop_stop := Vector2.INF
	var goal := Vector2.INF
	var patrol_time := 0.0
	var other_end := Vector2.INF
	var chase_time := 0.0
	var dispatched := false
	var passenger_seat := false
	var ride_check_in := 0.0
	var stop_vehicle: VehicleChassis
	var stopped_for := 0.0
	var exit_at := 0.0
	var exit_outward := Vector2.DOWN
	var street_parent: Node
	var street_z := 0
	var street_layer := 0
	var street_mask := 0
	var inside_visible := false
	var sight_in := 0.0
	var search_stop := 0
	var last_seen_inside := Vector2.INF
	var entry_step := Vector2.INF

	func emerge() -> void:
		exit_at = 0.0
		officer.rig.collision_layer = street_layer
		officer.rig.collision_mask = street_mask
		var pose := officer.rig.global_transform
		var side := exit_outward.orthogonal() * 20.0
		for offset: Vector2 in [Vector2.ZERO, side, -side, exit_outward * 24.0]:
			pose.origin = officer.rig.global_position + offset
			if not officer.rig.test_move(pose, Vector2.ZERO, null, 0.1, true):
				officer.rig.global_position = pose.origin
				break
		officer.rig.show()

	func targets_vehicles_only(stars: int) -> bool:
		return stars == 1 and not (is_instance_valid(officer) and officer.counter_phase == Combat.CounterPhase.GUN)

	func can_shoot_on_foot(stars: int) -> bool:
		return not Combat.force_melee_counter and not targets_vehicles_only(stars)

	func body() -> PhysicsBody2D:
		return officer.rig if is_instance_valid(officer) else trip.car

	static func fresh_foot_speed(rank: int) -> float:
		return 117.0 + 3.0 * rank

	func advance_chase_speed_ratio(rank: int, delta: float) -> float:
		chase_time += delta
		var endurance := BASE_CHASE_ENDURANCE + (rank - 1) * CHASE_ENDURANCE_PER_STAR
		var fatigue := clampf((chase_time - endurance) / CHASE_FATIGUE_SECONDS, 0.0, 1.0)
		var speed_bonus := 1.0 + maxi(rank - 3, 0) * HIGH_STAR_SPEED_BONUS
		return speed_bonus * lerpf(1.0, (55.0 + 2.5 * rank) / fresh_foot_speed(rank), fatigue)

var level := 0
var shop_report := Vector2.INF
var shop_offense := ""
var _inside_units: Array[Unit] = []
var _peak_indoor_strength := 0
var _responding_bodies: Dictionary[PhysicsBody2D, int] = {}
var _recovering_inside: Array[Unit] = []
var _dead_inside: Array[Unit] = []
var phase := Phase.CLEAR
var center := Vector2.ZERO
var units: Array[Unit] = []
var pending_crimes: Array[Crime] = []
var escape_time := 0.0
var _report_origin := Vector2.ZERO
var _escaped_level := 0
var _patrol_radius := 0.0
var _patrol_ends_at := 0.0
var _road_stations := []
var _foot_stations := []
var _last_known := Vector2.ZERO
var _search_time := 0.0
var _dispatch_in := 0.0
var _backup_available_at := 0.0
var _replacements_due := 0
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


func _zone_radius(for_phase: Phase) -> float:
	var base := PURSUIT_RADIUS if for_phase == Phase.PURSUIT else SEARCH_RADIUS
	return base + maxi(level - 1, 0) * ACTIVE_RADIUS_PER_STAR


func _show_active_zone() -> void:
	var kind := Map.Zone.PURSUIT if phase == Phase.PURSUIT else Map.Zone.SEARCH
	game.minimap.set_police_zone(center, _zone_radius(phase), kind, _new_search_zone)
	_new_search_zone = false


func report_cash_truck_robbery(place: Vector2, victims: Array) -> void:
	_queue_report(place, _incident_severity(3, victims), "抢劫运钞车", 0.0, false)


func report_player_explosion(wreck: Node2D) -> void:
	_on_crime(2, [wreck], "炸毁车辆")


func on_npc_incapacitated(npc: Combat) -> void:
	if npc.rig is Traffic.CruiserDriver.Officer and not npc.rig.is_in_group(&"security_guards"):
		if _replacements_due == 0:
			_backup_available_at = _elapsed + randf_range(MIN_OFFICER_REPLACEMENT_DELAY, MAX_OFFICER_REPLACEMENT_DELAY)
		if phase == Phase.SEARCH or phase == Phase.PURSUIT:
			_replacements_due += 1


func _on_crime(severity: int, victims: Array, offense: String) -> void:
	_queue_report(_suspect().global_position, _incident_severity(severity, victims), offense,
			randf_range(MIN_CRIME_DELAY, MAX_CRIME_DELAY), false)


func report_vehicle_theft(place: Vector2) -> void:
	_queue_report(place, 2, "偷车", 0.0, false)


func report_shop_robbery(place: Vector2, camera_broken: bool) -> int:
	return _queue_report(place, 2, "抢劫", 8.0 if camera_broken else 3.0, true)


func report_vault_robbery(previous: int, place: Vector2, stars: int) -> int:
	var pending := pending_shop_report(previous)
	var rank := maxi(stars, pending.severity) if pending else stars
	if pending:
		pending_crimes.erase(pending)
	return _queue_report(place, rank, "金库抢劫案", 0.0, true)


func report_bank_alarm(place: Vector2, stars: int) -> int:
	return _queue_report(place, stars, "银行警报", 0.0, true)


func report_major_robbery(place: Vector2, cameras_disabled: bool, stars := JewelryRoom.ROBBERY_STARS) -> int:
	return _queue_report(place, stars, MAJOR_ROBBERY, DELAYED_ROBBERY_REPORT if cameras_disabled else CAMERA_ALARM_WINDOW, true)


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
	if delay <= 0.0 or (level > 0 and rank > level):
		_apply_crime(crime)
	else:
		crime.delay = delay
		pending_crimes.append(crime)
	return crime.sequence


func upgrade_shop_murder(sequence: int, place: Vector2, victim: Combat) -> void:
	var rank := _incident_severity(3, [victim])
	var crime := pending_shop_report(sequence)
	if crime:
		crime.severity = maxi(crime.severity, rank)
		crime.offense = "杀人抢劫"
		if level > 0 and crime.severity > level:
			pending_crimes.erase(crime)
			# The murder just occurred, even if the original robbery predates another alert.
			_crime_sequence += 1
			crime.sequence = _crime_sequence
			_apply_crime(crime)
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
		_apply_crime(crime)


func _apply_crime(crime: Crime) -> void:
	var previous_level := level
	if level > 0 and crime.sequence < _latest_alert_sequence:
		# An older offense can raise the stars after a newer location is known.
		if crime.severity <= level:
			return
		level = clampi(crime.severity, 1, MAX_LEVEL)
	else:
		_latest_alert_sequence = crime.sequence
		_accept_report(crime.severity, crime.place)
		if crime.is_shop_report:
			shop_report = crime.place
			shop_offense = crime.offense
			if not game._shop:
				_check_local_in = 0.0
			if phase == Phase.SEARCH:
				center = crime.place
				_report_origin = crime.place
				_last_known = crime.place
				_new_search_zone = true
	if level > previous_level:
		$"../HUD/WantedStars".show_level(level)
	$"../HUD/WantedStars".announce_offense(crime.offense)


func set_test_level(stars: int) -> void:
	pending_crimes.clear()
	_recent_incidents.clear()
	_backup_available_at = _elapsed
	_clear()
	if stars > 0:
		var place := _suspect().global_position
		_accept_report(clampi(stars, 1, MAX_LEVEL), place)
		if game._shop_weapons():
			shop_report = game._shop_door.global_position
		_show_active_zone()
		$"../HUD/WantedStars".show_level(level)


func _accept_report(rank: int, place: Vector2) -> void:
	if phase == Phase.PATROL:
		_clear()
	if phase == Phase.CLEAR:
		_report_origin = place
	level = clampi(maxi(level, rank), 1, MAX_LEVEL)
	if phase != Phase.PURSUIT or escape_time > 0:
		if phase == Phase.CLEAR or center.distance_to(place) > _zone_radius(Phase.SEARCH):
			_release_units()
			_new_search_zone = true
			_dispatch_in = randf_range(DISPATCH_DELAY, SHOP_DISPATCH_MAX) if game._shop else DISPATCH_DELAY
			_check_local_in = _dispatch_in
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
	for unit in units:
		if unit.exit_at > 0.0 and _elapsed >= unit.exit_at:
			unit.emerge()
	if phase == Phase.CLEAR:
		return
	if phase == Phase.PATROL:
		var seconds_left := ceili(_patrol_ends_at - _elapsed)
		if seconds_left <= 0:
			_clear()
			return
		game.minimap.set_patrol_seconds(seconds_left)
		if game._shop:
			return
	if game._shop:
		if phase == Phase.SEARCH or phase == Phase.PURSUIT:
			_show_active_zone()
		if game._shop_weapons() and (game._shop_door.global_position == shop_report or (game._shop is BankRoom and game._shop.owns_report(shop_report))):
			_advance_shop_search(delta)
		elif shop_report.is_finite() and game._shop_door.global_position.distance_to(center) > _zone_radius(phase):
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
	var inside := center.distance_squared_to(suspect.global_position) <= _zone_radius(Phase.SEARCH) ** 2
	for unit in units:
		if unit.exit_at > 0.0:
			continue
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
		inside = nearest != null and best <= _zone_radius(Phase.PURSUIT) ** 2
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
	var search_position := suspect.global_position if phase == Phase.SEARCH else Vector2.INF
	for unit in units:
		if unit.exit_at == 0.0:
			_advance_unit(unit, delta, search_position)
	_show_active_zone()
	var blink_off := escape_time > 0 and fmod(escape_time, 0.7) < 0.35
	$"../HUD/WantedStars".show_level(level, blink_off)


func _begin_patrol() -> void:
	_replacements_due = 0
	shop_report = Vector2.INF
	shop_offense = ""
	_escaped_level = level
	_patrol_radius = BASE_PATROL_RADIUS + (level - 1) * PATROL_RADIUS_PER_STAR
	var duration := BASE_PATROL_SECONDS + (level - 1) * PATROL_SECONDS_PER_STAR
	_patrol_ends_at = _elapsed + duration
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
	game.minimap.set_patrol_seconds(ceili(duration))
	$"../HUD/WantedStars".show_level(0)


func _advance_patrol(delta: float) -> bool:
	_dispatch_in -= delta
	if _dispatch_in <= 0.0 and _elapsed >= _backup_available_at:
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
			# The beat repeats until the patrol ends. Only its starting post is needed for the return trip.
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
			if unit.officer.behavior == Combat.Behavior.POLICE_DUTY or _inside_units.has(unit):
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
	_dispatch_in -= delta
	if _elapsed < _backup_available_at:
		return
	if _check_local_in <= 0:
		_check_local_in = 0.4
		_recruit_nearby_police()
	var dispatched := 0
	for unit in units:
		dispatched += int(unit.dispatched)
	if (_replacements_due == 0 and dispatched >= level and units.size() >= _peak_indoor_strength) or _dispatch_in > 0:
		return
	# With no pursuers left, a replacement can still respond at the last sighting.
	if escape_time > 0 and (phase != Phase.PURSUIT or not units.is_empty()
			or _suspect().global_position.distance_squared_to(_last_known) > _zone_radius(Phase.SEARCH) ** 2):
		return
	_dispatch_in = REINFORCEMENT_INTERVAL
	if game._shop:
		var responding := traffic.dispatch_shop_cruiser(game._shop_door, level)
		if responding:
			var driver := _add_cruiser(responding, true)
			driver.shop_stop = responding.response_target
			return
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
	if dispatched and phase in [Phase.SEARCH, Phase.PURSUIT]:
		_replacements_due = maxi(0, _replacements_due - (2 if trip.car.driver_view.passenger else 1))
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
	var radius := _zone_radius(phase)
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


func _advance_unit(unit: Unit, delta: float, search_position := Vector2.INF) -> void:
	var position := unit.body().global_position
	var pursuing := phase == Phase.PURSUIT and position.distance_to(center) <= _zone_radius(Phase.PURSUIT)
	var vehicle_chase: bool = phase == Phase.PURSUIT and game._driving
	var car: VehicleChassis = game.car if vehicle_chase else null
	var stopped_nearby: bool = (car != null and pursuing and escape_time == 0.0 and not game._struggle
			and car.velocity.length_squared() <= Traffic.STOPPED_PURSUIT_SPEED ** 2
			and position.distance_squared_to(car.global_position) <= VEHICLE_STOP_RANGE ** 2)
	if not stopped_nearby or unit.stop_vehicle != car:
		unit.stop_vehicle = null
		unit.stopped_for = 0.0
	if not unit.officer:
		var trip := unit.trip
		if trip.contested:
			return
		if trip.adjust_stop_until > 0.0:
			if (stopped_nearby and trip.quarry == car and _elapsed < trip.adjust_stop_until
					and position.distance_squared_to(trip.response_target) > 8.0 ** 2):
				return
			trip.adjust_stop_until = 0.0
		if stopped_nearby:
			unit.stop_vehicle = car
			unit.stopped_for += delta
			if unit.stopped_for >= VEHICLE_STOP_DELAY and (_sees(trip.car, car) or trip.stopped >= VEHICLE_STOP_DELAY):
				if not unit.passenger_seat:
					traffic.update_pursuit(trip, null, position, delta)
				if trip.car.velocity.length_squared() <= Traffic.STOPPED_PURSUIT_SPEED ** 2 and not _dismount(unit):
					_adjust_blocked_stop(unit, car)
				return
		if not unit.passenger_seat:
			trip.pursuit_speed_limit = INF
			if pursuing and not trip.waiting_for_crew:
				trip.pursuit_speed_limit = trip.car.drive_speed * unit.advance_chase_speed_ratio(level, delta)
			if phase == Phase.PURSUIT:
				traffic.update_pursuit(trip, _suspect() if escape_time == 0 else null, _last_known, delta)
			elif phase == Phase.SEARCH:
				traffic.update_pursuit(trip, null, _search_goal(unit, position, search_position, delta), delta)
		if vehicle_chase:
			if unit.passenger_seat and not Combat.force_melee_counter:
				_passenger_fire(unit, delta)
			return
		var arrived := position.distance_to(trip.response_target) < 48.0
		if arrived or trip.stopped > 3.0 or (pursuing and position.distance_to(_last_known) < SIGHT_RADIUS):
			_dismount(unit)
		return
	var officer := unit.officer.rig as Traffic.CruiserDriver.Officer
	if vehicle_chase and unit.trip and unit.trip.waiting_for_crew and not stopped_nearby:
		unit.lower_weapon(officer)
		if _return_to_cruiser(unit, delta):
			return
	var vehicle_only := unit.targets_vehicles_only(level)
	var rider_nearby: bool = (vehicle_chase and pursuing and escape_time == 0 and (vehicle_only or Combat.force_melee_counter)
			and game.player.exposed_mount != null and position.distance_squared_to(car.rider_ground_position()) <= Combat.Contact.MAX_REACH ** 2)
	var armed := not Combat.force_melee_counter and not rider_nearby and pursuing and (vehicle_chase or unit.can_shoot_on_foot(level)) and escape_time == 0
	var aim_at := Vector2.INF
	var fire_range := 0.0
	if armed and unit.officer.ready_to_engage():
		_prepare_loadout(unit, officer)
		var chest := officer.to_global(officer.aim_center)
		var target := _fire_target(vehicle_only)
		fire_range = _police_range(unit.loadout.gun, target, chest)
		var hold_range := fire_range
		if officer.weapon and officer.weapon.visible:
			hold_range += Weapons.HOLSTER_MARGIN
		aim_at = _visible_fire_target(officer, chest, target, hold_range, vehicle_only)
	var can_aim := aim_at.is_finite()
	if not can_aim:
		unit.lower_weapon(officer)
	var handling_stop := stopped_nearby and unit.stopped_for >= VEHICLE_STOP_DELAY
	if vehicle_chase and not can_aim and not handling_stop:
		if not rider_nearby and not officer.is_in_group(&"security_guards") and _return_to_cruiser(unit, delta):
			return
	if pursuing:
		var speed := Unit.fresh_foot_speed(level) * unit.advance_chase_speed_ratio(level, delta)
		var target := _suspect() if escape_time == 0 else null
		if can_aim and officer.to_global(officer.aim_center).distance_squared_to(aim_at) <= 96.0 ** 2:
			officer.advance_walk(0)
		else:
			unit.officer.patrol_step(_last_known, speed, delta, target != null and not armed, target, true)
		if can_aim:
			_aim_and_fire(unit, officer, delta, aim_at, fire_range)
	else:
		unit.officer.patrol_step(_search_goal(unit, position, search_position, delta), 74.0, delta, false)


func _search_goal(unit: Unit, position: Vector2, search_position: Vector2, delta: float) -> Vector2:
	unit.patrol_time -= delta
	var radius := _zone_radius(Phase.SEARCH)
	if search_position.is_finite() and position.distance_squared_to(center) <= radius * radius:
		if not unit.goal.is_finite() or unit.patrol_time <= 0.0:
			# Sample a waypoint toward the suspect, leaving room for each unit to search a different line.
			var offset := search_position - position
			var waypoint := position + offset * 0.8 + offset.orthogonal() * randf_range(-0.12, 0.12)
			unit.goal = center + (waypoint - center).limit_length(radius)
			unit.goal = unit.goal.clamp(game._player_bounds.position, game._player_bounds.end)
			unit.patrol_time = randf_range(2.0, 3.0)
	elif not unit.officer:
		unit.goal = Vector2.INF
		return _last_known
	elif not unit.goal.is_finite():
		unit.goal = _last_known
		unit.patrol_time = 6.0
	elif position.distance_to(unit.goal) < 12 or unit.patrol_time <= 0.0:
		var base := center if phase == Phase.SEARCH else _last_known
		unit.goal = base + Vector2.from_angle(randf() * TAU) * randf_range(45, radius * 0.65)
		unit.goal = unit.goal.clamp(game._player_bounds.position, game._player_bounds.end)
		unit.patrol_time = randf_range(4.0, 7.0)
	return unit.goal


func _prepare_loadout(unit: Unit, officer: Traffic.CruiserDriver.Officer) -> void:
	unit.issue(officer, level, unit.officer != null)


func _passenger_fire(unit: Unit, delta: float) -> void:
	var car := unit.trip.car
	var cabin := car.driver_view as Traffic.CruiserDriver
	if not game._driving or escape_time > 0 or not cabin.officer or not cabin.passenger:
		unit.shot_in = Weapons.DRAW_TIME
		return
	_prepare_loadout(unit, cabin.passenger)
	if unit.loadout.reload_left > 0.0:
		unit.loadout.advance_reload(delta)
		unit.shot_in = Weapons.DRAW_TIME
		return
	var muzzle := cabin.passenger_window(car)
	var target := _fire_target(level == 1)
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
	target = _visible_fire_target(car, muzzle, target, reach, level == 1)
	if not target.is_finite():
		unit.shot_in = Weapons.DRAW_TIME
		return
	unit.shot_in = unit.loadout.interval
	var aim_error := unit.loadout.roll_aim_error(game.vitals, muzzle.distance_to(target))
	var ray := muzzle.direction_to(target).rotated(aim_error)
	_resolve_shot(unit, car, muzzle, muzzle, ray, reach)


func _fire_target(vehicle_only := false) -> Vector2:
	if game._driving:
		var vehicle: VehicleChassis = game.car
		return vehicle.driver_aim_point() if not vehicle_only and vehicle.has_targetable_driver() else vehicle.global_position
	return game.player.body.to_global(game.player.aim_center)


func _police_range(gun: Texture2D, target: Vector2, chest: Vector2) -> float:
	# View-dependent guns use the player's end of the encounter, even for an offscreen officer.
	var direction := target.direction_to(chest)
	if direction.is_zero_approx():
		direction = Vector2.RIGHT
	return game.firearm_range(gun, target, direction) * Weapons.RANGE_FACTOR


func _visible_fire_target(shooter: PhysicsBody2D, chest: Vector2, target: Vector2, hold_range: float, vehicle_only := false) -> Vector2:
	var vehicle: VehicleChassis = game.car if game._driving else null
	var body_target := vehicle != null and (vehicle_only or not vehicle.has_targetable_driver())
	var distance := chest.distance_to(target)
	if not body_target and distance > hold_range:
		return Vector2.INF
	var seats: Array[VehicleChassis] = []
	if vehicle and not body_target:
		seats.append(vehicle)
	var wall := GunContact.obstacle(shooter, chest, chest.direction_to(target), minf(hold_range, distance), seats, null, vehicle if vehicle_only else null)
	if not wall.is_empty():
		# A long vehicle can present a hittable surface before its center enters range.
		if body_target and wall.collider == vehicle:
			return wall.position
		return Vector2.INF
	return target if distance <= hold_range else Vector2.INF


func _aim_and_fire(unit: Unit, officer: Traffic.CruiserDriver.Officer, delta: float,
		actual_target := Vector2.INF, fire_range := -1.0) -> void:
	var chest := officer.to_global(officer.aim_center)
	if unit.targets_vehicles_only(level) and not game._driving:
		return
	if not actual_target.is_finite():
		actual_target = _fire_target(unit.targets_vehicles_only(level))
	if fire_range < 0:
		fire_range = _police_range(unit.loadout.gun, actual_target, chest)
	unit.aim_and_fire(officer, delta, actual_target, fire_range, game.vitals, _resolve_shot)


func try_return_fire(actor: StreetFirearm.WeaponRig, firearm: StreetFirearm, delta: float) -> bool:
	if Combat.force_melee_counter:
		return false
	var chest := actor.to_global(actor.aim_center)
	var target := _fire_target()
	var reach := _police_range(firearm.loadout.gun, target, chest)
	target = _visible_fire_target(actor, chest, target, reach)
	if not target.is_finite():
		return false
	actor.advance_walk(0)
	firearm.aim_and_fire(actor, delta, target, reach, game.vitals, _resolve_shot)
	return true


func _resolve_shot(unit: StreetFirearm, shooter: PhysicsBody2D, chest: Vector2, muzzle: Vector2,
		center_ray: Vector2, fire_range: float) -> void:
	var player: CharacterRig = game.player
	var vehicle: VehicleChassis = game.car if game._driving else null
	var vehicle_only := unit is Unit and (unit as Unit).targets_vehicles_only(level)
	if vehicle_only and not vehicle:
		return
	var aim_at_driver := vehicle != null and not vehicle_only and vehicle.has_targetable_driver()
	var occupied := traffic.vehicles_with_targetable_drivers()
	if shooter is VehicleChassis:
		occupied.erase(shooter)
	if aim_at_driver:
		occupied.append(vehicle)
	var nearby := GunContact.residents(shooter)
	var actor := shooter as StreetFirearm.WeaponRig
	if actor:
		nearby.erase(actor.combat)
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
		var wall := GunContact.obstacle(shooter, start, ray, limit, occupied, null, vehicle if vehicle_only else null)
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
	if not unit.loadout.spend_round():
		return
	var origin := shooter.global_position if actor else muzzle
	if actor:
		actor.fire_weapon()
	else:
		((shooter as VehicleChassis).driver_view as Traffic.CruiserDriver).play_passenger_shot(unit.loadout, muzzle)
	game.gunshot_fired.emit(origin)
	for witness in nearby:
		if witness.rig.global_position.distance_to(origin) <= Combat.SHOT_RADIUS:
			witness.hear_shot(actor, origin)
	for streak in streaks:
		if not streak.is_zero_approx():
			game._add_streak(muzzle, streak.normalized(), streak.length())
	if player_damage > 0:
		if game._seated:
			game._stand_up()
		game.play_player_hit(unit.hit_damage(player_damage), unit.loadout.gun)
	for struck in vehicle_damage:
		struck.take_gunfire(unit.hit_damage(vehicle_damage[struck]))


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
	if view.intersects(bounds) and not (car.door_distance(officer.global_position) <= VehicleChassis.BOARDING_DISTANCE and _sees(officer, car)):
		var door := car.exit_position(officer, game._player_bounds, car.global_position.direction_to(officer.global_position))
		if not door.is_finite():
			door = car.to_global(car.door_offset())
		unit.officer.patrol_step(door, 120.0, delta, false, null, true)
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


func _adjust_blocked_stop(unit: Unit, suspect: VehicleChassis) -> void:
	var trip := unit.trip
	var cruiser := trip.car
	if unit.passenger_seat:
		if cruiser.driver_view.officer:
			return
		var partner := _crewmate(unit)
		_make_driver(unit)
		if partner:
			partner.passenger_seat = true
	# Keep a reachable target long enough to clear the obstruction before trying the doors again.
	var forward := Vector2.from_angle(cruiser._travel_angle)
	var extent := cruiser.body_extents[cruiser.heading]
	for angle: float in [0.0, PI, PI * 0.25, -PI * 0.25]:
		var motion := forward.rotated(angle) * 48.0
		var destination := cruiser.global_position + motion
		if destination.distance_squared_to(suspect.global_position) > VEHICLE_STOP_RANGE ** 2:
			continue
		if not game._map_bounds.encloses(Rect2(destination - extent, extent * 2.0)):
			continue
		if not cruiser.test_move(cruiser.global_transform, motion):
			trip.quarry = suspect
			trip.blocking = false
			trip.response_target = destination
			trip.adjust_stop_until = _elapsed + 2.0
			return
	unit.stopped_for = 0.0


func _dismount(unit: Unit) -> bool:
	var trip := unit.trip
	var car := trip.car
	var side: Vector2 = car.door_offsets[car.heading]
	var exit := car.exit_position(game.player, game._player_bounds, -side if unit.passenger_seat else side)
	if not exit.is_finite():
		return false
	var partner := _crewmate(unit)
	if partner and partner.officer and partner.body().position.distance_to(exit) < 12.0:
		return false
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
	return true


func _release_units() -> void:
	for unit in units:
		if unit.exit_at > 0.0 and is_instance_valid(unit.officer):
			unit.emerge()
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
	_replacements_due = 0
	if game._shop and (not _inside_units.is_empty() or not _responding_bodies.is_empty() or not _recovering_inside.is_empty() or not _dead_inside.is_empty()):
		leave_shop_search(game._shop, game._shop_door)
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
	if shop is JewelryRoom:
		var room := shop as JewelryRoom
		if room.robbed and not room.high_value and level < room.risk_ceiling:
			room.pressure += delta
			if room.pressure >= 22.0:
				room.pressure -= 22.0
				_accept_report(level + 1, game._shop_door.global_position)
	for i in range(_inside_units.size() - 1, -1, -1):
		var unit := _inside_units[i]
		if unit.officer.fallen():
			_inside_units.remove_at(i)
			_recovering_inside.append(unit)
		else:
			_search_room(unit, shop, delta)
	var indoor_door: Vector2 = shop.exit_point
	if shop is BankRoom and shop.single_entrance.is_empty():
		indoor_door = BankRoom.EAST if game._shop_door.name == &"EastEntrance" else BankRoom.WEST
	_advance_indoor_casualties(shop, indoor_door, delta)
	traffic.advance_signals(delta)
	_update_roster(delta)
	var outward: Vector2 = game._shop_door.global_transform.basis_xform(game._shop_door.approach).normalized()
	var siren_distance := INF
	var cruiser_distance := INF
	var waiting: Array[Unit] = []
	for unit in units:
		if _inside_units.has(unit) or unit.exit_at > 0.0:
			continue
		var body := unit.body()
		if not _responding_bodies.has(body):
			_responding_bodies[body] = body.process_mode
			body.process_mode = Node.PROCESS_MODE_PAUSABLE
		if unit.trip and is_instance_valid(unit.trip.car):
			var distance := entrance.distance_to(unit.trip.car.global_position)
			cruiser_distance = minf(cruiser_distance, distance)
			if unit.trip.car.emergency_response:
				siren_distance = minf(siren_distance, distance)
		if not unit.officer:
			_drive_to_shop(unit, entrance, outward, delta)
			if not unit.officer:
				continue
		waiting.append(unit)
	if not shop.warning:
		shop.warning = shop.DoorWarning.new()
		shop.add_child(shop.warning)
	shop.warning.advance(delta, siren_distance, cruiser_distance, indoor_door, shop.visitor.position)
	var vacancies := MAX_INDOOR_OFFICERS - _inside_units.size()
	if vacancies > 0 and waiting.size() > 1:
		waiting.sort_custom(func(a: Unit, b: Unit):
			return a.body().global_position.distance_squared_to(entrance) < b.body().global_position.distance_squared_to(entrance))
	var crossed := false
	for i in waiting.size():
		var unit := waiting[i]
		if i < vacancies:
			unit.officer.patrol_step(entrance + outward * 6.0, 86.0, delta, false, game.player, false, false)
			if not crossed and unit.body().global_position.distance_to(entrance) <= 14.0:
				crossed = _enter_shop_search(unit, shop, indoor_door)
		else:
			var row := (i - vacancies) >> 1
			var side := 1.0 if (i - vacancies) % 2 == 0 else -1.0
			var post := entrance + outward * (40.0 + row * 20.0) + outward.orthogonal() * side * 44.0
			unit.officer.patrol_step(post, 74.0, delta, false, null, false, false)


func _advance_indoor_casualties(shop, indoor_door: Vector2, delta: float) -> void:
	for i in range(_recovering_inside.size() - 1, -1, -1):
		var unit := _recovering_inside[i]
		var npc := unit.officer
		if npc.behavior == Combat.Behavior.DEAD:
			_recovering_inside.remove_at(i)
			_dead_inside.append(unit)
			game._shop_weapons().officers.erase(npc)
			continue
		if npc.fallen():
			continue
		if npc.behavior != Combat.Behavior.POLICE_DUTY:
			npc.rig.collision_layer = shop.visitor.collision_mask
			npc.rig.collision_mask = shop.visitor.collision_mask
			npc.rig.z_index = shop.visitor.z_index
			npc.rig.get_node("SunShadow").hide()
			npc.start_police_duty(shop.visitor)
		# A replacement can stand over the prone body before its standing shape returns.
		npc.rig.move_and_collide(Vector2.ZERO)
		npc.patrol_step(indoor_door, 86.0, delta, false, shop.visitor, false, false)
		if npc.rig.position.distance_to(indoor_door) <= 16.0:
			game._shop_weapons().officers.erase(npc)
			_recovering_inside.remove_at(i)
			_return_to_street(unit, shop, game._shop_door, false)


func _drive_to_shop(unit: Unit, entrance: Vector2, outward: Vector2, delta: float) -> void:
	var body := unit.body()
	var trip := unit.trip
	if trip.contested or trip.claimed:
		return
	if not unit.passenger_seat and not trip.waiting_for_crew:
		if not unit.shop_stop.is_finite():
			var side := signf((body.global_position - entrance).dot(outward.orthogonal()))
			var stop := entrance + outward * SHOP_PARK_DISTANCE + outward.orthogonal() * side * 42.0
			var lane := traffic._nearest_lane(stop)
			if lane:
				var roadside := lane.path.get_closest_point(stop)
				if (roadside - entrance).dot(outward) >= SHOP_PARK_DISTANCE and roadside.distance_to(stop) < 200.0:
					stop = roadside.move_toward(stop, 20.0)
			unit.shop_stop = stop
		trip.response_target = unit.shop_stop
		var remaining := body.global_position.distance_to(unit.shop_stop)
		trip.pursuit_speed_limit = sqrt(2.0 * trip.car.deceleration * maxf(0, remaining - 8.0))
		trip.pursuit_speed_limit = minf(trip.car.drive_speed, trip.pursuit_speed_limit)
		traffic._drive_response(trip, delta)
	var near_stop := body.global_position.distance_to(trip.response_target) <= 18.0
	var nearby_obstruction := trip.stopped > 2.0 and body.global_position.distance_to(trip.response_target) <= 104.0
	if trip.waiting_for_crew or (near_stop and trip.car.velocity.length() < 32.0) or nearby_obstruction:
		_dismount(unit)


func _enter_shop_search(unit: Unit, shop, indoor_door: Vector2) -> bool:
	var entry: Vector2 = indoor_door - shop.exit_outward * 8.0
	for other in _inside_units:
		if not other.officer.fallen() and other.officer.rig.position.distance_squared_to(entry) < 16.0 ** 2:
			return false
	var first := _inside_units.is_empty()
	_inside_units.append(unit)
	_peak_indoor_strength = maxi(_peak_indoor_strength, _inside_units.size())
	var rig := unit.officer.rig
	unit.street_parent = rig.get_parent()
	unit.street_layer = rig.collision_layer
	unit.street_mask = rig.collision_mask
	unit.street_z = rig.z_index
	rig.reparent(shop.get_node("Room"), false)
	rig.position = entry
	rig.collision_mask = shop.visitor.collision_mask
	rig.collision_layer = shop.visitor.collision_mask
	rig.z_index = shop.visitor.z_index
	shop._add_indoor_shadow(rig)
	unit.officer.start_police_duty(shop.visitor)
	game._shop_weapons().officers.append(unit.officer)
	unit.entry_step = Vector2.INF
	var side: Vector2 = shop.exit_outward.orthogonal() * (17.0 if first else -17.0)
	for offset: Vector2 in [side, -side]:
		var step: Vector2 = offset - shop.exit_outward * 10.0
		if not rig.test_move(rig.global_transform, step):
			unit.entry_step = rig.position + step
			break
	unit.search_stop = 0
	unit.last_seen_inside = Vector2.INF
	unit.sight_in = 0.0
	unit.inside_visible = false
	return true


func _search_room(unit: Unit, shop, delta: float) -> void:
	var npc := unit.officer
	var visitor: CharacterRig = shop.visitor
	unit.sight_in -= delta
	if unit.sight_in <= 0:
		unit.sight_in = 0.12
		unit.inside_visible = npc.rig.position.distance_to(visitor.position) <= SIGHT_RADIUS and Combat.sight_clear(npc.rig, visitor, visitor.collision_mask)
	if unit.inside_visible:
		escape_time = 0.0
		phase = Phase.PURSUIT
		unit.last_seen_inside = visitor.position
	if unit.entry_step.is_finite():
		var step := unit.entry_step - npc.rig.position
		if step.length() > 3.0 and not npc.rig.test_move(npc.rig.global_transform, step):
			npc.patrol_step(unit.entry_step, 90.0, delta, false, null, false, false)
			return
		unit.entry_step = Vector2.INF
	if unit.inside_visible and unit.can_shoot_on_foot(level):
		_prepare_loadout(unit, npc.rig)
		game._shop_weapons().advance_armed_guard(npc, unit, delta)
		return
	unit.lower_weapon(npc.rig)
	var points := PackedVector2Array([shop.register_area.get_center(), shop.customer_spot, shop.exit_point - shop.exit_outward * 18])
	var target: Vector2 = unit.last_seen_inside if unit.last_seen_inside.is_finite() else points[unit.search_stop]
	if not unit.inside_visible and npc.rig.position.distance_to(target) < 10:
		unit.search_stop = (unit.search_stop + 1) % points.size()
		unit.last_seen_inside = Vector2.INF
	npc.patrol_step(target, 98.0 if unit.inside_visible else 65.0, delta, unit.inside_visible, visitor if unit.inside_visible else null, unit.inside_visible, false)


func leave_shop_search(shop, door: StorefrontDoor) -> void:
	if shop.warning:
		shop.warning.advance(0, INF, INF, shop.exit_point, shop.visitor.position)
	for body in _responding_bodies:
		if is_instance_valid(body):
			body.process_mode = _responding_bodies[body]
	_responding_bodies.clear()
	for unit in units:
		unit.shop_stop = Vector2.INF
	for unit in _recovering_inside:
		_return_to_street(unit, shop, game._shop_door, false)
	_recovering_inside.clear()
	for unit in _dead_inside:
		_return_to_street(unit, shop, game._shop_door, false)
	_dead_inside.clear()
	game._shop_weapons().officers.clear()
	for unit in _inside_units:
		_return_to_street(unit, shop, door)
	_inside_units.clear()
	_peak_indoor_strength = 0


func _return_to_street(unit: Unit, shop, door: StorefrontDoor, follow_player := true) -> void:
	var npc := unit.officer
	var rig := npc.rig
	var walk_to_exit := rig.position.distance_to(shop.exit_point)
	unit.lower_weapon(rig)
	rig.reparent(unit.street_parent, false)
	rig.global_position = door.threshold_position()
	rig.collision_layer = unit.street_layer if not npc.fallen() else Combat.PRONE_LAYER
	rig.collision_mask = unit.street_mask
	rig.z_index = unit.street_z
	rig.get_node("IndoorShadow").free()
	rig.get_node("SunShadow").visible = not npc.fallen()
	rig.get_node("BodyOccluder").show()
	if not npc.fallen():
		if not units.has(unit):
			# The crew may have been reassigned during the knockout.
			unit.trip = null
			unit.passenger_seat = false
			unit.dispatched = false
			units.append(unit)
		npc.start_police_duty(game.player)
	if follow_player and not npc.fallen():
		# The room unloads with the player. Account for the officer's remaining walk
		# before making the same body visible and targetable on the street.
		unit.exit_outward = (door.threshold_position() - door.global_position).normalized()
		unit.exit_at = _elapsed + door.travel_seconds + walk_to_exit / Unit.fresh_foot_speed(level)
		rig.collision_layer = 0
		rig.collision_mask = 0
		rig.hide()
	if follow_player and phase == Phase.PURSUIT:
		_last_known = door.global_position
		escape_time = 0
	unit.street_parent = null
