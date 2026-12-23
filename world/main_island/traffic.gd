extends Node

signal signal_second(second: int)

const GunContact := preload("res://characters/npc_gun_contact.gd")
const Vehicle := preload("res://vehicles/hatchback/drivable_hatchback.gd")
const CruiserDriver := preload("res://vehicles/sheriff_cruiser/driver.gd")
const VisibleDriver := preload("res://vehicles/visible_driver.gd")
const VenueLight := preload("res://street_props/nightlife/venue_light.gd")
const Fleet := preload("res://vehicles/traffic_fleet.gd")
const CRUISER_PATH := "res://vehicles/sheriff_cruiser/SheriffCruiser.tscn"
const ARMORED_PATH := "res://vehicles/armored_cruiser/ArmoredCruiser.tscn"
const ARMORED_PERCENT := [0, 5, 15, 30, 50, 70, 90]
const LocalPath := preload("res://characters/pedestrian_path.gd")
const CROSSINGS := preload("res://world/main_island/signal_crossings.json")
const SURVEY := preload("res://world/main_island/traffic_lanes.json")
const VehicleSignal := preload("res://street_props/traffic/vehicle_signal.gd")

const AppearanceBudget := preload("res://world/main_island/appearance_budget.gd")
const SPAWN_BUDGET_USEC := 900
const CELL := 384.0
const INTERVAL := 0.4
const LOCAL_TARGET := 3
const MAX_MOVING := 6
const ENGINE_LOOP := preload("res://vehicles/hatchback/engine_drive.wav")
const MOTORCYCLE_LOOP := preload("res://vehicles/dirt_bike/single_cylinder_ride.ogg")
const HEARING_DISTANCE := 320.0
const PASS_BY_GAIN := 0.4 # About -8 dB before the CarEngine bus.
const GRIDLOCK_DELAY := 1.2
const MEETING_LOOK_AHEAD := 2.2
const MEETING_SCAN_INTERVAL := 0.1
const MEETING_BRAKE_FRACTION := 0.24
const MEETING_STEER_LEAD := 20.0
const STOPPED_PURSUIT_SPEED := 8.0

class SignalStop:
	var along: float
	var forward: Vector2
	var offset: int

class Lane:
	var stops: Array[SignalStop] = []
	var path := Curve2D.new()
	var length: float
	var junction: Vector2
	var exits: Array
	var road_edges: Vector2
	var incoming := PackedInt32Array()
	var survey_bounds := Rect2()
	var straight_origin := Vector2.ZERO
	var straight_axis := Vector2.ZERO

	func closest_offset(point: Vector2) -> float:
		if straight_axis != Vector2.ZERO:
			return clampf((point - straight_origin).dot(straight_axis), 0.0, length)
		return path.get_closest_offset(point)

class Trip:
	var taxi_route: Array[Lane] = []
	var taxi_stop := Vector2.INF
	var next_stop := 0
	var held_by_signal := false
	var yielding_to_pedestrian := false
	var lane: Lane
	var car: Vehicle
	var cruise: float
	var driver_seed: int
	var driver_look := {}
	var rider_max_health := 0
	var rider_damage := 0
	var outside := 0.0
	var deferred_drive := 0.0
	var stopped := 0.0
	var crossing := Vector2.INF
	var junction_exit: Lane
	var junction_probe_in := 0.0
	var crossing_anchor := Vector2.ZERO
	var crossing_idle := 0.0
	var gridlock_peer: Vehicle
	var reverse_left := 0.0
	var wait_left := 0.0
	var turn: Curve2D
	var bypass: Curve2D
	var oncoming: CharacterBody2D
	var reaction_left := 0.0
	var meeting_scan_in := 0.0
	var passing_path: Curve2D
	var park_after := INF # Remaining travel distance before looking for a curb.
	var pull_over: Curve2D
	var parked_by_npc := false
	var probe_in := 0.0
	var contested := false
	var claimed := false
	var engine: AudioStreamPlayer2D
	var road_speed := 0.0
	var wary_for := 0.0
	var startled_for := 0.0
	var threat_origin := Vector2.ZERO
	var fleeing_for := 0.0
	var engine_gain := 0.0
	var on_tow_duty := false
	var responding := false
	var patrolling := false
	var pursuit_speed_limit := INF
	var waiting_for_crew := false
	var adjust_stop_until := 0.0
	var response_path: LocalPath
	var response_target := Vector2.INF
	var quarry: PhysicsBody2D
	var intercept_check_in := 0.0
	var blocking := false

	func can_resolve_gridlock() -> bool:
		return not (claimed or contested or responding or waiting_for_crew or held_by_signal or yielding_to_pedestrian
				or car.player_driven or car.condition.wrecked or car.is_queued_for_deletion())

	func occupied_by_npc() -> bool:
		if claimed or contested or car.player_driven or car.is_queued_for_deletion():
			return false
		var cabin := car.driver_view as CruiserDriver
		if cabin:
			return cabin.officer != null or cabin.passenger != null
		return not (on_tow_duty and waiting_for_crew)


var _player_body: CharacterBody2D
var _player_motion := Vector2.ZERO
var _last_player_position := Vector2.ZERO
var _survey_motion := PhysicsTestMotionParameters2D.new()
var _survey_hit := PhysicsTestMotionResult2D.new()

var crosswalks: Dictionary[int, Rect2] = {}
var _signal_ids := PackedInt32Array()
var _response_signals: Dictionary[Vector2i, Array] = {}
var _crossing_cells: Dictionary[Vector2i, Array] = {}
var _occupied: Dictionary[int, Rect2] = {}
var _detour_feet: Array[Rect2] = []
var _crossing_vehicle_positions: Dictionary[int, Dictionary] = {}
var _clearance_delay: Dictionary[int, int] = {}
var signal_time := 0
var _signal_fraction := 0.0
var trips: Dictionary[Vehicle, Trip] = {}
var _lanes: Array[Lane] = []
var _stations := {}
var _rng := RandomNumberGenerator.new()
var _first := true
var _limited := AppearanceBudget.limited
var _warm_models: Array[PackedScene] = []
var _until_update := 0.0
var _last_center := Vector2.ZERO
var _spawn_candidates: Array[Array] = []
var _spawn_remaining := 0
var _spawn_attempts := 0
var _spawn_nearby := Rect2()
var _initial_spawns := false
var _last_spawn_frame := -1
@onready var _objects: Node2D = $"../Objects"
@onready var _game := get_parent()


func _enter_tree() -> void:
	add_to_group(&"island_signal_clock")


# Keep common models resident for this island, including the first response vehicle.
func prepare_models() -> void:
	_warm_models.append(load(ARMORED_PATH))
	for model: Array in Fleet.MODELS:
		if model[1] >= 2 or model[0] == CRUISER_PATH:
			_warm_models.append(load(model[0]))


func _ready() -> void:
	set_process(_limited)
	$"../Pedestrians".occupant_disembarked.connect(_carry_rider_damage)
	$"../Objects/PoloMan/TrafficListener".make_current()
	for site: Array in CROSSINGS.data:
		var size := Vector2(site[3], site[4])
		var bounds := Rect2(Vector2(site[1], site[2]) - size/2, size)
		var id := int(site[0])
		crosswalks[id] = bounds
		if id >= 0:
			_signal_ids.append(id)
			var approach := bounds.grow(200)
			var start := Vector2i((approach.position / CELL).floor())
			var end := Vector2i((approach.end / CELL).ceil())
			for y in range(start.y, end.y):
				for x in range(start.x, end.x):
					var cell := Vector2i(x, y)
					if not _response_signals.has(cell):
						_response_signals[cell] = []
					_response_signals[cell].append(id)
		var margin := _detour_zone(bounds)
		var first := Vector2i((margin.position / CELL).floor())
		var last := Vector2i((margin.end / CELL).floor())
		for y in range(first.y, last.y + 1):
			for x in range(first.x, last.x + 1):
				var cell := Vector2i(x,y)
				if not _crossing_cells.has(cell):
					_crossing_cells[cell] = []
				_crossing_cells[cell].append(id)
	for record: Array in SURVEY.data:
		var lane := Lane.new()
		lane.path.bake_interval = 24
		for xy: Array in record[0]:
			var point := Vector2(xy[0], xy[1])
			if lane.path.point_count == 0:
				lane.survey_bounds.position = point
			lane.survey_bounds = lane.survey_bounds.expand(point)
			lane.path.add_point(point)
		# Survey paths have zero handles. Allow for baked-point rounding at their edges.
		lane.survey_bounds = lane.survey_bounds.grow(0.5)
		lane.length = lane.path.get_baked_length()
		if lane.path.point_count == 2:
			lane.straight_origin = lane.path.get_point_position(0)
			lane.straight_axis = lane.straight_origin.direction_to(lane.path.get_point_position(1))
		lane.junction = Vector2(record[1][0], record[1][1])
		if record.size() > 4:
			for gate: Array in record[4]:
				var stop := SignalStop.new()
				stop.along = lane.path.get_closest_offset(Vector2(gate[0], gate[1]))
				stop.forward = lane.path.sample_baked(stop.along - 3).direction_to(lane.path.sample_baked(stop.along + 3))
				stop.offset = int(gate[2])
				lane.stops.append(stop)
		lane.exits = record[2]
		lane.road_edges = Vector2(record[3][0], record[3][1])
		_lanes.append(lane)
		var at := 100.0
		while at < lane.length - 100:
			var point := lane.path.sample_baked(at)
			var cell := Vector2i((point / CELL).floor())
			if not _stations.has(cell):
				_stations[cell] = []
			_stations[cell].append([lane, at, point])
			at += 114.0
	for index in _lanes.size():
		for exit_index: int in _lanes[index].exits:
			_lanes[exit_index].incoming.append(index)


func _physics_process(delta: float) -> void:
	var body: CharacterBody2D = _game.car if _game._driving else _game.player
	if body is Vehicle:
		_player_motion = body.velocity
	elif body == _player_body:
		_player_motion = (body.global_position - _last_player_position) / delta
	else:
		_player_motion = Vector2.ZERO
	_player_body = body if body.is_visible_in_tree() else null
	_last_player_position = body.global_position
	_refresh_crossing_occupancy()
	advance_signals(delta)
	var active_trips := trips.values()
	# Share this tick's group lookup only if a driver needs an oncoming scan.
	var road_users: Array[Node] = []
	var full_rate := Rect2()
	var tick := Engine.get_physics_frames()
	if _limited:
		var vp := get_viewport()
		full_rate = (vp.canvas_transform.affine_inverse() * vp.get_visible_rect()).grow(180.0)
	for trip: Trip in active_trips:
		if trip.contested or trip.claimed or (trip.waiting_for_crew and trip.adjust_stop_until <= 0.0):
			trip.deferred_drive = 0.0
			continue
		# Stagger distant civilian drivers. Keep all elapsed motion and sweep it
		# on the next tick. Responders, taxis and nearby cars always run in full.
		if _limited and not trip.responding and not trip.on_tow_duty and not trip.taxi_stop.is_finite() \
				and not full_rate.has_point(trip.car.global_position) and (tick + trip.driver_seed) % 2 != 0:
			trip.deferred_drive = delta
			continue
		_drive(trip, delta + trip.deferred_drive, road_users)
		trip.deferred_drive = 0.0
	_update_engines(active_trips, delta)
	_until_update -= delta
	if _until_update <= 0 or (not _limited and _spawn_remaining > 0):
		var viewport := get_viewport()
		var view := viewport.get_canvas_transform().affine_inverse() * viewport.get_visible_rect()
		if _until_update <= 0:
			_until_update = INTERVAL
			var ahead := Vector2.ZERO if _first else ((view.get_center() - _last_center) * 2.5).limit_length(320)
			_last_center = view.get_center()
			var nearby := view.grow(320).merge(Rect2(view.position + ahead, view.size).grow(320))
			_update_population(view, nearby)
			_first = false
		if not _limited:
			_advance_spawns(view)


func _process(_delta: float) -> void:
	if not is_physics_processing() or not AppearanceBudget.background_slot():
		return
	for car: Vehicle in trips:
		var trip: Trip = trips[car]
		if trip.response_path and not trip.claimed and not trip.contested:
			trip.response_path.survey(car)
	if _spawn_remaining > 0:
		var vp := get_viewport()
		_advance_spawns(vp.canvas_transform.affine_inverse() * vp.get_visible_rect())


func crossing_time(second: int, offset: int) -> int:
	return second - _clearance_delay.get(offset, 0)


func _mark_crossing(feet: Vector2, margin: float) -> void:
	var cell := Vector2i((feet / CELL).floor())
	if _crossing_cells.has(cell):
		for id: int in _crossing_cells[cell]:
			var bounds := crosswalks[id]
			if bounds.grow(margin).has_point(feet):
				_occupied[id] = bounds


func _refresh_crossing_occupancy() -> void:
	_occupied.clear()
	_detour_feet.clear()
	if not _game._driving and not _game._seated:
		_mark_crossing(_game.player.global_position, 6.0)
	for walker in $"../Pedestrians".active:
		var feet: Vector2 = walker.actor.global_position
		_mark_crossing(feet, 12.0 if walker.route.on_crossing(walker.distance) else 6.0)
		if walker.detour_end >= 0:
			_detour_feet.append(Rect2(feet - Vector2(7, 7), Vector2(14, 14)))


# Sweep the vehicle footprint along its actual course up to its braking horizon.
# The ray enters the expanded crossing when the front of the vehicle reaches it.
func _crossing_gap(car: Vehicle, bounds: Rect2, horizon: float) -> float:
	var origin := car.global_position
	if not bounds.grow(horizon + 100).has_point(origin):
		return INF
	var forward := car.velocity.normalized() if not car.velocity.is_zero_approx() else Vector2.from_angle(car._travel_angle)
	var half := Vector2(_footprint_extent(car,Vector2.RIGHT), _footprint_extent(car,Vector2.DOWN))
	var low := bounds.position - half - origin
	var high := bounds.end + half - origin
	var enter := 0.0
	var leave := horizon
	for axis in 2:
		if absf(forward[axis]) < 0.0001:
			if low[axis] > 0.0 or high[axis] < 0.0:
				return INF
		else:
			var a := low[axis] / forward[axis]
			var b := high[axis] / forward[axis]
			enter = maxf(enter, minf(a,b))
			leave = minf(leave, maxf(a,b))
	return enter if enter <= leave else INF


func _committed_to_crossing(car: Vehicle, bounds: Rect2) -> bool:
	var braking := car.velocity.length_squared() / (2.0 * car.deceleration)
	return is_finite(_crossing_gap(car, bounds, braking + car.velocity.length() / Engine.physics_ticks_per_second))


func pedestrians_may_enter(id: int) -> bool:
	if id >= 0 and not VehicleSignal.walk_open(crossing_time(signal_time, id), id):
		return false
	return _moving_traffic_clear(crosswalks[id])


func _moving_traffic_clear(bounds: Rect2) -> bool:
	for car: Vehicle in trips:
		if car.velocity.length_squared() > 1 and _committed_to_crossing(car, bounds):
			return false
	return not _game._driving or trips.has(_game.car) or _game.car.velocity.length_squared() <= 1 or not _committed_to_crossing(_game.car, bounds)


# Extend the curb along the street so a walker using a gap beside the paint
# checks the same light, at the place they actually step into traffic.
func _detour_zone(bounds: Rect2) -> Rect2:
	var pad := Vector2(160, 12) if bounds.size.y > bounds.size.x else Vector2(12, 160)
	return Rect2(bounds.position - pad, bounds.size + 2 * pad)


func detour_may_step(feet: Vector2, next: Vector2) -> bool:
	var cell := Vector2i((next / CELL).floor())
	for id: int in _crossing_cells.get(cell, []):
		var bounds := crosswalks[id]
		var axis := 1 if bounds.size.y > bounds.size.x else 0
		var zone := _detour_zone(bounds)
		if not zone.has_point(next):
			continue
		var entering := (feet[axis] <= zone.position[axis] and next[axis] > zone.position[axis]) \
				or (feet[axis] >= zone.end[axis] and next[axis] < zone.end[axis])
		if not entering:
			continue
		if id >= 0 and not VehicleSignal.walk_open(crossing_time(signal_time, id), id):
			return false
		var strip := bounds
		strip.position[1-axis] = next[1-axis] - 7
		strip.size[1-axis] = 14
		if not _moving_traffic_clear(strip):
			return false
	return true


func _yield_at_crossing(trip: Trip, delta: float) -> bool:
	var car := trip.car
	var speed := car.velocity.length()
	var braking := speed * speed / (2.0 * car.deceleration)
	var horizon := maxf(18.0, braking + speed * delta + 8.0)
	var nearest := INF
	for id: int in _occupied:
		nearest = minf(nearest, _crossing_gap(car, _occupied[id], horizon))
	for feet in _detour_feet:
		nearest = minf(nearest, _crossing_gap(car, feet, horizon))
	if not is_finite(nearest):
		return false
	# If someone steps into the road at the last moment, brake within
	# the remaining space. A car already on the stripes holds position.
	car.velocity = car.velocity.limit_length(sqrt(2.0 * car.deceleration * maxf(0.0, nearest - 4.0)))
	var previous := car.global_position
	car.drive(Vector2.ZERO, _game._map_bounds, delta)
	trip.road_speed = car.global_position.distance_to(previous) / delta
	trip.stopped = trip.stopped + delta if trip.road_speed < 1.0 else 0.0
	trip.bypass = null
	trip.yielding_to_pedestrian = true
	return true


func _vehicle_on_crossing(car: Vehicle, bounds: Rect2) -> bool:
	if not bounds.grow(100).has_point(car.position):
		return false
	var half_size := Vector2(_footprint_extent(car, Vector2.RIGHT), _footprint_extent(car, Vector2.DOWN))
	return bounds.intersects(Rect2(car.position - half_size, 2 * half_size))


func advance_signals(delta: float) -> void:
	_signal_fraction += delta
	if _signal_fraction >= 1.0:
		var seconds := floori(_signal_fraction)
		_signal_fraction -= seconds
		for i in seconds:
			advance_signal_clock()
		signal_second.emit(signal_time)


func advance_signal_clock() -> void:
	signal_time += 1
	for offset in _signal_ids:
		var t := posmod(crossing_time(signal_time, offset) + offset, VehicleSignal.CYCLE)
		var bounds := crosswalks[offset]
		if t == VehicleSignal.WALK_START:
			# Hold for moving traffic and give a newly stopped vehicle one
			# second to clear. A parked car must not hold the walk light forever.
			var previous: Dictionary = _crossing_vehicle_positions.get(offset, {})
			var present := {}
			var occupied := false
			var cars := trips.keys()
			if _game._driving and not trips.has(_game.car):
				cars.append(_game.car)
			for car: Vehicle in cars:
				if _vehicle_on_crossing(car, bounds):
					var id := car.get_instance_id()
					if car.velocity.length_squared() > 1 or car.position.distance_squared_to(previous.get(id, Vector2.INF)) > 1:
						occupied = true
					present[id] = car.position
			if occupied:
				_crossing_vehicle_positions[offset] = present
				_clearance_delay[offset] = _clearance_delay.get(offset, 0) + 1
			else:
				_crossing_vehicle_positions.erase(offset)
		elif t == 0:
			var occupied: bool = not _game._seated and not _game._driving and bounds.grow(6).has_point(_game.player.position)
			var road := _detour_zone(bounds)
			var axis := 1 if bounds.size.y > bounds.size.x else 0
			road.position[axis] = bounds.position[axis]
			road.size[axis] = bounds.size[axis]
			for walker in $"../Pedestrians".active:
				if bounds.grow(6).has_point(walker.actor.position) or (walker.detour_end >= 0 and road.has_point(walker.actor.position)):
					occupied = true
					break
			if occupied:
				_clearance_delay[offset] = _clearance_delay.get(offset, 0) + 1


# Distance from the front bumper to a closed stop line. Once a car commits
# during amber, a later red must let it finish clearing the crossing.
func _signal_distance(trip: Trip, at: float) -> float:
	while trip.next_stop < trip.lane.stops.size():
		var stop := trip.lane.stops[trip.next_stop]
		var distance := stop.along - at
		if distance > 260:
			break
		distance -= _footprint_extent(trip.car, stop.forward)
		var phase := VehicleSignal.vehicle_phase(crossing_time(signal_time, stop.offset), stop.offset)
		var braking := trip.car.velocity.length_squared() / (2.0 * trip.car.deceleration)
		if distance < -2.0 or (phase == VehicleSignal.AMBER and distance < braking and not trip.held_by_signal):
			trip.next_stop += 1
			continue
		if phase != VehicleSignal.GREEN:
			return maxf(0, distance)
		break
	return INF


func on_gunshot(at: Vector2, radius := GunContact.Combat.SHOT_RADIUS) -> void:
	for trip: Trip in trips.values():
		if trip.car.global_position.distance_squared_to(at) <= radius * radius:
			_startle_driver(trip, at, 7.0)


func _startle_driver(trip: Trip, origin: Vector2, seconds: float) -> void:
	if not trip.occupied_by_npc() or trip.responding or trip.waiting_for_crew:
		return
	if trip.fleeing_for <= 0:
		trip.startled_for = 0.35
	trip.threat_origin = origin
	trip.fleeing_for = maxf(trip.fleeing_for, seconds)
	trip.pull_over = null


func vehicles_with_targetable_drivers() -> Array[VehicleChassis]:
	var vehicles: Array[VehicleChassis] = []
	for trip: Trip in trips.values():
		if trip.car.has_targetable_driver() and trip.occupied_by_npc() and trip.car.is_visible_in_tree():
			vehicles.append(trip.car)
	return vehicles


func _carry_rider_damage(car: PhysicsBody2D, driver_seed: int, actor: CharacterRig) -> void:
	var trip: Trip = trips.get(car)
	if trip and trip.driver_seed == driver_seed and trip.rider_damage > 0:
		var combat: GunContact.Combat = actor.get_node("Combat")
		combat.health -= trip.rider_damage
		trip.rider_damage = 0


func hit_rider(car: Vehicle, attacker: CharacterRig, damage: int, gunshot: bool) -> Node:
	var trip: Trip = trips[car]
	if trip.rider_max_health == 0:
		var rng := RandomNumberGenerator.new()
		rng.seed = trip.driver_seed
		trip.rider_max_health = GunContact.Combat.roll_health(rng)
	var remaining := trip.rider_max_health - trip.rider_damage - damage
	if not GunContact.Combat.incapacitated(remaining, trip.rider_max_health, gunshot):
		if GunContact.Combat.force_gun_counter and damage > 0:
			var toward := attacker.global_position - car.global_position
			var stop := car.exit_position(attacker, _game._player_bounds, toward)
			if stop.is_finite():
				car.park()
				var defender: GunContact.Combat = _unseat_rider(trip, stop).get_node("Combat")
				defender.take_hit(attacker, damage, gunshot)
				return defender
		trip.rider_damage += damage
		if car.mounted_rig:
			car.mounted_rig.flash_on_hit()
			if not gunshot:
				car.mounted_rig.play_action_sound(GunContact.Combat.PUNCH_HIT)
		_startle_driver(trip, attacker.global_position, 7.0)
		return car

	var side := car.door_offset().normalized()
	if side.dot(car.global_position - attacker.global_position) < 0.0:
		side = -side
	var launch := side * 125.0 + car.velocity.limit_length(100.0)
	car.park()
	var exit := car.driver_fall_position(attacker, _game._player_bounds, side)
	var actor := _unseat_rider(trip, exit)
	var combat: GunContact.Combat = actor.get_node("Combat")
	combat.take_hit(attacker, damage, gunshot)
	combat.launch_fallen(car, launch, CharacterRig.EJECTION_TIME)
	return combat


func observe_driver_aim(origin: Vector2, direction: Vector2, limit: float, obstacle: Dictionary) -> Vehicle:
	var closest: Trip
	for trip: Trip in trips.values():
		var car := trip.car
		if not trip.occupied_by_npc():
			continue
		var near := car.global_position.distance_squared_to(_game.player.global_position) <= GunContact.Combat.NOTICE_RADIUS ** 2
		var sees_weapon := near and GunContact.Combat.sight_clear(car, _game.player)
		if sees_weapon:
			trip.wary_for = 0.7
		var distance := INF
		if not obstacle.is_empty() and _belongs_to(obstacle.collider, car):
			distance = origin.distance_to(obstacle.position)
		# Upper windows and exposed riders can sit above the chassis collider.
		distance = minf(distance, GunContact.sprite_contact(car.sprite, origin, direction, limit))
		var seat := car.driver_view as VisibleDriver
		if seat and seat.is_visible_in_tree():
			distance = minf(distance, GunContact.rig_contact(seat.rig, origin, direction, limit))
		if distance > limit:
			continue
		# A tall drawing can project past the wall hiding its actual occupants.
		if sees_weapon or (not near and GunContact.Combat.sight_clear(car, _game.player)):
			closest = trip
			limit = distance
	if not closest:
		return null
	_startle_driver(closest, origin, 4.0)
	return closest.car


func _drive(trip: Trip, delta: float, road_users: Array[Node] = []) -> void:
	if trip.crossing.is_finite():
		var distance := trip.car.position.distance_to(trip.crossing)
		if distance > 128.0 or (trip.crossing != trip.lane.junction and distance > 96.0):
			trip.crossing = Vector2.INF
		elif trip.car.position.distance_squared_to(trip.crossing_anchor) > 8.0 * 8.0:
			trip.crossing_anchor = trip.car.position
			trip.crossing_idle = 0.0
		else:
			trip.crossing_idle += delta
	trip.wary_for = maxf(0, trip.wary_for - delta)
	trip.fleeing_for = maxf(0, trip.fleeing_for - delta)
	if trip.startled_for > 0:
		trip.startled_for = maxf(0, trip.startled_for - delta)
		var before := trip.car.position
		trip.car.drive(Vector2.ZERO, _game._map_bounds, delta)
		trip.road_speed = trip.car.position.distance_to(before) / delta
		return
	if (not _occupied.is_empty() or not _detour_feet.is_empty()) and _yield_at_crossing(trip, delta):
		return
	trip.yielding_to_pedestrian = false
	if _player_crosses_ahead(trip):
		var before := trip.car.position
		trip.car.drive(Vector2.ZERO, _game._map_bounds, delta)
		trip.road_speed = trip.car.position.distance_to(before) / delta
		trip.yielding_to_pedestrian = true
		return
	var lane_at := 0.0
	var signal_gap := INF
	if not trip.responding and not trip.turn and not trip.pull_over:
		lane_at = trip.lane.closest_offset(trip.car.position)
		signal_gap = _signal_distance(trip, lane_at)
	trip.held_by_signal = is_finite(signal_gap)
	if trip.held_by_signal:
		if trip.crossing == trip.lane.junction:
			trip.crossing = Vector2.INF
		trip.passing_path = null
		trip.bypass = null
	elif _yield_in_gridlock(trip, delta) or _back_for_runup(trip, delta) or _avoid_oncoming(trip, delta, road_users):
		return
	if trip.responding:
		_drive_response(trip, delta)
		return
	var car := trip.car
	if trip.pull_over:
		if not trip.responding:
			_pull_over(trip, delta)
			return
		trip.pull_over = null
	var junction := trip.lane.junction
	var yield_at_junction := false
	if not trip.held_by_signal and not trip.turn and trip.crossing != junction and car.position.distance_to(junction) < 110:
		trip.junction_probe_in -= delta
		yield_at_junction = not _enter_junction(trip)
	var path := trip.turn if trip.turn else trip.lane.path
	if not trip.held_by_signal and not yield_at_junction and car.position.distance_to(path.get_point_position(path.point_count - 1)) < 7:
		if trip.turn:
			trip.turn = null
			path = trip.lane.path
		else:
			var next := trip.junction_exit if trip.junction_exit else _next_lane(trip)
			trip.junction_exit = null
			if not trip.taxi_route.is_empty() and trip.taxi_route.front() == next:
				trip.taxi_route.pop_front()
			trip.turn = _turn_between(trip.lane, next)
			trip.lane = next
			trip.next_stop = 0
			path = trip.turn
	var at := path.get_closest_offset(car.position) if trip.turn or path != trip.lane.path else lane_at
	if trip.fleeing_for <= 0 and trip.park_after <= 0 and not (trip.responding or trip.turn or trip.bypass or yield_at_junction or trip.held_by_signal):
		trip.park_after = 150
		if at > 80 and at + 210 < trip.lane.length and _parking_available(car.position):
			var curb := maxf(18, trip.lane.road_edges.y - 4)
			trip.pull_over = _bypass_curve(trip, at, curb, 80, 110, 110)
			if trip.pull_over:
				_pull_over(trip, delta)
				return
	var turning := trip.turn != null or trip.lane.length - at < 65
	var target := path.sample_baked(at + (12 if turning else 28))
	var direction := car.position.direction_to(target)
	var cruise := trip.cruise * 1.55 if trip.fleeing_for > 0 else trip.cruise
	if trip.wary_for > 0 and trip.fleeing_for <= 0:
		cruise *= 0.7
	var speed := minf(cruise, 36) if turning else cruise
	if Vector2.from_angle(car.heading * PI / 4).dot(direction) < 0.82:
		speed *= 0.45
	var taxi_final := trip.taxi_stop.is_finite() and trip.taxi_route.is_empty() and not trip.turn
	var stop_gap := car.position.distance_to(trip.taxi_stop) if taxi_final else INF
	if stop_gap < 150.0:
		var center := path.get_closest_point(trip.taxi_stop)
		var curb_target := path.sample_baked(at + 22.0) + (trip.taxi_stop - center) * (1.0 - smoothstep(24.0, 150.0, stop_gap))
		direction = car.position.direction_to(trip.taxi_stop if stop_gap < 26.0 else curb_target)
		speed = minf(speed, sqrt(2.0 * car.deceleration * maxf(0.0, stop_gap - 1.0)))
	var braking_distance := car.velocity.length_squared() / (2.0 * car.deceleration)
	trip.probe_in -= delta
	if trip.bypass and car.position.distance_to(trip.bypass.get_point_position(trip.bypass.point_count - 1)) < 8:
		trip.bypass = null
	if not trip.bypass and not yield_at_junction and not trip.held_by_signal and trip.probe_in <= 0:
		trip.probe_in = 0.24
		var probe := KinematicCollision2D.new()
		# Aim along the route even when merging from the shoulder.
		var probe_motion := path.sample_baked(at + braking_distance + 96) - car.position
		if car.test_move(car.global_transform, probe_motion, probe):
			var blocker := probe.get_collider()
			var leader := trips.get(blocker) as Trip if blocker is Vehicle else null
			var moving_car := leader != null and not leader.claimed and (leader.stopped < 2.0 or leader.held_by_signal or leader.yielding_to_pedestrian)
			if blocker != trip.oncoming and not moving_car and (not blocker is CharacterRig or trip.stopped > 0.8):
				trip.bypass = _plan_bypass(trip, at, probe.get_travel().length())
	if trip.bypass:
		var along := trip.bypass.get_closest_offset(car.position)
		target = trip.bypass.sample_baked(along + 10.0)
		direction = car.position.direction_to(target)
		speed = maxf(speed, trip.bypass.get_meta(&"impact_speed", 0.0)) if trip.bypass.has_meta(&"breakaway") else minf(speed, 34.0)
	# Recheck the actual travel direction as steering takes time to catch up.
	if trip.held_by_signal:
		speed = minf(speed, sqrt(2.0 * car.deceleration * maxf(0,signal_gap - 2.0)))
	if signal_gap <= braking_distance + 2.0 or yield_at_junction or _blocked_ahead(car, direction, braking_distance, trip.bypass):
		direction = Vector2.ZERO
		if trip.bypass and trip.stopped > 0.6 and not trip.bypass.has_meta(&"runup"):
			trip.bypass = null
	var previous := car.position
	speed = _approach_speed(trip, speed, delta)
	car.drive(direction * minf(1, speed / (car.drive_speed * car.cruise_speed_ratio)), _game._map_bounds, delta)
	trip.park_after -= car.position.distance_to(previous)
	trip.road_speed = car.position.distance_to(previous) / delta
	trip.stopped = trip.stopped + delta if trip.road_speed < 1.0 else 0.0


# Normally only one driver enters. Hand a stalled driver's reservation to a
# waiting car only if its approach, actual turn and exit are physically clear.
func _enter_junction(trip: Trip) -> bool:
	var junction := trip.lane.junction
	for owner: Trip in trips.values():
		if owner == trip or owner.claimed or owner.crossing != junction:
			continue
		var immobilized := owner.contested or owner.waiting_for_crew or owner.crossing_idle >= GRIDLOCK_DELAY
		if not immobilized or trip.junction_probe_in > 0.0:
			return false
		trip.junction_probe_in = 0.35
		if trip.car.has_node("Trailer") or trip.lane.exits.is_empty():
			return false
		if not trip.junction_exit:
			trip.junction_exit = _next_lane(trip)
		if not _junction_route_clear(trip):
			return false
		owner.crossing = Vector2.INF
		break
	trip.crossing = junction
	trip.crossing_anchor = trip.car.position
	trip.crossing_idle = 0.0
	return true


func _junction_route_clear(trip: Trip) -> bool:
	var car := trip.car
	var hull := ConvexPolygonShape2D.new()
	var query := PhysicsShapeQueryParameters2D.new()
	query.shape = hull
	query.exclude = [car.get_rid()]
	query.collision_mask = car.collision_mask
	query.margin = 2.0
	var space := car.get_world_2d().direct_space_state
	var from := car.global_position
	var heading := car.heading
	var start_hull: PackedVector2Array = car.get_node("Footprint").polygon
	var turn := _turn_between(trip.lane, trip.junction_exit)
	for path: Curve2D in [trip.lane.path, turn, trip.junction_exit.path]:
		var at := path.get_closest_offset(car.position) if path == trip.lane.path else 0.0
		var end := path.get_baked_length()
		if path == trip.junction_exit.path:
			end = minf(end, 96.0)
		while at < end:
			at = minf(at + 16.0, end)
			var target := path.sample_baked(at)
			var motion := target - from
			if motion.is_zero_approx():
				continue
			# Use the same eight projected footprints as the chassis. Include
			# both endpoints so a corner or a narrow obstacle between samples counts.
			var next_heading := posmod(roundi(motion.angle() / Vehicle.SECTOR), 8)
			var end_hull := start_hull if next_heading == heading else car.footprint_at(next_heading)
			var swept := start_hull.duplicate()
			for point in end_hull:
				swept.append(motion + point)
			heading = next_heading
			hull.points = Geometry2D.convex_hull(swept)
			query.transform = Transform2D(0, from)
			if not space.intersect_shape(query, 1).is_empty():
				return false
			from = target
			start_hull = end_hull
	return true


func _next_lane(trip: Trip) -> Lane:
	if not trip.taxi_route.is_empty():
		return trip.taxi_route.front()
	var exits := trip.lane.exits
	var next := _lanes[exits[_rng.randi_range(0, exits.size() - 1)]]
	if trip.fleeing_for > 0:
		var best := next.path.sample_baked(100).distance_squared_to(trip.threat_origin)
		for index: int in exits:
			var lane := _lanes[index]
			var distance := lane.path.sample_baked(100).distance_squared_to(trip.threat_origin)
			if distance > best:
				best = distance
				next = lane
	return next


# Sweep relative motion so a rider or walker entering from the side is seen
# before either body reaches the intersection.
func _player_crosses_ahead(trip: Trip) -> bool:
	if not is_instance_valid(_player_body) or trip.quarry == _player_body or _player_motion.length_squared() < 12.0 * 12.0:
		return false
	var car := trip.car
	var offset := _player_body.global_position - car.global_position
	var forward := Vector2.from_angle(car._travel_angle)
	if offset.length_squared() > 400.0 * 400.0 or offset.dot(forward) < 0 or absf(_player_motion.cross(forward)) < 12:
		return false
	# Opposing riders already have a steering maneuver for meeting head on.
	if _player_body is Vehicle and _player_motion.normalized().dot(forward) < -0.55:
		return false
	var speed := maxf(car.velocity.length(), minf(trip.cruise, 40.0))
	var horizon := 0.85 + speed / car.deceleration
	var motion := (forward * speed - _player_motion) * horizon
	var hit := KinematicCollision2D.new()
	return car.test_move(car.global_transform, motion, hit, 4.0) and _belongs_to(hit.get_collider(), _player_body)


func _belongs_to(body: Object, road_user: CharacterBody2D) -> bool:
	return body == road_user or (body is PhysicsBody2D and body.get_parent() == road_user)


func _road_users(tree: SceneTree, moving_only: bool) -> Array[Node]:
	var users := tree.get_nodes_in_group(Vehicle.ACTIVE_TRAFFIC if moving_only else &"drivable_vehicles")
	if is_instance_valid(_player_body) and not users.has(_player_body):
		users.append(_player_body)
	return users


func _find_oncoming(trip: Trip, road_users: Array[Node] = []) -> CharacterBody2D:
	var car := trip.car
	var forward := Vector2.from_angle(car._travel_angle)
	var first: CharacterBody2D
	var soonest := INF
	var near_corner := trip.turn != null or (trip.lane and car.position.distance_squared_to(trip.lane.junction) < 190.0 * 190.0)
	# Parked cars matter at bends and while resolving a standstill. Keep
	# that full list separate from the shared straight-road scan.
	var moving_only := _limited and is_inside_tree()
	if moving_only and (near_corner or trip.stopped >= GRIDLOCK_DELAY or trip.gridlock_peer or trip.oncoming):
		road_users = _road_users(car.get_tree(), false)
	elif road_users.is_empty():
		road_users.assign(_road_users(car.get_tree(), moving_only))
	var origin := car.global_position
	var speed := maxf(36.0, car.velocity.length())
	var world := car.get_world_2d()
	for other: CharacterBody2D in road_users:
		if other == car or (other == trip.quarry and other is Vehicle):
			continue
		var offset := other.global_position - origin
		if offset.dot(forward) <= 0:
			continue
		var velocity := _player_motion if other == _player_body else other.velocity
		# Conservative even for a moving target or a stopped car at a bend.
		var range_limit := (speed + velocity.length()) * MEETING_LOOK_AHEAD + 130.0
		if other != trip.oncoming and offset.length_squared() > range_limit * range_limit:
			continue
		if not other.is_visible_in_tree() or other.get_world_2d() != world:
			continue
		# Both drivers may already have braked in a narrow passage. Keep checking
		# for room around the same car while it still occupies the route.
		var partner := trips.get(other) as Trip if other is Vehicle else null
		var both_yielding := partner and partner.oncoming == car and partner.reaction_left <= 0.0 and not partner.passing_path
		var waiting := other == trip.oncoming and trip.reaction_left <= 0.0 and (velocity.length() < 16.0 or both_yielding)
		var stalled := not partner or partner.claimed or (partner.stopped > GRIDLOCK_DELAY and not partner.held_by_signal and not partner.yielding_to_pedestrian)
		var facing_stalled_car: bool = partner and stalled and trip.stopped >= GRIDLOCK_DELAY and offset.length_squared() < 128.0 * 128.0 and (
				Vector2.from_angle(partner.car._travel_angle).dot(offset) < 0.0)
		var stationary := velocity.length_squared() < 16.0 * 16.0 and trip.quarry != other and (
				other == _player_body or other == trip.gridlock_peer or (near_corner and stalled) or facing_stalled_car)
		if not waiting and not stationary and (velocity.length_squared() < 16.0 * 16.0 or velocity.normalized().dot(forward) > -0.55):
			continue
		# Sweep the actual hull in relative motion. A nearer solid wall shields the car.
		var relative := car.velocity - velocity
		if stationary and not waiting:
			relative = forward * maxf(car.velocity.length(), 36.0)
		if waiting:
			relative = forward * (offset.length() + 64.0) / MEETING_LOOK_AHEAD
		# Keep a confirmed threat through the small speed drop during braking.
		var horizon := minf(soonest, MEETING_LOOK_AHEAD + (0.4 if other == trip.oncoming else 0.0))
		var reach := relative.length() * horizon + 130.0
		if offset.length_squared() > reach * reach:
			continue
		var hit := KinematicCollision2D.new()
		if car.test_move(car.global_transform, relative * horizon, hit, 1.0):
			if _belongs_to(hit.get_collider(), other):
				soonest = hit.get_travel().length() / maxf(1.0, relative.length())
				first = other
	return first


func _footprint_extent(car: Vehicle, axis: Vector2) -> float:
	var extent := 0.0
	var foot: CollisionPolygon2D = car.get_node("Footprint")
	var pose := foot.global_transform
	var local_axis := Vector2(pose.x.dot(axis), pose.y.dot(axis))
	var origin := (pose.origin - car.global_position).dot(axis)
	for corner in foot.polygon:
		extent = maxf(extent, absf(corner.dot(local_axis) + origin))
	return extent


func _passing_speed(trip: Trip) -> float:
	var desired := trip.car.drive_speed if trip.responding else trip.cruise
	desired = minf(desired, trip.pursuit_speed_limit)
	return minf(desired * 0.76, trip.car.drive_speed * trip.car.cruise_speed_ratio)


# Ease off the throttle while confirming the threat, before turning the wheel.
func _approach_speed(trip: Trip, speed: float, delta: float) -> float:
	if is_instance_valid(trip.oncoming) and trip.reaction_left > 0.0:
		var eased := trip.car.velocity.length() - trip.car.deceleration * MEETING_BRAKE_FRACTION * delta
		return minf(speed, maxf(_passing_speed(trip), eased))
	return speed


func _passing_path(trip: Trip) -> Curve2D:
	var car := trip.car
	var other := trip.oncoming
	var forward := Vector2.from_angle(car._travel_angle)
	var right := -forward.orthogonal()
	var offset := other.global_position - car.global_position
	var gap := offset.dot(forward)
	var width := _footprint_extent(car, right) + (_footprint_extent(other, right) if other is Vehicle else 7.0) + 14.0
	var velocity := _player_motion if other == _player_body else other.velocity
	var speed := _passing_speed(trip)
	var meet_in := gap / maxf(1.0, speed - velocity.dot(forward))
	var lateral := clampf((offset + velocity * meet_in).dot(right), -width, width)
	var clear_length := _footprint_extent(car, forward) + (_footprint_extent(other, forward) if other is Vehicle else 7.0) + 8.0
	var contact_in := maxf(0.0, gap - clear_length) / maxf(1.0, speed - velocity.dot(forward))
	var ramp := clampf(speed * contact_in * 0.88, 32.0, 100.0)
	var past := maxf(ramp + 50.0, speed * meet_in + clear_length)
	var partner := trips.get(other) as Trip if other is Vehicle else null
	var extent := car.body_extents[car.heading]
	var bounds := Rect2(_game._map_bounds.position + extent, _game._map_bounds.size - 2.0 * extent)
	var fallback: Curve2D
	for side: float in [1.0, -1.0]:
		var shift := right * (lateral + side * width)
		var entry := car.global_position + forward * ramp + shift
		var exit := car.global_position + forward * past + shift
		if partner and partner.passing_path:
			var partner_exit := partner.passing_path.get_point_position(2)
			if absf((partner_exit - exit).dot(right)) < width:
				continue
		if not bounds.has_point(entry) or not bounds.has_point(exit):
			continue
		var path := Curve2D.new()
		var handle := forward * ramp / 3.0
		path.add_point(car.global_position, Vector2.ZERO, handle)
		path.add_point(entry, -handle)
		path.add_point(exit)
		if _clear_passing_curve(car, path, bounds, 0.0 if fallback else car.drive_speed * car.cruise_speed_ratio):
			if not path.has_meta(&"breakaway"):
				return path
			fallback = path
	return fallback


func _clear_passing_curve(car: Vehicle, path: Curve2D, bounds: Rect2, speed: float) -> bool:
	var ignored: Array[RID] = []
	var pose := car.global_transform
	var entry := path.get_point_position(1)
	for point in path.get_baked_points():
		if not bounds.has_point(point) or _detour_blocked(car, pose, point - pose.origin, speed, ignored, 3.0, path):
			return false
		pose.origin = point
		# The final segment has no handles. Sweep the hull once along the
		# entire straight, including any breakable props in travel order.
		if point == entry:
			var exit := path.get_point_position(2)
			if not bounds.has_point(exit) or _detour_blocked(car, pose, exit - entry, speed, ignored, 3.0, path):
				return false
			break
	if not ignored.is_empty():
		path.set_meta(&"breakaway", ignored)
	return true


# Join the live route with its own tangent, once the oncoming car has passed.
func _append_merge(trip: Trip) -> void:
	var path := trip.passing_path
	var exit := path.get_point_position(2)
	var forward := path.get_point_position(1).direction_to(exit)
	var length := clampf(_passing_speed(trip) * 1.8, 90.0, 170.0)
	var finish := exit + forward * length
	var tangent := forward
	if trip.responding and trip.response_target.is_finite():
		tangent = exit.direction_to(trip.response_target)
		finish = exit + (trip.response_target - exit).limit_length(length)
	elif trip.lane:
		var route := trip.turn if trip.turn else trip.lane.path
		var at := route.get_closest_offset(exit)
		# The detour can carry the front of the car past the junction. Join
		# the outgoing lane instead of steering back to the blocked endpoint.
		if at >= route.get_baked_length() - 8:
			if trip.turn:
				trip.turn = null
			elif not trip.lane.exits.is_empty() and trip.next_stop == trip.lane.stops.size():
				trip.lane = trip.junction_exit if trip.junction_exit else _next_lane(trip)
				trip.junction_exit = null
				trip.next_stop = 0
			route = trip.lane.path
			at = route.get_closest_offset(exit)
		at = minf(at + length, route.get_baked_length())
		finish = route.sample_baked(at)
		tangent = route.sample_baked(maxf(0.0, at - 4.0)).direction_to(finish)
	var handle := minf(length, exit.distance_to(finish)) / 3.0
	if forward.dot(tangent) < 0.6:
		path.set_meta(&"corner", true)
	path.set_point_out(2, forward * handle)
	path.add_point(finish, -tangent * handle)


# Blend into the ordinary driver's lookahead before handing back steering.
func _meeting_target(trip: Trip, along: float, remaining: float) -> Vector2:
	var car := trip.car
	var path := trip.passing_path
	var target := path.sample_baked(along + MEETING_STEER_LEAD)
	if path.point_count == 3 or remaining >= MEETING_STEER_LEAD:
		return target
	var resume := trip.response_target
	if not trip.responding:
		var route := trip.turn if trip.turn else trip.lane.path
		var at := route.get_closest_offset(car.position)
		var ahead := 12.0 if trip.turn or trip.lane.length - at < 65.0 else 28.0
		resume = route.sample_baked(at + ahead)
	if not resume.is_finite():
		return Vector2.INF
	var direction := car.global_position.direction_to(resume)
	var lined_up := absf(angle_difference(car._travel_angle, direction.angle())) < deg_to_rad(0.65)
	if remaining < 1.5 and (lined_up or car.global_position.distance_to(resume) < 8.0):
		return Vector2.INF
	var blend := 1.0 - smoothstep(0.0, MEETING_STEER_LEAD, remaining)
	return target.lerp(car.global_position + direction * MEETING_STEER_LEAD, blend)


# A clear rear today can cross another driver's lane halfway through the
# reverse. Keep the projected path of moving traffic free for the maneuver.
func _can_reverse_in_traffic(driver: Trip, distance: float) -> bool:
	var car := driver.car
	if car.has_node("Trailer") or not _rear_clear(car, distance):
		return false
	var rear_motion := -Vector2.from_angle(car._travel_angle) * distance
	for other: Trip in trips.values():
		if other == driver or other.car.velocity.length_squared() < 16.0:
			continue
		var travel := other.car.velocity * (distance / Vehicle.REVERSE_SPEED)
		if car.position.distance_to(other.car.position) > distance + travel.length() + 128.0:
			continue
		var closest := Geometry2D.get_closest_points_between_segments(car.position, car.position + rear_motion,
				other.car.position, other.car.position + travel)
		var gap := closest[0].distance_to(closest[1])
		var axis := closest[0].direction_to(closest[1])
		if gap <= 3.0 + _footprint_extent(car, axis) + _footprint_extent(other.car, axis):
			return false
	return true


# Assign one reversing driver for the pair, even if the preferred car has a
# blocked rear. The other driver keeps its nose still until space opens up.
func _start_gridlock_yield(trip: Trip) -> void:
	var peer := trips.get(trip.oncoming) as Trip if trip.oncoming is Vehicle else null
	if not peer or peer.stopped < GRIDLOCK_DELAY or peer.passing_path:
		return
	if is_instance_valid(peer.gridlock_peer) or is_instance_valid(trip.gridlock_peer):
		return
	if not peer.can_resolve_gridlock() or not trip.can_resolve_gridlock():
		return
	var nose := Vector2.from_angle(trip.car._travel_angle)
	var hit := KinematicCollision2D.new()
	if not trip.car.test_move(trip.car.global_transform, nose * 14.0, hit, 1.0, true) or not _belongs_to(hit.get_collider(), peer.car):
		return
	if peer.oncoming != trip.car:
		# A car steering back onto its lane can be blocked sideways, outside
		# its forward meeting scan. Confirm that its intended motion hits us.
		var route := peer.turn if peer.turn else peer.lane.path
		var at := route.get_closest_offset(peer.car.position)
		var intended := peer.car.position.direction_to(route.sample_baked(at + 12.0))
		if not peer.car.test_move(peer.car.global_transform, intended * 16.0, hit, 1.0, true) or not _belongs_to(hit.get_collider(), trip.car):
			return
	var preferred := trip if trip.car.get_instance_id() > peer.car.get_instance_id() else peer
	if trip.crossing.is_finite() != peer.crossing.is_finite():
		preferred = peer if trip.crossing.is_finite() else trip
	var alternate := peer if preferred == trip else trip
	for distance: float in [96.0, 56.0]:
		for driver: Trip in [preferred, alternate]:
			if not _can_reverse_in_traffic(driver, distance):
				continue
			trip.gridlock_peer = peer.car
			peer.gridlock_peer = trip.car
			var waiting := peer if driver == trip else trip
			waiting.wait_left = 0.0
			waiting.reverse_left = 0.0
			driver.reverse_left = distance
			driver.wait_left = 4.0
			driver.bypass = null
			return


func _yield_in_gridlock(trip: Trip, delta: float) -> bool:
	if not is_instance_valid(trip.gridlock_peer):
		return false
	var peer := trips.get(trip.gridlock_peer) as Trip
	var car := trip.car
	if not peer or peer.gridlock_peer != car or not peer.can_resolve_gridlock():
		trip.gridlock_peer = null
		return false
	if trip.wait_left <= 0.0:
		# Let the priority car go as soon as the other driver's reverse ends.
		if peer.reverse_left <= 0.0:
			return false
	elif trip.reverse_left > 0.0:
		if _rear_clear(car, trip.reverse_left):
			var before := car.position
			car.back_up(_game._map_bounds, trip.reverse_left, delta)
			var moved := car.position.distance_to(before)
			trip.road_speed = moved / delta
			trip.stopped = 0.0
			trip.reverse_left = maxf(0, trip.reverse_left - moved)
			if moved > 0.001 and trip.reverse_left > 0.1:
				return true
		trip.reverse_left = 0.0
		car.velocity = Vector2.ZERO
	else:
		trip.wait_left -= delta
		var ahead := Vector2.from_angle(car._travel_angle).dot(peer.car.position - car.position)
		if ahead < 0.0 or trip.wait_left <= 0.0:
			trip.gridlock_peer = null
			trip.meeting_scan_in = 0.0
			return false
	car.drive(Vector2.ZERO, _game._map_bounds, delta)
	trip.road_speed = 0.0
	trip.stopped += delta
	return true


func _avoid_oncoming(trip: Trip, delta: float, road_users: Array[Node] = []) -> bool:
	var car := trip.car
	if not trip.passing_path:
		trip.meeting_scan_in -= delta
		trip.reaction_left -= delta
		if trip.meeting_scan_in <= 0.0:
			trip.meeting_scan_in = MEETING_SCAN_INTERVAL
			var other := _find_oncoming(trip, road_users)
			if other != trip.oncoming:
				trip.oncoming = other
				trip.reaction_left = 0.30 + (trip.driver_seed % 221) * 0.001
			if other and trip.reaction_left > 0.0:
				trip.meeting_scan_in = minf(trip.meeting_scan_in, trip.reaction_left)
			elif other:
				trip.passing_path = _passing_path(trip)
				if not trip.passing_path and trip.stopped >= GRIDLOCK_DELAY and not trip.responding:
					_start_gridlock_yield(trip)
				if trip.passing_path:
					trip.bypass = null
					trip.pull_over = null
		if not is_instance_valid(trip.oncoming) or trip.reaction_left > 0.0:
			return false
	var movement := Vector2.ZERO
	if trip.passing_path:
		var path := trip.passing_path
		var along := path.get_closest_offset(car.global_position)
		if path.point_count == 3 and path.get_baked_length() - along < 24.0:
			_append_merge(trip)
		var remaining := path.get_baked_length() - along
		var target := _meeting_target(trip, along, remaining)
		if not target.is_finite():
			trip.passing_path = null
			trip.oncoming = null
			trip.meeting_scan_in = 0.0
			return false
		var desired := car.global_position.direction_to(target)
		var error := angle_difference(car._travel_angle, desired.angle())
		var rate := 1.55 if path.point_count == 3 else 0.85
		var turn := clampf(error * (1.0 - exp(-8.0 * delta)), -rate * delta, rate * delta)
		var direction := Vector2.from_angle(car._travel_angle + turn)
		var braking := car.velocity.length_squared() / (2.0 * car.deceleration)
		if not _blocked_ahead(car, direction, braking, path):
			var speed := _passing_speed(trip)
			if path.point_count == 4:
				var cruise := car.drive_speed if trip.responding else trip.cruise
				cruise = minf(cruise, trip.pursuit_speed_limit)
				speed = lerpf(speed, cruise, 1.0 - smoothstep(0.0, 55.0, remaining))
			if path.has_meta(&"corner"):
				speed = minf(speed, 36.0)
			speed = maxf(speed, path.get_meta(&"impact_speed", 0.0))
			speed = maxf(speed, car.velocity.length() - car.deceleration * MEETING_BRAKE_FRACTION * delta)
			speed = minf(speed, trip.pursuit_speed_limit)
			var top := car.drive_speed if trip.responding else car.drive_speed * car.cruise_speed_ratio
			movement = direction * minf(1.0, speed / top)
		elif trip.stopped > 0.4 and not path.has_meta(&"runup"):
			trip.passing_path = null
			trip.meeting_scan_in = 0.0
	var before := car.position
	car.drive(movement, _game._map_bounds, delta, trip.responding)
	trip.road_speed = car.position.distance_to(before) / delta
	trip.stopped = trip.stopped + delta if trip.road_speed < 1.0 else 0.0
	trip.park_after -= car.position.distance_to(before)
	return true


# The emergency destination is not a traffic lane. When a local detour
# would take it away from the jam, prefer a physically clearable approach.
func _tow_step(trip: Trip, target: Vector2, delta: float) -> Vector2:
	var car := trip.car
	if trip.bypass and car.position.distance_to(trip.bypass.get_point_position(1)) < 10:
		trip.bypass = null
	trip.probe_in -= delta
	if not trip.bypass and trip.probe_in <= 0:
		trip.probe_in = 0.8
		var motion := (target - car.position).limit_length(LocalPath.LOOK_AHEAD)
		var path := Curve2D.new()
		var props: Array[RID] = []
		if not _detour_blocked(car, car.global_transform, motion, 82.0, props, 1.0, path) and not props.is_empty():
			path.add_point(car.position)
			path.add_point(car.position + motion)
			path.set_meta(&"breakaway", props)
			trip.bypass = path
	if trip.bypass:
		var direction := car.position.direction_to(trip.bypass.get_point_position(1))
		var braking := car.velocity.length_squared() / (2 * car.deceleration)
		if not _blocked_ahead(car, direction, braking, trip.bypass):
			return direction
		if not trip.bypass.has_meta(&"runup"):
			trip.bypass = null
		return Vector2.ZERO
	return trip.response_path.next_step(car, target, delta, null).normalized()


func update_pursuit(trip: Trip, suspect: PhysicsBody2D, last_known: Vector2, delta: float) -> void:
	if trip.quarry != suspect:
		trip.intercept_check_in = 0.0
		trip.blocking = false
	trip.quarry = suspect
	var vehicle := suspect as Vehicle
	if not vehicle:
		trip.response_target = last_known
		return
	trip.intercept_check_in -= delta
	if trip.intercept_check_in > 0:
		return
	trip.intercept_check_in = 0.1
	var speed := vehicle.velocity.length()
	var car := trip.car
	var offset := car.global_position - vehicle.global_position
	if speed <= STOPPED_PURSUIT_SPEED:
		var approach := offset.normalized()
		var stand_off := _footprint_extent(vehicle, approach) + _footprint_extent(car, approach) + 12.0
		trip.response_target = vehicle.global_position + offset.limit_length(stand_off)
		trip.blocking = false
		return
	var forward := vehicle.velocity / speed
	var side := forward.orthogonal()
	var clearance := _footprint_extent(vehicle, forward) + _footprint_extent(car, forward)
	var width := _footprint_extent(vehicle, side) + _footprint_extent(car, side)
	var lead := clearance + 12.0 + speed * 0.65
	if trip.blocking:
		# Keep the stop fixed while it still covers the player's path.
		var remaining := trip.response_target - vehicle.global_position
		var ahead := remaining.dot(forward)
		# An impact can deflect the suspect's velocity while the two hulls still touch.
		var holding_contact := (offset.length_squared() <= (clearance + 10.0) ** 2
				and car.global_position.distance_squared_to(trip.response_target) < 20.0 ** 2)
		if holding_contact or (ahead >= 0 and ahead <= lead + 180.0 and absf(remaining.dot(side)) < width * 0.7):
			return
		trip.blocking = false
	var along := offset.dot(forward)
	var target: Vector2
	if along >= lead or (along >= clearance and absf(offset.dot(side)) < width * 0.5):
		# Merge ahead and brake. A cruiser already waiting ahead holds its ground.
		var merge_run := maxf(car.velocity.dot(forward) * 0.35, absf(offset.dot(side)) * 3.0)
		target = vehicle.global_position + forward * clampf(along + merge_run, clearance + 4.0, lead + 150.0)
		trip.blocking = true
	else:
		# When behind, move sideways before passing the rear bumper.
		var lateral := offset.dot(side)
		var pass_side := signf(lateral)
		if absf(lateral) <= 4.0:
			pass_side = 1.0 if trip.driver_seed % 2 == 0 else -1.0
		var advance := clampf(along + 90.0, -clearance - 36.0, lead + 80.0)
		target = vehicle.global_position + forward * advance + side * pass_side * (width + 18.0)
	var extent := car.body_extents[car.heading]
	trip.response_target = target.clamp(_game._map_bounds.position + extent, _game._map_bounds.end - extent)


func _drive_response(trip: Trip, delta: float) -> void:
	var car := trip.car
	var previous := car.position
	var target := trip.response_target
	var direction := Vector2.ZERO
	if target.is_finite() and previous.distance_to(target) > 8:
		var toward := target - previous
		var ahead := KinematicCollision2D.new()
		if trip.on_tow_duty:
			direction = _tow_step(trip, target, delta)
		elif trip.quarry is Vehicle or _game._shop:
			direction = trip.response_path.next_step(car, target, delta, null).normalized()
		elif car.test_move(car.global_transform, toward.limit_length(LocalPath.LOOK_AHEAD), ahead) and ahead.get_collider() is Vehicle:
			direction = toward.normalized()
		else:
			direction = trip.response_path.next_step(car, target, delta, trip.quarry).normalized()
	if not direction.is_zero_approx():
		var cell := Vector2i((previous / CELL).floor())
		for offset: int in _response_signals.get(cell, []):
			var bounds := crosswalks[offset]
			if not bounds.grow(200).has_point(previous):
				continue
			if VehicleSignal.vehicle_phase(crossing_time(signal_time, offset), offset) == VehicleSignal.GREEN:
				continue
			# A dispatched car already over the line must finish clearing the stripes.
			if _vehicle_on_crossing(car, bounds):
				continue
			var lead := _footprint_extent(car, direction) + car.velocity.length_squared() / (2 * car.deceleration) + 8
			var nearest := Geometry2D.get_closest_point_to_segment(bounds.get_center(), previous, previous + direction * lead)
			if bounds.has_point(nearest):
				trip.held_by_signal = trip.on_tow_duty
				direction = Vector2.ZERO
				break
	# Give crossing pedestrians braking distance along the actual heading while steering.
	if not car.velocity.is_zero_approx():
		var distance := car.velocity.length_squared() / (2.0 * car.deceleration) + 8.0
		var probe := KinematicCollision2D.new()
		if car.test_move(car.global_transform, car.velocity.normalized() * distance, probe) and probe.get_collider() is CharacterRig:
			direction *= 0.18 if absf(direction.cross(car.velocity.normalized())) > 0.35 else 0.0
	var top := trip.cruise if trip.patrolling else car.drive_speed
	if is_finite(trip.pursuit_speed_limit):
		top = trip.pursuit_speed_limit
	var stopped_quarry: bool = trip.quarry is Vehicle and trip.quarry.velocity.length_squared() <= STOPPED_PURSUIT_SPEED ** 2
	if trip.blocking or stopped_quarry or trip.on_tow_duty:
		var stopping_speed := sqrt(2.0 * car.deceleration * maxf(0.0, previous.distance_to(target) - 6.0))
		top = minf(82.0 if trip.on_tow_duty else top, stopping_speed)
	car.drive(direction * (_approach_speed(trip, top, delta) / car.drive_speed), _game._map_bounds, delta, true)
	trip.road_speed = car.position.distance_to(previous) / delta
	trip.stopped = trip.stopped + delta if trip.road_speed < 1.0 else 0.0


func assign_response(trip: Trip, destination: Vector2, patrol := false) -> void:
	trip.gridlock_peer = null
	trip.junction_exit = null
	trip.fleeing_for = 0.0
	trip.startled_for = 0.0
	trip.passing_path = null
	trip.oncoming = null
	trip.meeting_scan_in = 0.0
	trip.responding = true
	trip.patrolling = patrol
	trip.adjust_stop_until = 0.0
	trip.pursuit_speed_limit = INF
	trip.response_path = LocalPath.new(36, 16)
	trip.response_path.split_over_frames = _limited and is_inside_tree()
	trip.response_target = destination
	trip.quarry = null
	trip.blocking = false
	trip.crossing = Vector2.INF
	trip.bypass = null
	trip.pull_over = null
	trip.turn = null
	trip.stopped = 0
	trip.car.emergency_response = not trip.claimed and not patrol
	if trip.car.driver_view is CruiserDriver:
		trip.car.get_node("Sprite/Beacon").set_active(trip.car.driver_view.visible, trip.car.emergency_response)


func release_response(trip: Trip) -> void:
	trip.passing_path = null
	trip.oncoming = null
	trip.meeting_scan_in = 0.0
	trip.responding = false
	trip.patrolling = false
	trip.adjust_stop_until = 0.0
	trip.pursuit_speed_limit = INF
	trip.waiting_for_crew = false
	trip.response_path = null
	trip.quarry = null
	trip.blocking = false
	if not is_instance_valid(trip.car):
		return
	trip.car.emergency_response = false
	if trip.car.driver_view is CruiserDriver:
		trip.car.get_node("Sprite/Beacon").set_active(trip.car.driver_view.visible)
	if not trip.claimed:
		trip.lane = _nearest_lane(trip.car.position)
		trip.next_stop = 0


func _nearest_lane(point: Vector2) -> Lane:
	var roads := _nearest_lanes(point, 1)
	return roads[0] if not roads.is_empty() else null


func _nearest_lanes(destination: Vector2, limit: int) -> Array[Lane]:
	var roads: Array[Lane] = []
	var distances := PackedFloat64Array()
	for lane in _lanes:
		if roads.size() == limit and lane.survey_bounds.has_area():
			var closest := destination.clamp(lane.survey_bounds.position, lane.survey_bounds.end)
			if destination.distance_squared_to(closest) > distances[limit - 1]:
				continue
		var distance := destination.distance_squared_to(lane.path.get_closest_point(destination))
		var rank := distances.bsearch(distance, false)
		if rank >= limit:
			continue
		roads.insert(rank, lane)
		distances.insert(rank, distance)
		if roads.size() > limit:
			roads.resize(limit)
			distances.resize(limit)
	return roads


func _parking_available(point: Vector2, spacing := 220.0) -> bool:
	for bounds: Rect2 in crosswalks.values():
		if bounds.grow(180).has_point(point):
			return false
	for other: Trip in trips.values():
		if (other.parked_by_npc or other.pull_over) and other.car.position.distance_squared_to(point) < spacing * spacing:
			return false
	return true


func _pull_over(trip: Trip, delta: float) -> void:
	var car := trip.car
	var path := trip.pull_over
	var destination := path.get_point_position(path.point_count - 1)
	var remaining := car.position.distance_to(destination)
	var direction := Vector2.ZERO
	if remaining > 4:
		var target := path.sample_baked(path.get_closest_offset(car.position) + 16)
		direction = car.position.direction_to(target)
		var stop_distance := car.velocity.length_squared() / (2 * car.deceleration)
		if car.test_move(car.global_transform, direction * (stop_distance + 5)):
			direction = Vector2.ZERO
	var speed := minf(32, sqrt(2 * car.deceleration * remaining))
	var previous := car.position
	speed = _approach_speed(trip, speed, delta)
	car.drive(direction * minf(1, speed / (car.drive_speed * car.cruise_speed_ratio)), _game._map_bounds, delta)
	trip.road_speed = car.position.distance_to(previous) / delta
	trip.stopped = trip.stopped + delta if trip.road_speed < 1 else 0.0
	if remaining <= 5 and car.velocity.is_zero_approx():
		var curb_side := Vector2.from_angle(car.heading * PI / 4 + PI / 2)
		var exit := car.exit_position(_game.player, _game._player_bounds, curb_side)
		var crowd := $"../Pedestrians"
		if exit.is_finite() and crowd.active.size() < crowd.MAX_ACTIVE and crowd._clear(exit):
			car.park()
			car.show_driver(false)
			if not trip.driver_look.is_empty():
				car.set_driver_look({})
			trip.claimed = true
			trip.parked_by_npc = true
			trip.pull_over = null
			trip.crossing = Vector2.INF
			crowd.disembark_driver(exit, car, trip.driver_seed, trip.driver_look)
			return
	# If the approach or both doors stay blocked, continue the trip and try later.
	if trip.stopped > 2.0:
		trip.pull_over = null
		trip.park_after = 180


# Sweep the car through the departure, passing and merging segments before committing.
func _plan_bypass(trip: Trip, at: float, clearance: float) -> Curve2D:
	var route := trip.turn if trip.turn else trip.lane.path
	var remaining := route.get_baked_length() - at
	var top := trip.car.drive_speed * trip.car.cruise_speed_ratio
	var ramp := clampf(clearance - 10.0, 6.0, 60.0)
	# The current lane is also a candidate. Check the exit beyond the prop
	# before letting the driver commit to breaking anything.
	var reach := minf(remaining, clearance + 108)
	if reach < 1:
		return null
	var fallback := _bypass_curve(trip, at, 0.0, ramp, reach, reach, top)
	if fallback and not fallback.has_meta(&"breakaway"):
		return fallback
	for extra: float in [48.0, 96.0, 160.0]:
		var pass_end := clearance + extra
		var merge_end := minf(pass_end + 56.0, remaining)
		if merge_end <= pass_end + 12:
			break
		for offset: float in [20.0, 36.0, 52.0, 68.0, 92.0, 124.0, 156.0]:
			for side: float in [1.0, -1.0]:
				var survey_speed := 0.0 if fallback and fallback.get_meta(&"breakaway").size() == 1 else top
				var candidate := _bypass_curve(trip, at, offset * side, ramp, pass_end, merge_end, survey_speed)
				if not candidate:
					continue
				if not candidate.has_meta(&"breakaway"):
					return candidate
				if not fallback or candidate.get_meta(&"breakaway").size() < fallback.get_meta(&"breakaway").size():
					fallback = candidate
	return fallback


func _bypass_curve(trip: Trip, at: float, offset: float, ramp: float, pass_end: float, merge_end: float, speed := 0.0) -> Curve2D:
	var ignored: Array[RID] = []
	var candidate := Curve2D.new()
	candidate.add_point(trip.car.position)
	var from := trip.car.global_transform
	var route := trip.turn if trip.turn else trip.lane.path
	var origin := route.sample_baked(at)
	var tangent_at_start := origin.direction_to(route.sample_baked(at + 1))
	var start_offset := (from.origin - origin).dot(-tangent_at_start.orthogonal())
	var distance := 0.0
	while distance < merge_end:
		distance = minf(distance + 10.0, merge_end)
		var point := route.sample_baked(at + distance)
		var tangent := route.sample_baked(at + distance - 1).direction_to(point)
		var shift := lerpf(start_offset, offset, smoothstep(0, ramp, distance))
		if merge_end > pass_end:
			shift *= 1 - smoothstep(pass_end, merge_end, distance)
		point -= tangent.orthogonal() * shift
		var motion := point - candidate.get_point_position(candidate.point_count - 1)
		if not _game._map_bounds.has_point(point) or _detour_blocked(trip.car, from, motion, speed, ignored, 2.0, candidate):
			return null
		from.origin += motion
		candidate.add_point(point)
	if not ignored.is_empty():
		candidate.set_meta(&"breakaway", ignored)
	return candidate


# Only the survey excludes a prop. Actual driving always uses the full hull
# and the normal impact response, including momentum loss and persistent damage.
func _detour_blocked(car: Vehicle, pose: Transform2D, motion: Vector2, speed: float,
		ignored: Array[RID], margin: float, path: Curve2D = null, driving := false) -> bool:
	if motion.is_zero_approx():
		return false
	if speed <= 0:
		return car.test_move(pose, motion, null, margin, true)
	_survey_motion.from = pose
	_survey_motion.motion = motion
	_survey_motion.margin = margin
	_survey_motion.recovery_as_collision = true
	_survey_motion.exclude_bodies = ignored
	while PhysicsServer2D.body_test_motion(car.get_rid(), _survey_motion, _survey_hit):
		var direction := motion.normalized()
		var rid := _survey_hit.get_collider_rid()
		var normal_fraction := -direction.dot(_survey_hit.get_collision_normal())
		if normal_fraction <= 0.001 or (driving and not path.get_meta(&"breakaway").has(rid)):
			return true
		var strength := Vehicle.PropBreakage.traffic_break_strength(_survey_hit.get_collider(), direction)
		var needed := strength / (normal_fraction * sqrt(car._mass))
		var available := speed
		if driving:
			available = minf(speed, sqrt(car.velocity.length_squared() + 2.0 * car.acceleration * _survey_hit.get_travel().length()))
		if needed > available:
			if driving and needed <= speed and car.velocity.length_squared() < 1.0 and not car.has_node("Trailer"):
				var runway := speed * speed / (2.0 * car.acceleration) + 6.0
				path.set_meta(&"runup", maxf(0, runway - _survey_hit.get_travel().length()))
			return true
		if path and not driving:
			path.set_meta(&"impact_speed", maxf(path.get_meta(&"impact_speed", 0.0), minf(speed, needed * 1.12)))
		ignored.append(rid)
		_survey_motion.exclude_bodies = ignored
	return false


func _blocked_ahead(car: Vehicle, direction: Vector2, braking: float, path: Curve2D) -> bool:
	var intended := direction * (braking + 6.0)
	var actual := car.velocity.normalized() * (braking + 4.0)
	if not path or not path.has_meta(&"breakaway"):
		if car.test_move(car.global_transform, intended):
			return true
		# The longer forward sweep already includes the shorter one on straight lanes.
		return not actual.is_zero_approx() and not direction.is_equal_approx(car.velocity.normalized()) and car.test_move(car.global_transform, actual)
	var ignored: Array[RID] = []
	var speed := maxf(car.velocity.length(), path.get_meta(&"impact_speed"))
	if _detour_blocked(car, car.global_transform, intended, speed, ignored, 0.08, path, true):
		return true
	ignored.clear()
	return _detour_blocked(car, car.global_transform, actual, speed, ignored, 0.08, path, true)


func _rear_clear(car: Vehicle, distance: float) -> bool:
	var rear := -Vector2.from_angle(car._travel_angle)
	var extent := car.body_extents[car.heading]
	var end := car.position + rear * distance
	return _game._map_bounds.encloses(Rect2(end - extent, extent * 2)) and not car.test_move(car.global_transform, rear * (distance + 2))


# A driver stopped at the prop may lack even a few pixels of run-up. Check
# the whole space behind the car again each tick, including new road users.
func _back_for_runup(trip: Trip, delta: float) -> bool:
	var path := trip.passing_path if trip.passing_path else trip.bypass
	if not path or not path.has_meta(&"runup"):
		return false
	var remaining: float = path.get_meta(&"runup")
	var car := trip.car
	if not _rear_clear(car, remaining):
		trip.passing_path = null
		trip.bypass = null
		trip.probe_in = 0.5
		car.velocity = Vector2.ZERO
		trip.road_speed = 0.0
		trip.stopped += delta
		return true
	var before := car.position
	car.back_up(_game._map_bounds, remaining, delta)
	var moved := car.position.distance_to(before)
	trip.road_speed = moved / delta
	trip.stopped = 0.0
	if moved < 0.001 or remaining - moved < 0.1:
		path.remove_meta(&"runup")
		car.velocity = Vector2.ZERO
	else:
		path.set_meta(&"runup", remaining - moved)
	return true


func _update_engines(active_trips: Array, delta: float) -> void:
	var listener: Vector2 = _game.player.global_position
	var blend := 1.0 - exp(-delta / 0.12)
	var total_gain := 0.0
	for trip: Trip in active_trips:
		if not trip.engine:
			continue
		var target := 0.0
		if not trip.claimed and not trip.contested:
			var distance := listener.distance_to(trip.car.global_position)
			target = (1.0 - smoothstep(24.0, HEARING_DISTANCE, distance)) * smoothstep(0.0, 50.0, trip.road_speed)
		trip.engine_gain = lerpf(trip.engine_gain, target, blend)
		total_gain += trip.engine_gain

	# Even bumper to bumper, the whole street gets at most one close engine's gain.
	var level := PASS_BY_GAIN / maxf(1.0, total_gain)
	for trip: Trip in active_trips:
		var voice := trip.engine
		if not voice:
			continue
		if trip.engine_gain < 0.002:
			if voice.playing:
				voice.stop()
			continue
		voice.volume_linear = trip.engine_gain * level
		var pitch := lerpf(0.76, 1.0, clampf(trip.road_speed / 100.0, 0.0, 1.0))
		voice.pitch_scale = lerpf(voice.pitch_scale, pitch, blend)
		if not voice.playing:
			voice.play((trip.driver_seed % 1000) / 1000.0 * voice.stream.get_length())


func _turn_between(incoming: Lane, outgoing: Lane) -> Curve2D:
	var start := incoming.path.sample_baked(incoming.length)
	var end := outgoing.path.sample_baked(0)
	var from := incoming.path.sample_baked(incoming.length - 4).direction_to(start)
	var toward := end.direction_to(outgoing.path.sample_baked(4))
	var corner := start.lerp(end, 0.5)
	if absf(from.cross(toward)) > 0.1:
		corner = start + from * (end - start).cross(toward) / from.cross(toward)
	var turn := Curve2D.new()
	turn.bake_interval = 3
	turn.add_point(start, Vector2.ZERO, (corner - start) * 2.0 / 3)
	turn.add_point(end, (corner - end) * 2.0 / 3)
	return turn


func _update_population(view: Rect2, nearby: Rect2) -> void:
	# Include the entire sprite beyond the viewport before creating or removing a car.
	var visible_area := view.grow(72)
	var retention := nearby.grow(220)
	var moving := 0
	var local := 0
	for car: Vehicle in trips.keys():
		var trip := trips[car]
		# Responders occupy a traffic slot, but are never recycled or blocked by this budget.
		if _limited and trip.responding:
			moving += 1
			continue
		if car.condition.wrecked or trip.taxi_stop.is_finite() or trip.responding or trip.contested or trip.waiting_for_crew or (_game._driving and _game.car == car):
			continue
		trip.outside = 0.0 if retention.has_point(car.position) else trip.outside + INTERVAL
		var expired := trip.outside >= (1.2 if _limited else 3.0) or (trip.stopped > 10 and not visible_area.has_point(car.position))
		if expired and not _headlights_in_view(car, view):
			trips.erase(car)
			car.queue_free()
			continue
		if not trip.claimed:
			moving += 1
			if nearby.has_point(car.position):
				local += 1
	_spawn_candidates.clear()
	_spawn_remaining = 0
	# When driving quickly, avoid retaining a second fleet several streets behind.
	var capacity := LOCAL_TARGET if _limited else MAX_MOVING
	if moving >= capacity or local >= LOCAL_TARGET:
		return
	var low := Vector2i((nearby.position / CELL).floor())
	var high := Vector2i((nearby.end / CELL).floor())
	for y in range(low.y, high.y + 1):
		for x in range(low.x, high.x + 1):
			for station: Array in _stations.get(Vector2i(x, y), []):
				var p: Vector2 = station[2]
				if not nearby.has_point(p) or (not _first and visible_area.has_point(p)):
					continue
				var lane: Lane = station[0]
				var ahead := lane.path.sample_baked(minf(station[1] + 220.0, lane.length))
				if not view.has_point(p) and (ahead - p).dot(view.get_center() - p) <= 0:
					continue
				_spawn_candidates.append(station)
	_spawn_remaining = mini(LOCAL_TARGET - local, capacity - moving)
	if not _first:
		_spawn_remaining = mini(_spawn_remaining, 2)
	_initial_spawns = _first
	_spawn_nearby = nearby
	_spawn_attempts = mini(32, _spawn_candidates.size())


func _advance_spawns(view: Rect2) -> void:
	if _spawn_remaining <= 0 or _last_spawn_frame == Engine.get_process_frames() or not AppearanceBudget.available():
		return
	_last_spawn_frame = Engine.get_process_frames()
	var deadline := Time.get_ticks_usec() + SPAWN_BUDGET_USEC
	var first_view := _initial_spawns and view.get_center().distance_squared_to(_last_center) < 32.0 ** 2
	while _spawn_attempts > 0 and not _spawn_candidates.is_empty():
		var index := _rng.randi_range(0, _spawn_candidates.size() - 1)
		var station: Array = _spawn_candidates.pop_at(index)
		_spawn_attempts -= 1
		var point: Vector2 = station[2]
		if _spawn_nearby.has_point(point) and view.grow(640).has_point(point) and (first_view or not view.grow(72).has_point(point)):
			if _spawn_site_clear(station[0], point) and AppearanceBudget.claim():
				if _create_trip(station, Rect2() if first_view else view):
					_spawn_remaining -= 1
				# A failed footprint or beam check still consumed this frame.
				break
		if Time.get_ticks_usec() >= deadline:
			break
	if _spawn_attempts == 0 or _spawn_candidates.is_empty():
		_spawn_remaining = 0


func retire_player_vehicle(car: Vehicle) -> void:
	var trip: Trip = trips.get(car)
	if not trip:
		return
	trips.erase(car)
	if trip.engine:
		trip.engine.stop()
		trip.engine.queue_free()
	if car.condition.destroyed.is_connected(_vehicle_destroyed.bind(trip)):
		car.condition.destroyed.disconnect(_vehicle_destroyed.bind(trip))
	if car.rider_thrown.is_connected(_on_rider_thrown.bind(trip)):
		car.rider_thrown.disconnect(_on_rider_thrown.bind(trip))


func reserve_cruiser(at: Vector2, view: Rect2) -> Trip:
	var nearest: Vehicle
	var best := 640.0 * 640.0
	for car: Vehicle in get_tree().get_nodes_in_group(&"drivable_vehicles"):
		if car.is_in_group(&"retained_vehicles") or car.condition.wrecked or not car.driver_view is CruiserDriver or car.driver_view.visible or car.is_queued_for_deletion():
			continue
		var trip := trips.get(car) as Trip
		if trip and (trip.responding or trip.contested or not trip.claimed):
			continue
		var distance := at.distance_squared_to(car.position)
		if distance < best and car.get_world_2d() == _objects.get_world_2d():
			nearest = car
			best = distance
	if not nearest:
		return dispatch_cruiser(at, view, true)
	var ride := trips.get(nearest) as Trip
	if not ride:
		ride = Trip.new()
		ride.car = nearest
		ride.lane = _nearest_lane(nearest.position)
		ride.cruise = 80
		ride.claimed = true
		trips[nearest] = ride
		nearest.condition.destroyed.connect(_vehicle_destroyed.bind(ride))
	assign_response(ride, at)
	return ride


func patrol_stations(center: Vector2, radius: float) -> Array:
	var stations := []
	var low := Vector2i(((center - Vector2.ONE * radius) / CELL).floor())
	var high := Vector2i(((center + Vector2.ONE * radius) / CELL).floor())
	for y in range(low.y, high.y + 1):
		for x in range(low.x, high.x + 1):
			for station: Array in _stations.get(Vector2i(x, y), []):
				if center.distance_squared_to(station[2]) < radius * radius:
					stations.append(station)
	return stations


# Look up surveyed road positions only when a player orders a delivery.
func delivery_spot(vehicle: Vehicle, near: Vector2, reserve: Callable = Callable()) -> Dictionary:
	var candidates := patrol_stations(near, 640)
	if candidates.is_empty():
		var lane := _nearest_lane(near)
		if not lane:
			return {}
		var nearest := lane.path.get_closest_offset(near)
		for step in [0, -80, 80, -160, 160]:
			var along := clampf(nearest + step, 0, lane.length)
			candidates.append([lane, along, lane.path.sample_baked(along)])
	candidates.sort_custom(func(a: Array, b: Array):
		return near.distance_squared_to(a[2]) < near.distance_squared_to(b[2]))
	var query := PhysicsShapeQueryParameters2D.new()
	query.collision_mask = vehicle.collision_mask
	if not vehicle.is_node_ready():
		query.collision_mask |= 1 << 2 # Chassis enables layer 3 when it enters the world.
	query.margin = 3.0
	var exclude: Array[RID] = [vehicle.get_rid()]
	var trailer := vehicle.get_node_or_null("Trailer") as CollisionObject2D
	if trailer:
		exclude.append(trailer.get_rid())
	query.exclude = exclude
	var shape := ConvexPolygonShape2D.new()
	query.shape = shape
	var space := get_viewport().world_2d.direct_space_state
	for station: Array in candidates:
		var lane: Lane = station[0]
		var along: float = station[1]
		var tangent := lane.path.sample_baked(minf(lane.length, along + 4)) - lane.path.sample_baked(maxf(0, along - 4))
		var heading := posmod(roundi((tangent / Vehicle.GROUND_PROJECTION).angle() / Vehicle.SECTOR), 8)
		var hull := vehicle.footprint_at(heading)
		if trailer:
			var angle := heading * Vehicle.SECTOR
			var axle := Vector2.LEFT.rotated(angle) * (float(vehicle.get("hitch_distance")) + float(vehicle.get("drawbar_length")))
			for corner: Vector2 in trailer.get("ground_outline"):
				hull.append((axle + corner.rotated(angle)) * Vehicle.GROUND_PROJECTION)
		shape.points = hull
		var shoulder := tangent.normalized().orthogonal() * clampf(lane.road_edges.y * 0.45, 0, 18)
		for offset: Vector2 in [shoulder, Vector2.ZERO]:
			var point: Vector2 = station[2] + offset
			if near.distance_squared_to(point) < 48 * 48 or Geometry2D.is_point_in_polygon(near - point, Geometry2D.convex_hull(hull)):
				continue
			query.transform = Transform2D(0, point)
			if not space.intersect_shape(query, 1).is_empty():
				continue
			if reserve.is_valid() and not reserve.call((query.transform * shape.get_rect()).grow(query.margin)):
				continue
			return {"position": point, "heading": heading}
	return {}


# Pick a clear final approach once per dispatch while the street is offscreen.
# Prefer surveyed road positions, then try the building's local frontage.
func dispatch_shop_cruiser(door: StorefrontDoor, stars: int) -> Trip:
	var entrance := door.threshold_position()
	var outward := (entrance - door.global_position).normalized()
	var across := outward.orthogonal()
	var stations := patrol_stations(entrance, 600.0)
	stations.shuffle()
	var model := _cruiser_for_rank(stars)
	var shape := CircleShape2D.new()
	shape.radius = 24.0
	var query := PhysicsShapeQueryParameters2D.new()
	query.shape = shape
	query.collision_mask = 7
	query.exclude = [_game.player.get_rid()]
	var space: PhysicsDirectSpaceState2D = _game.player.get_world_2d().direct_space_state
	var side := 1.0 if _rng.randi() % 2 == 0 else -1.0
	# Plazas may have planters and benches between the facade and the curb.
	var bays := [Vector2(48, 92), Vector2(-48, 92), Vector2(85, 92), Vector2(-85, 92),
			Vector2(0, 150), Vector2(74, 165), Vector2(-74, 165),
			Vector2(0, 218), Vector2(110, 218), Vector2(-110, 218)]
	for bay: Vector2 in bays:
		var stop := entrance + outward * bay.y + across * side * bay.x
		query.transform.origin = stop
		query.motion = Vector2.ZERO
		if not space.intersect_shape(query, 1).is_empty():
			continue
		var candidates := stations.duplicate()
		for axis: Vector2 in [across * side, -across * side, outward, (outward + across).normalized(), (outward - across).normalized()]:
			var start := stop + axis * _rng.randf_range(245.0, 360.0)
			var lane := Lane.new()
			lane.path.add_point(start)
			lane.path.add_point(stop)
			lane.length = start.distance_to(stop)
			candidates.append([lane, 0.0, start])
		for station: Array in candidates:
			var point: Vector2 = station[2]
			if point.distance_squared_to(stop) < 190.0 ** 2:
				continue
			query.transform.origin = stop
			query.motion = point - stop
			if space.cast_motion(query)[0] < 1.0:
				continue
			var trip := _spawn(station, true, false, Rect2(), model)
			if trip:
				assign_response(trip, stop)
				return trip
	return null


func dispatch_cruiser(destination: Vector2, view: Rect2, vacant := false) -> Trip:
	var wanted := get_node_or_null("../Wanted")
	var stars: int = wanted.level if wanted else 0
	var model := _cruiser_for_rank(stars)
	return dispatch_service(destination, view, model, vacant)


func _cruiser_for_rank(stars: int) -> PackedScene:
	var chance: int = ARMORED_PERCENT[clampi(stars, 0, ARMORED_PERCENT.size() - 1)]
	return load(ARMORED_PATH if chance > 0 and _rng.randi_range(0, 99) < chance else CRUISER_PATH)


func dispatch_service(destination: Vector2, view: Rect2, model: PackedScene, vacant := false) -> Trip:
	for road in _nearest_lanes(destination, 8):
		var trip := _approach_service(road, destination, view, vacant, model)
		if trip:
			return trip
	return null


func _approach_service(road: Lane, destination: Vector2, view: Rect2, vacant: bool, model: PackedScene, taxi_stop := Vector2.INF) -> Trip:
	var route: Array[Lane] = []
	# Use the incoming lanes to find a distant offscreen spawn.
	var stop := clampf(road.path.get_closest_offset(destination), 12, road.length - 12)
	var at := stop
	var lane := road
	var inbound_police := model.resource_path in [CRUISER_PATH, ARMORED_PATH] and not vacant
	# Leave time to hear the cruiser before its nose crosses the edge of the camera.
	var spawn_exclusion := view.grow(360.0 if inbound_police else 85.0)
	var distance_left := (760.0 if inbound_police else 540.0) + _rng.randf_range(0, 240)
	for attempt in 48:
		if at < distance_left:
			distance_left -= at
			if lane.incoming.is_empty():
				break
			if taxi_stop.is_finite():
				route.push_front(lane)
			lane = _lanes[lane.incoming[_rng.randi_range(0, lane.incoming.size() - 1)]]
			at = lane.length
			continue
		at -= distance_left
		var point := lane.path.sample_baked(at)
		if not spawn_exclusion.has_point(point) and point.distance_to(destination) > 400:
			var trip := _spawn([lane, at, point], true, vacant, view, model)
			if trip:
				if taxi_stop.is_finite():
					trip.responding = false
					trip.taxi_route = route
					trip.taxi_stop = taxi_stop
					trip.cruise = 120.0
				else:
					assign_response(trip, road.path.sample_baked(stop))
				return trip
		distance_left = 128.0
	return null


func _headlights_in_view(car: Vehicle, view: Rect2) -> bool:
	for light: PointLight2D in [car.left_headlight, car.right_headlight]:
		if light.enabled and light.is_visible_in_tree() and VenueLight.world_bounds(light).intersects(view):
			return true
	return false


func _spawn_site_clear(lane: Lane, point: Vector2) -> bool:
	for stop in lane.stops:
		if crosswalks[stop.offset].grow(65).has_point(point):
			return false
	for other: Vehicle in trips:
		if other.position.distance_squared_to(point) < 110.0 * 110.0:
			return false
	return true


func _spawn(station: Array, responding := false, vacant := false, view := Rect2(),
		model: PackedScene = null, with_partner := false) -> Trip:
	if not _spawn_site_clear(station[0], station[2]):
		return null
	return _create_trip(station, view, responding, vacant, model, with_partner)


func _create_trip(station: Array, view: Rect2, responding := false, vacant := false,
		model: PackedScene = null, with_partner := false) -> Trip:
	var lane: Lane = station[0]
	var point: Vector2 = station[2]
	var ahead := lane.path.sample_baked(station[1] + 8.0)
	if responding and model == null:
		model = load(CRUISER_PATH)
	var car: Vehicle = model.instantiate() if responding else Fleet.create_car(_rng)
	if responding and _game._shop:
		car.disable_mode = CollisionObject2D.DISABLE_MODE_KEEP_ACTIVE
	car.heading = posmod(roundi((ahead - point).angle() / (PI / 4)), 8)
	car.position = point
	_objects.add_child(car)
	if (view.has_area() and _headlights_in_view(car, view)
			or car.test_move(car.global_transform, point.direction_to(ahead) * 12, null, 2, true)):
		_objects.remove_child(car)
		car.queue_free()
		return null
	var trip := Trip.new()
	trip.car = car
	trip.responding = responding
	trip.claimed = vacant
	trip.lane = lane
	trip.cruise = _rng.randf_range(36, 48) if car.is_in_group("pedal_cycles") else _rng.randf_range(65, 94)
	trip.driver_seed = _rng.randi()
	if not responding and not car.driver_view is CruiserDriver and trip.driver_seed % 3 == 0:
		trip.park_after = 160.0 + trip.driver_seed % 311
	if car.combustion_engine:
		trip.engine = AudioStreamPlayer2D.new()
		trip.engine.stream = MOTORCYCLE_LOOP if car.is_in_group("motorcycles") else ENGINE_LOOP
		trip.engine.bus = &"CarEngine"
		# Distance is already included in the shared gain above; retain stereo panning.
		trip.engine.attenuation = 0.0
		trip.engine.max_distance = HEARING_DISTANCE * 2.0
		car.add_child(trip.engine)
	if car.driver_view is CruiserDriver and not vacant:
		var wanted := get_node_or_null("../Wanted")
		var stars: int = wanted.level if wanted else 0
		car.driver_view.assign_officer(trip.driver_seed, false, stars, view.has_area() and not view.grow(72).has_point(point))
		if with_partner or trip.driver_seed % 2 == 0:
			car.driver_view.assign_officer(_rng.randi(), true, stars)
		trip.driver_seed = car.driver_view.officer.appearance_seed
	elif car.mounted_rig and ((car.driver_view is VisibleDriver and car.driver_view.resident_cover)
			or (car.condition.invulnerable and not car.driver_view is VisibleDriver)):
		trip.driver_look = $"../Pedestrians".appearance.resolve(trip.driver_seed)
		car.set_driver_look(trip.driver_look)
	trips[car] = trip
	car.condition.destroyed.connect(_vehicle_destroyed.bind(trip))
	if car.has_exposed_rider():
		car.rider_thrown.connect(_on_rider_thrown.bind(trip))
	car.show_driver(not vacant)
	return trip


func _vehicle_destroyed(trip: Trip) -> void:
	var car := trip.car
	car.tree_exiting.connect(func(): trips.erase(car), CONNECT_ONE_SHOT)
	var occupied := not trip.claimed and not (trip.on_tow_duty and trip.waiting_for_crew)
	trip.claimed = true
	trip.road_speed = 0.0
	release_response(trip)
	if not occupied:
		return
	var cabin := car.driver_view as CruiserDriver
	for seat in (2 if cabin else 1):
		var officer := cabin.release_officer(seat == 1) if cabin else null
		if cabin and not officer:
			continue
		var side := car.door_offset().normalized() * (1.0 if seat == 0 else -1.0)
		var at := car.exit_position(_game.player, _game._player_bounds, side)
		if not at.is_finite():
			at = car.global_position + side
		var driver_seed := officer.appearance_seed if officer else trip.driver_seed
		var actor: CharacterRig = $"../Pedestrians".disembark_driver(at, car, driver_seed, trip.driver_look, officer)
		actor.eject_from_vehicle(car, side * 150.0)


func _on_rider_thrown(launch: Vector2, trip: Trip) -> void:
	if trip.claimed:
		return
	var rider := _unseat_rider(trip, trip.car.global_position + launch.normalized())
	rider.eject_from_vehicle(trip.car, launch)


func _unseat_rider(trip: Trip, at: Vector2) -> CharacterRig:
	var car := trip.car
	trip.claimed = true
	trip.road_speed = 0
	trip.pull_over = null
	trip.crossing = Vector2.INF
	car.show_driver(false)
	if not trip.driver_look.is_empty():
		car.set_driver_look({})
	return $"../Pedestrians".disembark_driver(at, car, trip.driver_seed, trip.driver_look)
