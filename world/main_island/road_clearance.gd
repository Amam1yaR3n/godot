extends Node
## A civil police callout, independent of crime reports and wanted units.
const Traffic := preload("res://world/main_island/traffic.gd")
const Vehicle := Traffic.Vehicle
const FLATBED_PATH := "res://vehicles/flatbed_tow/FlatbedTow.tscn"
const OfficerScene := preload("res://characters/police/lean/LeanOfficer.tscn")
const Officer := Traffic.CruiserDriver.Officer
const Contact := preload("res://characters/melee_range.gd")
const JAM_SECONDS := 90
const WINCH_SECONDS := 2.5
const WINCH_REACH := 200.0
const STALL_SECONDS := 5.0
enum Phase { IDLE, APPROACH, HOOK, HAUL, UNLOAD }

@onready var traffic: Traffic = $"../Traffic"
@onready var game := get_parent()
var phase := Phase.IDLE
var truck: Traffic.Trip
var target: Vehicle
var origin := Vector2.ZERO
var counts := {}
var anchors := {}
var sample_in := 1.0
var attempt := 0
var progress_time := 0.0
var drop_retry := 0.0
var best_gap := INF
var leg_time := 0.0
var winch_time := WINCH_SECONDS
var elapsed := 0.0
var officer: Officer
var landing := Vector2.INF
var landing_heading := 0
var drop_road: Traffic.Lane
var missed_samples := 0
var road: Traffic.Lane
var crew_path := Traffic.LocalPath.new()
var crew_goal := Vector2.INF
var rejected_drops: Array[Vector2] = []
var saved_layers := {}
var saved_z := 0
var shadow_visible := true
var long_load := false
var loading_from := Vector2.ZERO


func _physics_process(delta: float) -> void:
	sample_in -= delta
	if sample_in <= 0:
		sample_in += 1.0
		_sample()
	if phase == Phase.IDLE:
		return
	if not is_instance_valid(target) or not is_instance_valid(truck.car) or truck.car.condition.wrecked:
		_finish()
		return
	match phase:
		Phase.APPROACH:
			var gap := truck.car.global_position.distance_to(target.global_position)
			if gap < 112 or (gap <= WINCH_REACH and truck.stopped > 1.0):
				_begin_hook()
			else:
				_check_progress(delta)
		Phase.HOOK:
			if is_instance_valid(officer) and officer.get_node("Combat").fallen():
				_dismiss_officer()
			elapsed += delta
			if saved_layers.is_empty():
				if target.global_position.distance_to(origin) > 15 or target.velocity.length() > 8:
					_finish()
				elif elapsed >= 1.5 and (not is_instance_valid(officer) or elapsed >= 6.0 or _walk_officer_to(crew_goal, delta)):
					_secure()
				return
			_pose_load(minf(1, elapsed / winch_time))
			if elapsed >= winch_time:
				if is_instance_valid(officer) and not _walk_officer_to(crew_goal, delta) and elapsed < winch_time + 5:
					return
				_dismiss_officer(is_instance_valid(officer) and officer.position.distance_to(crew_goal) < 10)
				truck.waiting_for_crew = false
				traffic.assign_response(truck, landing.move_toward(drop_road.path.get_closest_point(landing), 64))
				phase = Phase.HAUL
				attempt = 0
				leg_time = 0
				_reset_progress()
		Phase.HAUL:
			_pose_load(1)
			if drop_retry > 0:
				drop_retry -= delta
				if drop_retry <= 0:
					_change_drop()
				return
			if truck.car.position.distance_to(landing) < 94 and truck.car.position.distance_to(truck.response_target) < 15:
				truck.car.park()
				truck.waiting_for_crew = true
				if _space_free(landing, landing_heading):
					_begin_unload()
				else:
					_change_drop()
			else:
				_check_progress(delta)
		Phase.UNLOAD:
			if elapsed + delta >= winch_time and not _space_free(landing, landing_heading):
				_change_drop()
				return
			elapsed += delta
			target.global_position = loading_from.lerp(landing, smoothstep(0, winch_time, elapsed))
			if target.heading != landing_heading or target.has_node("Trailer"):
				target.heading = landing_heading
			if elapsed >= winch_time:
				_restore_load()
				_finish()


func _sample() -> void:
	var ahead := {}
	for follower: Traffic.Trip in traffic.trips.values():
		var blocker := _blocker(follower)
		if blocker:
			ahead[follower.car] = blocker
	var blocked := {}
	for car: Vehicle in ahead:
		var lead: Vehicle = ahead[car]
		var chain: Array[Vehicle] = []
		while ahead.has(lead):
			var cycle := chain.find(lead)
			if cycle >= 0:
				# In a gridlock loop any member can open the queue. Track the
				# same member across samples regardless of dictionary order.
				for i in range(cycle, chain.size()):
					if chain[i].get_instance_id() < lead.get_instance_id():
						lead = chain[i]
				break
			chain.append(lead)
			lead = ahead[lead]
		if not blocked.has(lead) or ahead[car] == lead:
			blocked[lead] = traffic.trips[car].lane
	if phase == Phase.APPROACH:
		missed_samples = 0 if ahead.values().has(target) else missed_samples + 1
		if not is_instance_valid(target) or missed_samples >= 6 or (missed_samples > 0 and target.global_position.distance_to(origin) > 15):
			_finish()
		elif missed_samples == 0 and target.global_position.distance_to(origin) > 15:
			origin = target.global_position
			traffic.assign_response(truck, _staging_point())
	if phase != Phase.IDLE:
		blocked.erase(target)

	for car in counts.keys():
		if not blocked.has(car):
			counts.erase(car)
			anchors.erase(car)
	for car: Vehicle in blocked:
		if not anchors.has(car) or car.global_position.distance_to(anchors[car]) > 15:
			anchors[car] = car.global_position
			counts[car] = 0
		counts[car] += 1
		if phase == Phase.IDLE and counts[car] >= JAM_SECONDS and (int(counts[car]) - JAM_SECONDS) % 8 == 0:
			if _dispatch(car, blocked[car]):
				return


func _blocker(follower: Traffic.Trip) -> Vehicle:
	if follower.claimed or follower.contested or follower.responding or follower.waiting_for_crew or follower.pull_over:
		return null
	if follower.held_by_signal or follower.yielding_to_pedestrian or follower.car.velocity.length() > 4:
		return null
	var car := follower.car
	var path := follower.turn if follower.turn else follower.lane.path
	var at := path.get_closest_offset(car.position)
	var forward := car.position.direction_to(path.sample_baked(at + 80))
	var hit := KinematicCollision2D.new()
	for direction: Vector2 in [forward, Vector2.from_angle(car._travel_angle)]:
		var reach := 180.0 if is_instance_valid(follower.oncoming) else 75.0
		if not car.test_move(car.global_transform, direction * reach, hit, 0.08, true):
			continue
		var body := hit.get_collider() as PhysicsBody2D
		if not body:
			continue
		var other := body as Vehicle if body is Vehicle else body.get_parent() as Vehicle
		if not other or (hit.get_travel().length() > 75 and other != follower.oncoming):
			continue
		if not other.stored_garage.is_empty() or other.velocity.length() > 4 or other.has_meta(&"on_tow_duty"):
			continue
		var lead: Traffic.Trip = traffic.trips.get(other)
		if lead and (lead.taxi_stop.is_finite() or lead.waiting_for_crew or lead.responding or lead.contested or lead.held_by_signal or lead.yielding_to_pedestrian or lead.pull_over):
			continue
		return other
	return null


func _dispatch(car: Vehicle, lane: Traffic.Lane) -> bool:
	if car == game.vehicle_registry.mateo_target and not car.has_meta(&"taken_from_curb"):
		return false
	target = car
	road = lane
	origin = car.global_position
	attempt = 0
	leg_time = 0
	drop_retry = 0
	missed_samples = 0
	rejected_drops.clear()
	if not _choose_drop(origin):
		target = null
		return false
	var view := get_viewport().get_canvas_transform().affine_inverse() * get_viewport().get_visible_rect()
	var model: PackedScene = load(FLATBED_PATH)
	truck = traffic.dispatch_service(origin, view, model)
	if not truck:
		# Packed approaches can use a closer turnout when all offscreen arrivals fail.
		var at := road.path.get_closest_offset(origin)
		for offset: int in [320, -320, 200, -200, 480, -480]:
			var along := clampf(at + offset, 12, road.length - 12)
			var point := road.path.sample_baked(along)
			truck = traffic._spawn([road, along, point], true, false, Rect2(), model)
			if truck:
				traffic.assign_response(truck, origin)
				break
	if not truck:
		target = null
		return false
	truck.on_tow_duty = true
	truck.car.set_meta(&"on_tow_duty", true)
	truck.response_target = _staging_point()
	phase = Phase.APPROACH
	counts.erase(car)
	anchors.erase(car)
	_reset_progress()
	return true


func _staging_point() -> Vector2:
	var at := road.path.get_closest_offset(origin)
	var forward := road.path.sample_baked(maxf(0, at - 3)).direction_to(road.path.sample_baked(at + 3))
	var side := -forward.orthogonal()
	# Park clear of the obstruction and the queue approaching it.
	var offsets := [Vector2(95, 14), Vector2(72, -46), Vector2(-65, 48), Vector2(72, 48)]
	for i in offsets.size():
		var offset: Vector2 = offsets[(attempt + i) % offsets.size()]
		var point := origin + forward * offset.x + side * offset.y
		var pose := truck.car.global_transform
		pose.origin = point
		if game._map_bounds.has_point(point) and not truck.car.test_move(pose, Vector2.ZERO, null, 3, true):
			return point
	return origin + forward * 100


func _choose_drop(near: Vector2) -> bool:
	# Try clear roadside space on this road and its immediate continuations.
	var lanes: Array[Traffic.Lane] = [road]
	for index: int in road.exits:
		lanes.append(traffic._lanes[index])
	for index: int in road.incoming:
		lanes.append(traffic._lanes[index])
	if _find_curb(lanes, near, false):
		return true
	# Sample nearby lanes on both sides of the road as well as connecting
	# streets when the usual shoulder spaces are already occupied.
	var cell := Vector2i((near / Traffic.CELL).floor())
	for y in range(cell.y - 2, cell.y + 3):
		for x in range(cell.x - 2, cell.x + 3):
			for station: Array in traffic._stations.get(Vector2i(x, y), []):
				if not lanes.has(station[0]):
					lanes.append(station[0])
	return _find_curb(lanes, near, true)


func _find_curb(lanes: Array[Traffic.Lane], near: Vector2, expanded: bool) -> bool:
	for lane in lanes:
		var at := lane.path.get_closest_offset(near)
		for distance: float in [280, -280, 420, -420, 165, -165, 560, -560]:
			var along := clampf(at + distance, 85, maxf(85, lane.length - 85))
			if along >= lane.length - 50:
				continue
			var center := lane.path.sample_baked(along)
			var forward := lane.path.sample_baked(along - 3).direction_to(center)
			var heading := posmod(roundi(forward.angle() / (PI / 4)), 8)
			for shoulder: float in ([23, 36, 51] if expanded else [23]):
				var point := center - forward.orthogonal() * (lane.road_edges.y + shoulder)
				if point in rejected_drops or point.distance_to(origin) < 125 or not traffic._parking_available(point, 75 if expanded else 220):
					continue
				if _space_free(point, heading):
					landing = point
					landing_heading = heading
					drop_road = lane
					return true
	return false


func _space_free(point: Vector2, heading: int) -> bool:
	if not game._map_bounds.grow(-65).has_point(point):
		return false
	var trailer := target.get_node_or_null("Trailer") as PhysicsBody2D
	var query := PhysicsShapeQueryParameters2D.new()
	var excluded: Array[RID] = [target.get_rid()]
	if trailer:
		excluded.append(trailer.get_rid())
	query.exclude = excluded
	query.collision_mask = target.collision_mask
	query.margin = 3
	var angle := heading * PI / 4
	if not _outline_fits(query, target.ground_outline, point, angle):
		return false
	if trailer:
		var axis := Vector2.from_angle(angle) * Vehicle.GROUND_PROJECTION
		var axle: Vector2 = point - axis * (target.get("hitch_distance") + target.get("drawbar_length"))
		return _outline_fits(query, trailer.get("ground_outline"), axle, angle)
	return true


func _outline_fits(query: PhysicsShapeQueryParameters2D, outline: PackedVector2Array, point: Vector2, angle: float) -> bool:
	var shape := ConvexPolygonShape2D.new()
	var polygon := PackedVector2Array()
	for corner in outline:
		polygon.append(corner.rotated(angle) * Vehicle.GROUND_PROJECTION)
	shape.points = polygon
	query.shape = shape
	query.transform = Transform2D(0, point)
	return target.get_world_2d().direct_space_state.intersect_shape(query, 1).is_empty()



func _crew_access(car: Vehicle, actor: CharacterBody2D, side: Vector2) -> Vector2:
	var exit := car.exit_position(actor, game._player_bounds, side)
	if exit.is_finite():
		return exit
	var pose := actor.global_transform
	for radius: int in [40, 64, 96, 144, 200]:
		for i in 12:
			pose.origin = car.global_position + Vector2.from_angle(side.angle() + i * TAU / 12) * radius
			if game._player_bounds.has_point(pose.origin) and not actor.test_move(pose, Vector2.ZERO, null, 0.1, true):
				return pose.origin
	return Vector2.INF


func _begin_hook() -> void:
	truck.waiting_for_crew = true
	truck.car.park()
	var toward := truck.car.global_position.direction_to(target.global_position)
	var exit := _crew_access(truck.car, game.player, toward)
	if exit.is_finite():
		officer = OfficerScene.instantiate()
		officer.appearance_seed = truck.driver_seed
		game.get_node("Pedestrians").disembark_driver(exit, truck.car, truck.driver_seed, {}, officer)
		officer.interacting = true
		crew_path = Traffic.LocalPath.new()
		crew_goal = _crew_access(target, officer, -toward)
		if not crew_goal.is_finite():
			crew_goal = exit
		officer.facing = Contact.facing(exit.direction_to(crew_goal))
	elapsed = 0.0
	phase = Phase.HOOK


func _walk_officer_to(point: Vector2, delta: float) -> bool:
	var offset := point - officer.global_position
	if offset.length_squared() <= 8.0 * 8.0:
		officer.advance_walk(0)
		return true
	var step := crew_path.next_step(officer, point, delta, null).limit_length(60 * delta)
	var before := officer.position
	officer.move_and_collide(step)
	var moved := officer.position - before
	if not moved.is_zero_approx():
		officer.facing = Contact.walking_facing(moved, officer.facing)
	officer.advance_walk(moved.length(), delta)
	return false


# Leave the queue open after unloading a driver, even when both doors open
# into moving lanes. Test the person's own footprint at the roadside.
func _driver_exit(side: Vector2, avoid := Vector2.INF) -> Vector2:
	var at := road.path.get_closest_offset(target.position)
	var center := road.path.sample_baked(at)
	var along := road.path.sample_baked(maxf(0, at - 3)).direction_to(road.path.sample_baked(at + 3))
	var right := -along.orthogonal()
	var pose: Transform2D = game.player.global_transform
	for setback: int in [14, 28]:
		for edge: float in [road.road_edges.y + setback, road.road_edges.x - setback]:
			for offset: int in [0, 24, -24, 48, -48]:
				pose.origin = center + right * edge + along * offset
				if pose.origin.distance_to(avoid) > 15 and game._player_bounds.has_point(pose.origin) and not game.player.test_move(pose, Vector2.ZERO, null, 0.1, true):
					return pose.origin
	var exit := _crew_access(target, game.player, side)
	if exit.is_finite() and exit.distance_to(avoid) > 15:
		return exit
	return _crew_access(truck.car, game.player, side)


func _secure() -> void:
	var side := truck.car.global_position.direction_to(target.global_position)
	if is_instance_valid(officer):
		side = officer.global_position.direction_to(target.global_position)
		crew_goal = _crew_access(truck.car, officer, truck.car.global_position.direction_to(officer.global_position))
		if not crew_goal.is_finite():
			crew_goal = officer.global_position
	var lead: Traffic.Trip = traffic.trips.get(target)
	if lead and (lead.contested or lead.responding):
		_finish()
		return
	if target.player_driven or (lead and not lead.claimed):
		var mask: int = game.player.collision_mask
		game.player.set_collision_mask_value(2, true)
		var exit := _driver_exit(side)
		var cabin := target.driver_view as Traffic.CruiserDriver
		var passenger_exit := _driver_exit(-side, exit) if cabin and cabin.passenger else Vector2.ZERO
		game.player.collision_mask = mask
		if not exit.is_finite() or not passenger_exit.is_finite():
			_finish()
			return
		if target.player_driven:
			game._leave_vehicle(exit)
		elif lead:
			var driver := cabin.release_officer() if cabin else null
			game.get_node("Pedestrians").disembark_driver(exit, target, lead.driver_seed, lead.driver_look, driver)
			if cabin and cabin.passenger:
				var passenger := cabin.release_officer(true)
				game.get_node("Pedestrians").disembark_driver(passenger_exit, target, passenger.appearance_seed, {}, passenger)
	if lead:
		lead.claimed = true
		lead.waiting_for_crew = true
	target.park()
	target.show_driver(false)
	target.remove_from_group(&"drivable_vehicles")
	saved_z = target.z_index
	shadow_visible = target.get_node("Sprite/SunShadow").visible
	var bodies: Array[PhysicsBody2D] = [target]
	var trailer := target.get_node_or_null("Trailer") as PhysicsBody2D
	if trailer:
		bodies.append(trailer)
	for body in bodies:
		saved_layers[body] = body.collision_layer
		body.collision_layer = 0
	long_load = trailer != null or target.ground_outline.any(func(p: Vector2): return absf(p.x) > 43)
	if not long_load:
		target.get_node("Sprite/SunShadow").hide()
		target.z_index = truck.car.z_index + 1
	loading_from = target.global_position
	winch_time = clampf(loading_from.distance_to(truck.car.position) / 65.0, WINCH_SECONDS, 6.0)
	elapsed = 0.0


func _pose_load(fraction: float) -> void:
	var heading := truck.car.heading
	var axis := Vector2.from_angle(heading * PI / 4) * Vector2(1, 0.6)
	var reach := -20.0
	if long_load:
		reach = -52.0
		for corner in target.ground_outline:
			reach = minf(reach, -52.0 - corner.x)
	var point := truck.car.global_position + axis * reach + Vector2.UP * (2 if long_load else 14)
	target.global_position = loading_from.lerp(point, smoothstep(0, 1, fraction))
	if target.heading != heading or target.has_node("Trailer"):
		target.heading = heading


func _restore_load() -> void:
	for body: PhysicsBody2D in saved_layers:
		body.collision_layer = saved_layers[body]
	saved_layers.clear()
	target.z_index = saved_z
	target.get_node("Sprite/SunShadow").visible = shadow_visible
	target.add_to_group(&"drivable_vehicles")
	var trip: Traffic.Trip = traffic.trips.get(target)
	if trip:
		trip.waiting_for_crew = false
		trip.parked_by_npc = true
	target.park()


func _dismiss_officer(boarded := false) -> void:
	if is_instance_valid(officer):
		officer.interacting = false
		if boarded and not officer.get_node("Combat").fallen():
			game.get_node("Pedestrians").board_officer(officer)
			officer.free()
	officer = null


func _reset_progress() -> void:
	progress_time = 0
	best_gap = truck.car.position.distance_to(truck.response_target)


func _check_progress(delta: float) -> void:
	leg_time += delta
	progress_time += delta
	var gap := truck.car.position.distance_to(truck.response_target)
	if gap < best_gap - 16:
		_reset_progress()
	# Waiting at a signal is normal. A crew behind a permanently blocked
	# crossing can still work from a standstill after the approach times out.
	if progress_time < STALL_SECONDS and leg_time < 32:
		return
	if leg_time < 32 and (truck.held_by_signal or truck.yielding_to_pedestrian):
		return
	attempt += 1
	if phase == Phase.APPROACH:
		if truck.car.position.distance_to(origin) <= WINCH_REACH:
			_begin_hook()
		elif attempt == 1 and leg_time < 32:
			traffic.assign_response(truck, _staging_point())
		else:
			# Bring the same service truck to a clear turnout on the other side
			# of the queue. Only relocate a truck after checking its whole body.
			var spot := _relief_position()
			if spot.is_finite():
				truck.car.park()
				truck.car.global_position = spot
				truck.car.reset_physics_interpolation()
			_begin_hook()
	elif _space_free(landing, landing_heading) and (attempt >= 2 or leg_time >= 32 or truck.car.position.distance_to(landing) <= WINCH_REACH):
		_begin_unload()
	else:
		_change_drop()
		leg_time = 0
	if phase == Phase.APPROACH or phase == Phase.HAUL:
		_reset_progress()


func _relief_position() -> Vector2:
	var at := road.path.get_closest_offset(origin)
	var pose := truck.car.global_transform
	var extent := truck.car.body_extents[truck.car.heading]
	for offset: int in [96, -96, 144, -144, 200, -200]:
		var along := clampf(at + offset, 4, road.length - 4)
		var center := road.path.sample_baked(along)
		var right := -road.path.sample_baked(along - 4).direction_to(center).orthogonal()
		for lateral: float in [road.road_edges.y + 24, road.road_edges.x - 24, 0.0]:
			pose.origin = center + right * lateral
			if game._map_bounds.encloses(Rect2(pose.origin - extent, extent * 2)) and not truck.car.test_move(pose, Vector2.ZERO, null, 2.0, true):
				return pose.origin
	return Vector2.INF


func _begin_unload() -> void:
	truck.car.park()
	truck.waiting_for_crew = true
	loading_from = target.global_position
	winch_time = clampf(loading_from.distance_to(landing) / 75.0, WINCH_SECONDS, 7.0)
	elapsed = 0.0
	phase = Phase.UNLOAD


func _change_drop() -> void:
	if landing not in rejected_drops:
		rejected_drops.append(landing)
	truck.waiting_for_crew = not _choose_drop(truck.car.position)
	if truck.waiting_for_crew:
		rejected_drops.clear()
		drop_retry = 2.0
		truck.car.park()
	else:
		traffic.assign_response(truck, landing.move_toward(drop_road.path.get_closest_point(landing), 64))
	phase = Phase.HAUL
	_reset_progress()


func cancel_tow_of(vehicle: Vehicle) -> void:
	if target == vehicle:
		_finish()


func _finish() -> void:
	_dismiss_officer()
	if is_instance_valid(target) and not saved_layers.is_empty():
		_restore_load()
	if truck and is_instance_valid(truck.car):
		truck.car.remove_meta(&"on_tow_duty")
		truck.on_tow_duty = false
		traffic.release_response(truck)
	phase = Phase.IDLE
	truck = null
	target = null
	saved_layers.clear()
