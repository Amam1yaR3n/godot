extends Node

const Vehicle := preload("res://vehicles/hatchback/drivable_hatchback.gd")
const CruiserDriver := preload("res://vehicles/sheriff_cruiser/driver.gd")
const VisibleDriver := preload("res://vehicles/visible_driver.gd")
const Fleet := preload("res://vehicles/traffic_fleet.gd")
const Cruiser := preload("res://vehicles/sheriff_cruiser/SheriffCruiser.tscn")
const LocalPath := preload("res://characters/pedestrian_path.gd")
const SURVEY := preload("res://world/main_island/traffic_lanes.json")
const CELL := 384.0
const INTERVAL := 0.4
const LOCAL_TARGET := 3
const MAX_MOVING := 6
const ENGINE_LOOP := preload("res://vehicles/hatchback/engine_drive.wav")
const MOTORCYCLE_LOOP := preload("res://vehicles/dirt_bike/single_cylinder_ride.ogg")
const HEARING_DISTANCE := 320.0
const PASS_BY_GAIN := 0.4 # About -8 dB before the CarEngine bus.

class Lane:
	var path := Curve2D.new()
	var length: float
	var junction: Vector2
	var exits: Array
	var road_edges: Vector2
	var incoming := PackedInt32Array()

class Trip:
	var lane: Lane
	var car: Vehicle
	var cruise: float
	var driver_seed: int
	var driver_look := {}
	var outside := 0.0
	var stopped := 0.0
	var crossing := Vector2.INF
	var turn: Curve2D
	var bypass: Curve2D
	var park_after := INF # Remaining travel distance before looking for a curb.
	var pull_over: Curve2D
	var parked_by_npc := false
	var probe_in := 0.0
	var contested := false
	var claimed := false
	var engine: AudioStreamPlayer2D
	var road_speed := 0.0
	var engine_gain := 0.0
	var responding := false
	var waiting_for_crew := false
	var response_path: LocalPath
	var response_target := Vector2.INF
	var quarry: PhysicsBody2D

var trips: Dictionary[Vehicle, Trip] = {}
var _lanes: Array[Lane] = []
var _stations := {}
var _rng := RandomNumberGenerator.new()
var _first := true
var _until_update := 0.0
var _last_center := Vector2.ZERO
@onready var _objects: Node2D = $"../Objects"
@onready var _game := get_parent()


func _ready() -> void:
	$"../Objects/PoloMan/TrafficListener".make_current()
	for record: Array in SURVEY.data:
		var lane := Lane.new()
		lane.path.bake_interval = 24
		for xy: Array in record[0]:
			lane.path.add_point(Vector2(xy[0], xy[1]))
		lane.length = lane.path.get_baked_length()
		lane.junction = Vector2(record[1][0], record[1][1])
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
	var active_trips := trips.values()
	for trip: Trip in active_trips:
		if not trip.contested and not trip.claimed and not trip.waiting_for_crew:
			_drive(trip, delta)
	_update_engines(active_trips, delta)
	_until_update -= delta
	if _until_update > 0:
		return
	_until_update = INTERVAL
	var viewport := get_viewport()
	var view := viewport.get_canvas_transform().affine_inverse() * viewport.get_visible_rect()
	var ahead := Vector2.ZERO if _first else ((view.get_center() - _last_center) * 2.5).limit_length(320)
	_last_center = view.get_center()
	var nearby := view.grow(320).merge(Rect2(view.position + ahead, view.size).grow(320))
	_update_population(view, nearby)
	_first = false


func _drive(trip: Trip, delta: float) -> void:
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
	if trip.crossing != junction and car.position.distance_to(trip.crossing) > 96:
		trip.crossing = Vector2.INF
	var yield_at_junction := false
	if not trip.turn and trip.crossing != junction and car.position.distance_to(junction) < 110:
		for other: Trip in trips.values():
			if other != trip and not other.claimed and other.crossing == junction:
				yield_at_junction = true
				break
		if not yield_at_junction:
			trip.crossing = junction
	var path := trip.turn if trip.turn else trip.lane.path
	if not yield_at_junction and car.position.distance_to(path.get_point_position(path.point_count - 1)) < 7:
		if trip.turn:
			trip.turn = null
			path = trip.lane.path
		else:
			var next: Lane = _lanes[trip.lane.exits[_rng.randi_range(0, trip.lane.exits.size() - 1)]]
			trip.turn = _turn_between(trip.lane, next)
			trip.lane = next
			path = trip.turn
	var at := path.get_closest_offset(car.position)
	if trip.park_after <= 0 and not (trip.responding or trip.turn or trip.bypass or yield_at_junction):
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
	var speed := minf(trip.cruise, 36) if turning else trip.cruise
	if Vector2.from_angle(car.heading * PI / 4).dot(direction) < 0.82:
		speed *= 0.45
	var braking_distance := car.velocity.length_squared() / (2.0 * car.deceleration)
	trip.probe_in -= delta
	if trip.bypass and car.position.distance_to(trip.bypass.get_point_position(trip.bypass.point_count - 1)) < 8:
		trip.bypass = null
	if not trip.bypass and not trip.turn and not yield_at_junction and trip.probe_in <= 0:
		trip.probe_in = 0.24
		var probe := KinematicCollision2D.new()
		if car.test_move(car.global_transform, direction * (braking_distance + 96), probe):
			var blocker := probe.get_collider()
			var leader := trips.get(blocker) as Trip if blocker is Vehicle else null
			var moving_car := leader != null and not leader.claimed and leader.stopped < 2.0
			if not moving_car and (not blocker is CharacterRig or trip.stopped > 0.8):
				trip.bypass = _plan_bypass(trip, at, probe.get_travel().length())
	if trip.bypass:
		var along := trip.bypass.get_closest_offset(car.position)
		target = trip.bypass.sample_baked(along + 10.0)
		direction = car.position.direction_to(target)
		speed = minf(speed, 34.0)
	# Recheck the actual travel direction as steering takes time to catch up.
	if yield_at_junction or car.test_move(car.global_transform, direction * (braking_distance + 6)) or (
			not car.velocity.is_zero_approx() and car.test_move(car.global_transform, car.velocity.normalized() * (braking_distance + 4))):
		direction = Vector2.ZERO
		if trip.bypass and trip.stopped > 0.6:
			trip.bypass = null
	var previous := car.position
	car.drive(direction * minf(1, speed / (car.drive_speed * car.cruise_speed_ratio)), _game._map_bounds, delta)
	trip.park_after -= car.position.distance_to(previous)
	trip.road_speed = car.position.distance_to(previous) / delta
	trip.stopped = trip.stopped + delta if trip.road_speed < 1.0 else 0.0


func _drive_response(trip: Trip, delta: float) -> void:
	var car := trip.car
	var previous := car.position
	var target := trip.response_target
	var direction := Vector2.ZERO
	if target.is_finite() and previous.distance_to(target) > 8:
		var toward := target - previous
		var ahead := KinematicCollision2D.new()
		if car.test_move(car.global_transform, toward.limit_length(LocalPath.LOOK_AHEAD), ahead) and ahead.get_collider() is Vehicle:
			direction = toward.normalized()
		else:
			direction = trip.response_path.next_step(car, target, delta, trip.quarry).normalized()
	# Give crossing pedestrians braking distance along the actual heading while steering.
	if not car.velocity.is_zero_approx():
		var distance := car.velocity.length_squared() / (2.0 * car.deceleration) + 8.0
		var probe := KinematicCollision2D.new()
		if car.test_move(car.global_transform, car.velocity.normalized() * distance, probe) and probe.get_collider() is CharacterRig:
			direction *= 0.18 if absf(direction.cross(car.velocity.normalized())) > 0.35 else 0.0
	car.drive(direction, _game._map_bounds, delta, true)
	trip.road_speed = car.position.distance_to(previous) / delta
	trip.stopped = trip.stopped + delta if trip.road_speed < 1.0 else 0.0


func assign_response(trip: Trip, destination: Vector2) -> void:
	trip.responding = true
	trip.response_path = LocalPath.new(36, 16)
	trip.response_target = destination
	trip.quarry = null
	trip.crossing = Vector2.INF
	trip.bypass = null
	trip.pull_over = null
	trip.turn = null
	trip.stopped = 0
	trip.car.emergency_response = not trip.claimed
	trip.car.get_node("Sprite/Beacon").set_active(trip.car.driver_view.visible, trip.car.emergency_response)


func release_response(trip: Trip) -> void:
	trip.responding = false
	trip.waiting_for_crew = false
	trip.response_path = null
	trip.quarry = null
	if not is_instance_valid(trip.car):
		return
	trip.car.emergency_response = false
	trip.car.get_node("Sprite/Beacon").set_active(trip.car.driver_view.visible)
	if not trip.claimed:
		trip.lane = _nearest_lane(trip.car.position)


func _nearest_lane(point: Vector2) -> Lane:
	var nearest: Lane
	var best := INF
	for lane in _lanes:
		var distance := point.distance_squared_to(lane.path.get_closest_point(point))
		if distance < best:
			nearest = lane
			best = distance
	return nearest


func _parking_available(point: Vector2) -> bool:
	for other: Trip in trips.values():
		if (other.parked_by_npc or other.pull_over) and other.car.position.distance_squared_to(point) < 220 * 220:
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
				car.driver_view.set_resident({})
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
	var lane := trip.lane
	var ramp := clampf(clearance - 10.0, 6.0, 60.0)
	for extra: float in [48.0, 96.0, 160.0]:
		var pass_end := clearance + extra
		var merge_end := pass_end + 56.0
		if at + merge_end >= lane.length:
			break
		for offset: float in [20.0, 36.0, 52.0, 68.0, 92.0, 124.0, 156.0]:
			for side: float in [1.0, -1.0]:
				var candidate := _bypass_curve(trip, at, offset * side, ramp, pass_end, merge_end)
				if candidate:
					return candidate
	return null


func _bypass_curve(trip: Trip, at: float, offset: float, ramp: float, pass_end: float, merge_end: float) -> Curve2D:
	var candidate := Curve2D.new()
	candidate.add_point(trip.car.position)
	var from := trip.car.global_transform
	var distance := 0.0
	while distance < merge_end:
		distance = minf(distance + 10.0, merge_end)
		var point := trip.lane.path.sample_baked(at + distance)
		var tangent := trip.lane.path.sample_baked(at + distance - 1).direction_to(point)
		var fraction := smoothstep(0, ramp, distance)
		if merge_end > pass_end:
			fraction *= 1 - smoothstep(pass_end, merge_end, distance)
		point -= tangent.orthogonal() * offset * fraction
		var motion := point - candidate.get_point_position(candidate.point_count - 1)
		if not _game._map_bounds.has_point(point) or trip.car.test_move(from, motion, null, 2.0, true):
			return null
		from.origin += motion
		candidate.add_point(point)
	return candidate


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
		if trip.responding or trip.contested or (_game._driving and _game.car == car):
			continue
		trip.outside = 0.0 if retention.has_point(car.position) else trip.outside + INTERVAL
		if trip.outside >= 3 or (trip.stopped > 10 and not visible_area.has_point(car.position)):
			trips.erase(car)
			car.queue_free()
			continue
		if not trip.claimed:
			moving += 1
			if nearby.has_point(car.position):
				local += 1
	if moving >= MAX_MOVING or local >= LOCAL_TARGET:
		return
	var candidates := []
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
				candidates.append(station)
	var budget := mini(LOCAL_TARGET - local, MAX_MOVING - moving)
	if not _first:
		budget = mini(budget, 2)
	for attempt in mini(candidates.size(), 32):
		var index := _rng.randi_range(0, candidates.size() - 1)
		var station: Array = candidates.pop_at(index)
		if _spawn(station):
			budget -= 1
			if budget == 0:
				break


func reserve_cruiser(at: Vector2, view: Rect2) -> Trip:
	var nearest: Vehicle
	var best := 640.0 * 640.0
	for car: Vehicle in get_tree().get_nodes_in_group(&"drivable_vehicles"):
		if not car.driver_view is CruiserDriver or car.driver_view.visible or car.is_queued_for_deletion():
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
	assign_response(ride, at)
	return ride


func dispatch_cruiser(destination: Vector2, view: Rect2, vacant := false) -> Trip:
	var roads := _lanes.duplicate()
	var distances: Dictionary[Lane, float] = {}
	for lane in roads:
		distances[lane] = destination.distance_squared_to(lane.path.get_closest_point(destination))
	roads.sort_custom(func(a: Lane, b: Lane): return distances[a] < distances[b])
	for i in mini(roads.size(), 8):
		var trip := _approach_crime(roads[i], destination, view, vacant)
		if trip:
			return trip
	return null


func _approach_crime(road: Lane, destination: Vector2, view: Rect2, vacant: bool) -> Trip:
	# Use the incoming lanes to find a distant offscreen spawn.
	var stop := clampf(road.path.get_closest_offset(destination), 12, road.length - 12)
	var at := stop
	var lane := road
	var distance_left := 540.0 + _rng.randf_range(0, 240)
	for attempt in 48:
		if at < distance_left:
			distance_left -= at
			if lane.incoming.is_empty():
				break
			lane = _lanes[lane.incoming[_rng.randi_range(0, lane.incoming.size() - 1)]]
			at = lane.length
			continue
		at -= distance_left
		var point := lane.path.sample_baked(at)
		if not view.grow(85).has_point(point) and point.distance_to(destination) > 400:
			var trip := _spawn([lane, at, point], true, vacant)
			if trip:
				assign_response(trip, road.path.sample_baked(stop))
				return trip
		distance_left = 128.0
	return null


func _spawn(station: Array, responding := false, vacant := false) -> Trip:
	var lane: Lane = station[0]
	var point: Vector2 = station[2]
	for other: Vehicle in trips:
		if other.position.distance_squared_to(point) < 110.0 * 110.0:
			return null
	var ahead := lane.path.sample_baked(station[1] + 8.0)
	var car: Vehicle = Cruiser.instantiate() if responding else Fleet.create_car(_rng)
	car.heading = posmod(roundi((ahead - point).angle() / (PI / 4)), 8)
	car.position = point
	_objects.add_child(car)
	if car.test_move(car.global_transform, point.direction_to(ahead) * 12, null, 2, true):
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
		car.driver_view.assign_officer(trip.driver_seed)
		if trip.driver_seed % 2 == 0:
			car.driver_view.assign_officer(_rng.randi(), true)
		trip.driver_seed = car.driver_view.officer.appearance_seed
	elif car.driver_view is VisibleDriver and car.driver_view.resident_cover:
		trip.driver_look = $"../Pedestrians".appearance.resolve(trip.driver_seed)
		car.driver_view.set_resident(trip.driver_look)
	trips[car] = trip
	car.show_driver(not vacant)
	return trip
