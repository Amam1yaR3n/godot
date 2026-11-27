extends Node

const Contact := preload("res://characters/melee_range.gd")
const Combat := preload("res://characters/npc_combat.gd")
const Officer := preload("res://characters/police/officer.gd")
const OfficerScene := preload("res://characters/police/lean/LeanOfficer.tscn")
const Resident := preload("res://characters/crowd/resident.gd")
const ResidentScene := preload("res://characters/crowd/Resident.tscn")
const Appearance := preload("res://characters/crowd/resident_appearance.gd")
const WorldItem := preload("res://characters/items/everyday/world_item.gd")
const PedestrianPath := preload("res://characters/pedestrian_path.gd")
const ITEMS := [
	preload("res://characters/items/everyday/OrangeSoda.tscn"),
	preload("res://characters/items/everyday/TakeawayCoffee.tscn"),
	preload("res://characters/items/everyday/BottledMilk.tscn"),
	preload("res://characters/items/everyday/Sandwich.tscn"),
	preload("res://characters/items/everyday/Croissant.tscn"),
	preload("res://characters/items/everyday/Apple.tscn"),
	preload("res://characters/items/everyday/MobilePhone.tscn"),
]
const CARRIER_ONE_IN := 10
const CONSUME_CHANCE := 0.45
const ROUTES := preload("res://world/main_island/pedestrian_routes.json")
const CELL := 384.0
const INTERVAL := 0.35
const MAX_ACTIVE := 20
const MEMORY_SECONDS := 50.0
const SHOT_REFILL_RADIUS := Combat.SHOT_RADIUS + 220.0

## Optional locks for the ambient wardrobe. Individual placed residents can use their own.
@export var appearance: Appearance
## Zero chooses a new population each playthrough.
@export var population_seed := 0

class Walkway:
	var points := PackedVector2Array()
	var distances := PackedFloat64Array()
	var length := 0.0
	var district: String

	func sample(distance: float) -> Vector2:
		var i := clampi(distances.bsearch(distance), 1, points.size()-1)
		var t := inverse_lerp(distances[i-1], distances[i], distance)
		return points[i-1].lerp(points[i], t)


class Walker:
	var route: Walkway
	var distance: float
	var joining := false
	var direction: int
	var speed: float
	var lateral := 0.0
	var pass_offset := Vector2.ZERO
	var passing: CharacterRig
	var pause := 0.0
	var idle_in: float
	var outside := 0.0
	var slept_at: float
	var simulated_at: float
	var appearance_seed: int
	var look: Dictionary
	var actor: CharacterRig
	var is_officer := false
	var condition := {}
	var carried_item: WorldItem
	var lost_item := false
	var next_use_in := 0.0
	var detour_path := PedestrianPath.new()
	var detour_end := -1.0
	var blocked_time := 0.0

	func location() -> Vector2:
		if condition.get("down", false):
			return condition.position
		return location_at(distance)

	func location_at(at: float) -> Vector2:
		var before := route.sample(maxf(0,at-6))
		var after := route.sample(minf(route.length,at+6))
		return route.sample(at) + before.direction_to(after).orthogonal()*lateral

	func catch_up(seconds: float) -> void:
		var wait := minf(seconds, condition.get("shot_wait", 0.0))
		if wait > 0.0:
			condition.shot_wait -= wait
			seconds -= wait
		# Reflect at route ends, including multiple turns on a short promenade.
		if condition.get("down", false):
			if condition.get("dead", false):
				return
			var remaining: float = condition.get("wake_in", Combat.KNOCKOUT_SECONDS)
			condition.wake_in = maxf(0.0, remaining - seconds)
			if condition.wake_in > 0.0:
				return
			condition.down = false
			condition.remembers_player = true
			seconds -= remaining
		var walking_time := maxf(0.0, seconds - pause)
		pause = maxf(0.0, pause - seconds)
		var phase := distance if direction > 0 else route.length*2-distance
		phase = fposmod(phase + walking_time*speed, route.length*2)
		direction = 1 if phase < route.length else -1
		distance = phase if direction > 0 else route.length*2-phase


var active: Array[Walker] = []
var sleeping: Array[Walker] = []
var _stations := {}
var _recent_shots: Dictionary[Vector2, float] = {}
var _rng := RandomNumberGenerator.new()
var _objects: Node2D
var _elapsed := 0.0
var _until_update := 0.0
var _first := true
var _last_center := Vector2.ZERO
var _clearance := PhysicsShapeQueryParameters2D.new()


func _ready() -> void:
	_objects = get_parent().get_node("Objects")
	if appearance == null:
		appearance = Appearance.new()
	if population_seed:
		_rng.seed = population_seed
	else:
		_rng.randomize()
	var circle := CircleShape2D.new()
	circle.radius = 10
	_clearance.shape = circle
	_clearance.collision_mask = 3
	for data: Array in ROUTES.data:
		var route := Walkway.new()
		route.district = data[0]
		for xy: Array in data[1]:
			var point := Vector2(xy[0], xy[1])
			if not route.points.is_empty():
				route.length += route.points[-1].distance_to(point)
			route.distances.append(route.length)
			route.points.append(point)
		var at := 12.0
		while at < route.length:
			var p := route.sample(at)
			var cell := Vector2i((p/CELL).floor())
			if not _stations.has(cell):
				_stations[cell] = []
			_stations[cell].append([route, at, p])
			at += 64.0
	for shopkeeper in get_tree().get_nodes_in_group("island_shopkeepers"):
		shopkeeper.get_node("Stroll").set_physics_process(false)


func _physics_process(delta: float) -> void:
	_elapsed += delta
	for walker in active:
		_walk(walker, delta)
		_update_item(walker, delta)
	_until_update -= delta
	if _until_update > 0.0:
		return
	_until_update = INTERVAL
	var viewport := get_viewport()
	var view := viewport.get_canvas_transform().affine_inverse() * viewport.get_visible_rect()
	var center := view.get_center()
	var ahead := Vector2.ZERO if _first else ((center-_last_center)*2.5).limit_length(300)
	_last_center = center
	var nearby := view.grow(280).merge(Rect2(view.position + ahead, view.size).grow(280))
	_update_population(view, nearby)
	_first = false


func eject_driver(at: Vector2, car: PhysicsBody2D, driver_seed: int, look: Dictionary = {}, officer: Officer = null) -> CharacterRig:
	var actor := disembark_driver(at, car, driver_seed, look, officer)
	actor.eject_from_vehicle(car)
	return actor


func disembark_driver(at: Vector2, car: PhysicsBody2D, driver_seed: int, look: Dictionary = {}, officer: Officer = null) -> CharacterRig:
	var outward := car.global_position.direction_to(at)
	var walker := Walker.new()
	walker.appearance_seed = driver_seed
	walker.is_officer = officer != null
	if not walker.is_officer:
		walker.look = appearance.resolve(driver_seed) if look.is_empty() else look
	walker.speed = _rng.randf_range(22, 32)
	walker.direction = 1
	walker.idle_in = 8.0
	# Join the nearest sidewalk on this side of the car, at walking speed.
	var best := INF
	var access := PhysicsRayQueryParameters2D.create(at, at, 1)
	var space := car.get_world_2d().direct_space_state
	for station: Array in _nearby_stations(Rect2(at - Vector2(300, 300), Vector2(600, 600))):
		var offset: Vector2 = station[2] - at
		var score := offset.length() + maxf(0, -offset.dot(outward)) * 3.0
		access.to = station[2]
		if score < best and space.intersect_ray(access).is_empty():
			best = score
			walker.route = station[0]
			walker.distance = station[1]
	if not walker.route:
		walker.route = Walkway.new()
		walker.route.points = PackedVector2Array([at, at + outward * 120])
		walker.route.distances = PackedFloat64Array([0, 120])
		walker.route.length = 120
		walker.distance = 24
	walker.joining = true
	_activate(walker, officer)
	walker.actor.position = at
	return walker.actor


func board_officer(officer: Officer) -> void:
	for walker in active:
		if walker.actor == officer:
			active.erase(walker)
			break
	officer.get_parent().remove_child(officer)


func _update_item(walker: Walker, delta := 0.0) -> void:
	var item := walker.carried_item
	if not is_instance_valid(item):
		return
	var actor := walker.actor
	var combat: Combat = actor.get_node("Combat")
	if combat.fallen() and item.drops_when_hit:
		item.reparent(_objects, false)
		item.finish_use(actor, false)
		walker.lost_item = true
		walker.carried_item = null
		return
	var can_hold := not combat.busy() and not actor.ejecting() and not actor.interacting
	item.held_sprite.visible = can_hold
	if not can_hold:
		item.consuming = false
		item.elapsed = 0.0
		return
	if not item.shows_clock and not item.consuming:
		walker.next_use_in -= delta
		if walker.next_use_in <= 0:
			walker.next_use_in = _rng.randf_range(6.0, 16.0)
			item.consuming = _rng.randf() < CONSUME_CHANCE
	if item.advance_hold(actor, delta):
		item.finish_use(actor, true)
		walker.lost_item = true
		walker.carried_item = null


func _walk(walker: Walker, delta: float) -> void:
	var actor := walker.actor
	if actor.ejecting():
		actor.advance_ejection(delta)
		return
	if actor.get_node("Combat").busy():
		return
	if actor.interacting or walker.pause > 0.0:
		walker.pause = maxf(0,walker.pause-delta)
		actor.advance_walk(0)
		return
	var stride := walker.speed * delta
	var next := clampf(walker.distance + walker.direction * stride, 0.0, walker.route.length)
	if walker.joining:
		next = walker.distance
	var goal := walker.location_at(next)
	var ahead := walker.location_at(clampf(next + 12 * walker.direction, 0, walker.route.length))
	var forward := actor.position.direction_to(goal) if walker.joining else goal.direction_to(ahead)
	if forward.is_zero_approx():
		forward = actor.position.direction_to(goal)
	if walker.detour_end >= 0.0:
		_follow_detour(walker, delta)
		return
	if walker.pass_offset.is_zero_approx() and not forward.is_zero_approx():
		var probe := KinematicCollision2D.new()
		if actor.test_move(actor.global_transform, forward * 18, probe):
			if not probe.get_collider() is CharacterRig:
				walker.detour_end = clampf(walker.distance + walker.direction * 96, 0, walker.route.length)
				_follow_detour(walker, delta)
				return
			for side: float in [1.0, -1.0]:
				var offset := forward.orthogonal() * side * 15.0
				if not actor.test_move(actor.global_transform, offset):
					walker.pass_offset = offset
					walker.passing = probe.get_collider() as CharacterRig
					break
	var steering_goal := goal
	if not walker.joining and (not walker.pass_offset.is_zero_approx() or actor.position.distance_to(goal) > stride + 1):
		steering_goal = ahead
	var motion := (steering_goal + walker.pass_offset - actor.position).limit_length(stride)
	var start := actor.position
	var hit := actor.move_and_collide(motion)
	var moved := actor.position - start
	actor.advance_walk(moved.length())
	if moved.length_squared() > 0.0001:
		var facing := Contact.walking_facing(motion, actor.facing)
		if facing != actor.facing:
			actor.facing = facing
	if hit:
		walker.pause = 0.45
		walker.passing = null
		walker.pass_offset = Vector2.ZERO
		if not walker.joining and not hit.get_collider() is CharacterRig:
			walker.direction *= -1
		return
	if not walker.pass_offset.is_zero_approx():
		var keep_passing := is_instance_valid(walker.passing)
		if keep_passing:
			var separation := walker.passing.global_position - actor.global_position
			keep_passing = separation.dot(forward) > -14.0 and separation.length_squared() < 48.0 * 48.0
		var reached_join := walker.joining and actor.position.distance_to(goal + walker.pass_offset) <= stride
		if not keep_passing or next == 0 or next == walker.route.length or reached_join:
			walker.passing = null
			walker.pass_offset = Vector2.ZERO
	if walker.joining:
		walker.joining = actor.position.distance_to(goal) > stride
		return
	# While stepping aside or returning, advance only as far as we actually walked along the route.
	if goal.distance_squared_to(actor.position) < 0.0001:
		walker.distance = next
	else:
		walker.distance = move_toward(walker.distance, next, maxf(0, moved.dot(forward)))
	if (next <= 0 or next >= walker.route.length) and actor.position.distance_to(goal) <= stride:
		walker.distance = next
		walker.direction *= -1
		walker.passing = null
		walker.pass_offset = Vector2.ZERO
		walker.pause = _rng.randf_range(1.2,4.5)
	walker.idle_in -= delta
	if walker.idle_in <= 0:
		walker.pause = _rng.randf_range(1.0, 4.0)
		walker.idle_in = _rng.randf_range(8, 28)
		actor.facing = CharacterRig.Facing.FRONT


func _follow_detour(walker: Walker, delta: float) -> void:
	var actor := walker.actor
	var goal := walker.location_at(walker.detour_end)
	var start := actor.position
	var step := walker.detour_path.next_step(actor, goal, delta, null).limit_length(walker.speed * delta)
	actor.move_and_collide(step)
	var moved := actor.position - start
	actor.advance_walk(moved.length())
	if moved.length_squared() > 0.0001:
		actor.facing = Contact.walking_facing(moved, actor.facing)
		walker.blocked_time = 0.0
	else:
		walker.blocked_time += delta
	if actor.position.distance_to(goal) < 2.0:
		walker.distance = walker.detour_end
		walker.joining = false
	elif walker.blocked_time < 1.5:
		return
	else:
		walker.direction *= -1
		walker.joining = true
	walker.detour_end = -1.0
	walker.blocked_time = 0.0


func _nearby_stations(bounds: Rect2) -> Array:
	var stations := []
	var begin := Vector2i((bounds.position/CELL).floor())
	var end := Vector2i((bounds.end/CELL).floor())
	for y in range(begin.y, end.y+1):
		for x in range(begin.x, end.x+1):
			for station: Array in _stations.get(Vector2i(x,y), []):
				if bounds.has_point(station[2]):
					stations.append(station)
	return stations


func _clear(point: Vector2) -> bool:
	_clearance.transform = Transform2D(0, point)
	return _objects.get_world_2d().direct_space_state.intersect_shape(_clearance, 1).is_empty()


func on_gunshot(at: Vector2) -> void:
	_recent_shots[at.snapped(Vector2(64, 64))] = _elapsed + Combat.SHOT_QUIET_SECONDS


func _near_gunfire(point: Vector2) -> bool:
	for origin in _recent_shots:
		if origin.distance_squared_to(point) <= SHOT_REFILL_RADIUS * SHOT_REFILL_RADIUS:
			return true
	return false


func _update_population(view: Rect2, nearby: Rect2) -> void:
	for origin: Vector2 in _recent_shots.keys():
		if _recent_shots[origin] <= _elapsed:
			_recent_shots.erase(origin)
	var quiet_street := _near_gunfire(view.get_center())
	var visible_area := view.grow(50)
	var retention := nearby.grow(220)
	var local_count := 0
	for walker in active.duplicate():
		if nearby.has_point(walker.actor.position):
			local_count += 1
		if retention.has_point(walker.actor.position) or walker.actor.interacting:
			walker.outside = 0
		else:
			walker.outside += INTERVAL
			if walker.outside >= 3.0:
				walker.slept_at = _elapsed
				walker.simulated_at = _elapsed
				walker.condition = walker.actor.get_node("Combat").save_condition()
				walker.carried_item = null
				walker.actor.queue_free()
				walker.actor = null
				active.erase(walker)
				sleeping.append(walker)
	for i in range(sleeping.size()-1, -1, -1):
		var walker := sleeping[i]
		if _elapsed-walker.slept_at > MEMORY_SECONDS:
			sleeping.remove_at(i)
			continue
		walker.catch_up(_elapsed - walker.simulated_at)
		# Keep expiry relative to retirement. Advance only once per management tick.
		walker.simulated_at = _elapsed
		var p := walker.location()
		if walker.condition.get("shot_wait", 0.0) > 0.0:
			continue
		if not walker.condition.get("down", false) and (quiet_street or _near_gunfire(p)):
			continue
		if nearby.has_point(p) and not visible_area.has_point(p) and active.size() < MAX_ACTIVE and (walker.condition.get("down", false) or _clear(p)):
			sleeping.remove_at(i)
			_activate(walker)
			local_count += 1
	while sleeping.size() > 48:
		sleeping.pop_front()
	if quiet_street:
		return
	var stations := _nearby_stations(nearby)
	var target := 5
	for station: Array in stations:
		if station[0].district == "shops" and view.grow(100).has_point(station[2]):
			target = 10
			break
		if station[0].district in ["shore", "beach"] and view.grow(100).has_point(station[2]):
			target = 4
	var budget := target if _first else 2
	if _first:
		var on_screen := _nearby_stations(view.grow(-20))
		while not on_screen.is_empty() and local_count < ceili(target*0.55):
			var i := _rng.randi_range(0,on_screen.size()-1)
			var station: Array = on_screen.pop_at(i)
			if not _near_gunfire(station[2]) and _clear(station[2]) and _spaced(station[2]):
				_spawn(station, view.get_center())
				local_count += 1
				budget -= 1
	for attempt in mini(80, stations.size()):
		if local_count >= target or budget == 0 or active.size() >= MAX_ACTIVE:
			break
		var index := _rng.randi_range(0, stations.size()-1)
		var station: Array = stations[index]
		stations[index] = stations.back()
		stations.pop_back()
		var point: Vector2 = station[2]
		if visible_area.has_point(point) or _near_gunfire(point):
			continue
		if _feeds_view(station, view) and _clear(point) and _spaced(point):
			_spawn(station, view.get_center())
			local_count += 1
			budget -= 1


func _feeds_view(station: Array, view: Rect2) -> bool:
	var route: Walkway = station[0]
	for offset: int in [-384,-192,-64,64,192,384]:
		if view.has_point(route.sample(clampf(station[1]+offset,0,route.length))):
			return true
	return false


func _spaced(point: Vector2) -> bool:
	for walker in active:
		if walker.actor.position.distance_squared_to(point) < 48.0*48.0:
			return false
	return true


func _spawn(station: Array, center: Vector2) -> void:
	var walker := Walker.new()
	walker.route = station[0]
	walker.distance = station[1]
	var ahead := walker.route.sample(minf(walker.distance+8,walker.route.length))
	var toward_camera := (ahead-walker.location()).dot(center-walker.location()) > 0
	walker.direction = 1 if toward_camera else -1
	if _rng.randf() < 0.22:
		walker.direction *= -1
	walker.lateral = 6.0 * walker.direction
	if not _clear(walker.location()):
		walker.lateral = 0
	walker.speed = _rng.randf_range(16, 32)
	walker.idle_in = _rng.randf_range(5, 24)
	for attempt in 6:
		walker.appearance_seed = _rng.randi()
		walker.look = appearance.resolve(walker.appearance_seed, walker.route.district == "beach")
		var similar := false
		for other in active:
			if not other.is_officer and other.look.body_shape == walker.look.body_shape and other.look.shirt_color == walker.look.shirt_color:
				similar = true
				break
		if not similar:
			break
	_activate(walker)


func _activate(walker: Walker, officer: Officer = null) -> void:
	walker.passing = null
	walker.pass_offset = Vector2.ZERO
	walker.detour_end = -1.0
	walker.blocked_time = 0.0
	if walker.is_officer:
		if officer == null:
			officer = OfficerScene.instantiate()
			officer.appearance_seed = walker.appearance_seed
		officer.get_node("Stroll").process_mode = Node.PROCESS_MODE_DISABLED
		officer.collision_mask = 3
		walker.actor = officer
	else:
		var resident: Resident = ResidentScene.instantiate()
		resident.appearance = appearance
		resident.appearance_seed = walker.appearance_seed
		resident.look = walker.look
		walker.actor = resident
	walker.actor.position = walker.location()
	walker.outside = 0
	_objects.add_child(walker.actor)
	if not walker.is_officer and not walker.lost_item:
		var slot := posmod(hash([walker.appearance_seed, &"carried_item"]), ITEMS.size() * CARRIER_ONE_IN)
		if slot < ITEMS.size():
			walker.carried_item = ITEMS[slot].instantiate()
			walker.actor.add_child(walker.carried_item)
			walker.carried_item.take_in_hand(walker.actor)
			if not walker.carried_item.shows_clock and walker.next_use_in <= 0:
				walker.next_use_in = _rng.randf_range(6.0, 16.0)
	if not walker.condition.is_empty():
		walker.actor.get_node("Combat").restore_condition(walker.condition)
		walker.condition.clear()
	_update_item(walker)
	active.append(walker)
