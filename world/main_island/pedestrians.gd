extends Node

signal occupant_disembarked(car: PhysicsBody2D, occupant_seed: int, actor: CharacterRig)

const Bubbles := preload("res://ui/npc_bubbles/npc_bubbles.gd")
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
const ShopInterior := preload("res://buildings/corner_mart/interior/sunmart_interior.gd")
const VISIT_RADIUS := 124.0
const VISIT_CHANCE := 0.30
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
	var crossings: Array = []
	var turns: Dictionary[int, Array] = {}

	func on_crossing(at: float) -> bool:
		for gate: Array in crossings:
			if at > gate[0] and at < gate[1]:
				return true
		return false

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
	var last_yield := -INF
	var pause := 0.0
	var idle_in: float
	var outside := 0.0
	var slept_at: float
	var simulated_at: float
	var appearance_seed: int
	var look: Dictionary
	var deferred_walk_time := 0.0
	var actor: CharacterRig
	var is_officer := false
	var police_armor: Combat.Armor
	var condition := {}
	var carried_item: WorldItem
	var lost_item := false
	var next_use_in := 0.0
	var obstacle_probe := KinematicCollision2D.new()
	var probe_in := 0.0
	var detour_path := PedestrianPath.new()
	var detour_end := -1.0
	var failed_detours := PackedVector2Array()
	var detour_goal: Vector2
	var detour_alongside := false
	var detour_route: Walkway
	var detour_direction: int
	var blocked_time := 0.0
	var visit_door: StorefrontDoor
	var check_visit_at := 0.0
	var leave_at := 0.0

	func location() -> Vector2:
		if condition.get("down", false):
			return condition.position
		return location_at(distance)

	func location_at(at: float) -> Vector2:
		# Inside one straight segment the three samples share exactly the same tangent.
		var i := clampi(route.distances.bsearch(at), 1, route.points.size() - 1)
		var t := inverse_lerp(route.distances[i - 1], route.distances[i], at)
		var center := route.points[i - 1].lerp(route.points[i], t)
		if is_zero_approx(lateral):
			return center
		if at - 6 >= route.distances[i - 1] and at + 6 <= route.distances[i]:
			return center + route.points[i - 1].direction_to(route.points[i]).orthogonal() * lateral
		var before := route.sample(maxf(0,at-6))
		var after := route.sample(minf(route.length,at+6))
		return center + before.direction_to(after).orthogonal()*lateral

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


var _routes: Array[Walkway] = []
var active: Array[Walker] = []
var sleeping: Array[Walker] = []
var _pending_returns: Array[Walker] = []
var _starting_stations: Array[Array] = []
var _pending_stations: Array[Array] = []
var _spawn_area := Rect2()
const AppearanceBudget := preload("res://world/main_island/appearance_budget.gd")
var _customers: Dictionary[Vector2, Walker] = {}
var _stations := {}
var _recent_shots: Dictionary[Vector2, float] = {}
var _rng := RandomNumberGenerator.new()
@onready var _bubbles := get_node_or_null("../NpcBubbles") as Bubbles
@onready var _traffic: Node = $"../Traffic"
var _objects: Node2D
var _elapsed := 0.0
var _mobile := OS.has_feature("web") and "--mobile-web-budget" in OS.get_cmdline_user_args()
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
		if data.size() > 2:
			route.crossings = data[2]
		if data.size() > 3:
			for turn: Array in data[3]:
				var at := int(turn[0])
				if not route.turns.has(at):
					route.turns[at] = []
				route.turns[at].append(turn)
		_routes.append(route)
		for xy: Array in data[1]:
			var point := Vector2(xy[0], xy[1])
			if not route.points.is_empty():
				route.length += route.points[-1].distance_to(point)
			route.distances.append(route.length)
			route.points.append(point)
		var at := 12.0
		while at < route.length:
			if route.on_crossing(at):
				at += 64.0
				continue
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
	var full_rate := Rect2()
	if _mobile:
		var vp := get_viewport()
		full_rate = (vp.canvas_transform.affine_inverse() * vp.get_visible_rect()).grow(128.0)
	var tick := Engine.get_physics_frames()
	for i in range(active.size() - 1, -1, -1):
		var walker := active[i]
		var step := delta + walker.deferred_walk_time
		# Distant civilians still sweep their complete motion. Emergency and crew
		# behavior use the regular tick, as do walkers approaching the screen.
		if _mobile and not full_rate.has_point(walker.actor.global_position) and not walker.is_officer \
				and not walker.actor.interacting and not walker.actor.ejecting() and (tick + walker.actor.get_instance_id()) % 3 != 0:
			walker.deferred_walk_time = step
			continue
		walker.deferred_walk_time = 0
		_walk(walker, step)
		if walker.actor.is_inside_tree():
			_update_item(walker, step)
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
	occupant_disembarked.emit(car, driver_seed, walker.actor)
	return walker.actor


func board_officer(officer: Officer) -> void:
	board_driver(officer)


func board_driver(actor: CharacterRig) -> void:
	for walker in active:
		if walker.actor == actor:
			active.erase(walker)
			break
	actor.get_parent().remove_child(actor)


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
		if _bubbles:
			_bubbles.remark(actor, "drink" if item.use_label.begins_with("喝") else "snack")
		item.finish_use(actor, true)
		walker.lost_item = true
		walker.carried_item = null


func _curb_limit(walker: Walker, target: float) -> float:
	for gate: Array in walker.route.crossings:
		var curb: float = gate[0] if walker.direction > 0 else gate[1]
		if (walker.distance-curb)*walker.direction <= 0 and (target-curb)*walker.direction >= 0:
			if not _traffic.pedestrians_may_enter(int(gate[2])):
				return curb
	return target


func _take_sidewalk_turn(walker: Walker, before: float) -> bool:
	var route := walker.route
	if route.turns.is_empty():
		return false
	var direction := walker.direction
	for at in range(roundi(before) + direction, roundi(walker.distance) + direction, direction):
		if not route.turns.has(at):
			continue
		for turn: Array in route.turns[at]:
			if int(turn[1]) != direction:
				continue
			# A passing resident sometimes takes the crossing. On the far
			# sidewalk, continue along the block whenever the routes connect.
			if route.crossings.is_empty() and _rng.randf() >= 0.35:
				continue
			walker.route = _routes[int(turn[2])]
			walker.distance = clampf(turn[3], 0.0, walker.route.length)
			walker.direction = int(turn[4])
			walker.lateral = 6.0 * walker.direction
			walker.joining = true
			walker.passing = null
			walker.pass_offset = Vector2.ZERO
			return true
	return false


func _walk(walker: Walker, delta: float) -> void:
	var actor := walker.actor
	if actor.ejecting():
		actor.advance_ejection(delta)
		return
	var combat: Combat = actor.get_node("Combat")
	if is_instance_valid(walker.visit_door):
		if not combat.busy() and not actor.interacting:
			_approach_shop(walker, delta)
			return
		_cancel_visit(walker)
	if combat.busy():
		return
	if actor.interacting or walker.pause > 0.0:
		walker.pause = maxf(0,walker.pause-delta)
		combat.advance_gait(0, delta)
		return
	if walker.detour_end >= 0:
		_follow_detour(walker, delta)
		return
	var stride := walker.speed * delta
	var next := clampf(walker.distance + walker.direction * stride, 0.0, walker.route.length)
	var look_at := clampf(next + 12 * walker.direction, 0, walker.route.length)
	if not walker.route.crossings.is_empty() and not walker.joining:
		next = _curb_limit(walker, next)
		look_at = _curb_limit(walker, look_at)
		if next == walker.distance and look_at == next and next > 0 and next < walker.route.length:
			combat.advance_gait(0, delta)
			return
	if walker.joining:
		next = walker.distance
	var goal := walker.location_at(next)
	var ahead := walker.location_at(look_at)
	var forward := actor.position.direction_to(goal) if walker.joining else goal.direction_to(ahead)
	if forward.is_zero_approx():
		forward = actor.position.direction_to(goal)
	# The predictive sweep looks 18 units ahead. Actual movement still collides every tick.
	walker.probe_in -= delta
	if walker.probe_in <= 0.0 and walker.pass_offset.is_zero_approx() and not forward.is_zero_approx():
		walker.probe_in = minf(0.08, 2.0 / maxf(walker.speed, 1.0))
		var probe := walker.obstacle_probe
		if actor.test_move(actor.global_transform, forward * 18, probe):
			if not probe.get_collider() is CharacterRig:
				_plan_detour(walker)
				return
			for side: float in [1.0, -1.0]:
				var offset := forward.orthogonal() * side * 15.0
				if not actor.test_move(actor.global_transform, offset):
					walker.pass_offset = offset
					walker.passing = probe.get_collider() as CharacterRig
					if _bubbles:
						_bubbles.remark(actor, "impatient" if _elapsed - walker.last_yield < 10.0 else "passing")
					walker.last_yield = _elapsed
					break
	var steering_goal := goal
	if not walker.joining and (not walker.pass_offset.is_zero_approx() or actor.position.distance_to(goal) > stride + 1):
		steering_goal = ahead
	var motion := (steering_goal + walker.pass_offset - actor.position).limit_length(stride)
	var start := actor.position
	var hit := actor.move_and_collide(motion)
	var moved := actor.position - start
	combat.advance_gait(moved.length(), delta)
	if moved.length_squared() > 0.0001:
		var facing := Contact.walking_facing(motion, actor.facing)
		if facing != actor.facing:
			actor.facing = facing
	if hit:
		var bumped := hit.get_collider() as CharacterRig
		if _bubbles and bumped:
			if bumped != _bubbles.listener and randf() < 0.5:
				_bubbles.remark(bumped, "pushed")
			else:
				_bubbles.remark(actor, "sorry")
		walker.passing = null
		walker.pass_offset = Vector2.ZERO
		_plan_detour(walker)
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
	var before := walker.distance
	if goal.distance_squared_to(actor.position) < 0.0001:
		walker.distance = next
	else:
		walker.distance = move_toward(walker.distance, next, maxf(0, moved.dot(forward)))
	if _take_sidewalk_turn(walker, before):
		return
	if (next <= 0 or next >= walker.route.length) and actor.position.distance_to(goal) <= stride:
		walker.distance = next
		walker.direction *= -1
		walker.passing = null
		walker.pass_offset = Vector2.ZERO
		walker.pause = _rng.randf_range(1.2,4.5)
	walker.idle_in -= delta
	if walker.idle_in <= 0 and not walker.route.on_crossing(walker.distance):
		walker.pause = _rng.randf_range(1.0, 4.0)
		if _bubbles:
			_bubbles.rest(actor)
		walker.idle_in = _rng.randf_range(8, 28)
		actor.facing = CharacterRig.Facing.FRONT


func _consider_visit(walker: Walker) -> void:
	if _elapsed < walker.check_visit_at or walker.is_officer or walker.visit_door:
		return
	walker.check_visit_at = _elapsed + _rng.randf_range(3.0, 6.0)
	var actor := walker.actor
	if walker.joining or walker.detour_end >= 0 or walker.route.on_crossing(walker.distance):
		return
	if actor.interacting or actor.ejecting() or actor.get_node("Combat").busy() or _rng.randf() >= VISIT_CHANCE:
		return
	var best := VISIT_RADIUS * VISIT_RADIUS
	for door: StorefrontDoor in get_tree().get_nodes_in_group(&"enterable_doors"):
		var offset := door.to_global(door.approach) - actor.global_position
		var distance := offset.length_squared()
		if door.closed_for_recovery or distance >= best or _customers.has(door.global_position):
			continue
		# Stay on the frontage side of the street.
		var depth := door.to_local(actor.global_position).dot(door.approach.normalized())
		if depth < 4 or depth > 80 or actor.test_move(actor.global_transform, offset):
			continue
		best = distance
		walker.visit_door = door
	if walker.visit_door:
		walker.joining = true
		walker.pass_offset = Vector2.ZERO
		walker.passing = null
		walker.blocked_time = 0.0


func _cancel_visit(walker: Walker) -> void:
	walker.visit_door = null
	walker.check_visit_at = _elapsed + 24.0
	walker.joining = true


func _approach_shop(walker: Walker, delta: float) -> void:
	var door := walker.visit_door
	var actor := walker.actor
	if not door.is_inside_tree() or door.closed_for_recovery or _customers.has(door.global_position):
		_cancel_visit(walker)
		return
	var goal := door.to_global(door.approach)
	var at_door := actor.global_position.distance_squared_to(goal) <= 25.0
	if at_door:
		if not door.opened:
			door.toggle()
		if door.progress < 1.0:
			actor.facing = CharacterRig.Facing.BACK
			actor.advance_walk(0)
			return
		goal = door.threshold_position()
	var step := (goal - actor.global_position).limit_length(walker.speed * delta)
	var start := actor.global_position
	if _traffic.detour_may_step(start, start + step):
		actor.move_and_collide(step)
	var moved := actor.global_position - start
	actor.get_node("Combat").advance_gait(moved.length(), delta)
	if not moved.is_zero_approx():
		actor.facing = Contact.walking_facing(moved, actor.facing)
	if at_door and actor.global_position.distance_squared_to(goal) <= 1.0:
		walker.leave_at = _elapsed + _rng.randf_range(10.0, 24.0)
		_customers[door.global_position] = walker
		active.erase(walker)
		_objects.remove_child(actor)
	elif moved.length_squared() < step.length_squared() * 0.1:
		walker.blocked_time += delta
		if walker.blocked_time >= 0.8:
			_cancel_visit(walker)
	else:
		walker.blocked_time = 0.0


func _update_customers(retention: Rect2) -> void:
	for point: Vector2 in _customers.keys():
		var walker := _customers[point]
		if _elapsed < walker.leave_at:
			continue
		var door := walker.visit_door
		if retention.has_point(point) and not is_instance_valid(door):
			for loaded: StorefrontDoor in get_tree().get_nodes_in_group(&"enterable_doors"):
				if loaded.global_position == point:
					door = loaded
					walker.visit_door = loaded
					break
		if not retention.has_point(point) or not is_instance_valid(door) or not door.is_inside_tree() or door.closed_for_recovery:
			walker.condition = walker.actor.get_node("Combat").save_condition()
			walker.carried_item = null
			walker.actor.free()
			walker.actor = null
			walker.slept_at = _elapsed
			walker.simulated_at = _elapsed
			sleeping.append(walker)
		elif _near_gunfire(point):
			continue
		else:
			var threshold := door.threshold_position()
			var feet: CollisionShape2D = walker.actor.get_node("Feet")
			var query := PhysicsShapeQueryParameters2D.new()
			query.shape = feet.shape
			query.transform = Transform2D(walker.actor.rotation, walker.actor.scale, 0, threshold) * feet.transform
			query.collision_mask = walker.actor.collision_mask
			if not _objects.get_world_2d().direct_space_state.intersect_shape(query, 1).is_empty():
				continue
			if not door.opened:
				door.toggle()
			if door.progress < 1.0:
				continue
			walker.actor.position = _objects.to_local(threshold)
			walker.actor.facing = CharacterRig.Facing.FRONT
			_objects.add_child(walker.actor)
			active.append(walker)
		_customers.erase(point)
		_cancel_visit(walker)


func show_customer(door: StorefrontDoor, shop: ShopInterior) -> void:
	var walker := _customers.get(door.global_position) as Walker
	if walker and walker.leave_at > _elapsed:
		shop.receive_customer(walker.actor, walker.leave_at - _elapsed)


func leave_interior(shop: ShopInterior) -> void:
	var actor: CharacterRig = shop.customer
	if actor:
		var remaining: float = shop.release_customer()
		for walker: Walker in _customers.values():
			if walker.actor == actor:
				walker.leave_at = _elapsed + remaining
				break


func _exit_tree() -> void:
	for walker: Walker in _customers.values():
		if is_instance_valid(walker.actor) and not walker.actor.get_parent():
			walker.actor.free()


# Find a place to rejoin beyond the obstruction, even if several successive
# points of the normal walk are inside parked vehicles or scenery.
func _plan_detour(walker: Walker, after := -1.0) -> void:
	if after < 0:
		walker.failed_detours.clear()
	var direction := walker.direction
	var route := walker.route
	var limit := clampf(walker.distance + 352 * direction, 0, route.length)
	var at := walker.distance if after < 0 else after
	while at != limit:
		at = move_toward(at, limit, 64 if at == walker.distance else 32)
		var goal := walker.location_at(at)
		if not walker.failed_detours.has(goal) and _can_stand(walker.actor, goal):
			_set_detour(walker, route, at, direction, goal)
			return
	# A long obstruction can cover the entire stretch ahead. Keep making
	# progress alongside it and look for a way back after each segment.
	at = move_toward(walker.distance, limit, 96)
	if at != walker.distance:
		var line := route.sample(walker.distance).direction_to(route.sample(at))
		var best_cost := INF
		var best_point := Vector2.INF
		for width: int in [24, 48, 80, 128]:
			for side: int in [-1, 1]:
				var point := walker.location_at(at) + line.orthogonal() * width * side
				var cost := walker.actor.position.distance_squared_to(point)
				if cost < best_cost and not walker.failed_detours.has(point) and _can_stand(walker.actor, point):
					best_cost = cost
					best_point = point
		if best_point.is_finite():
			_set_detour(walker, route, at, direction, best_point)
			walker.detour_alongside = true
			return
	# A blocked landing or dead end can lead straight onto another nearby walk.
	var feet := walker.actor.position
	var behind := clampf(walker.distance - 8 * direction, 0, route.length)
	var forward := route.sample(behind).direction_to(route.sample(limit))
	var best := INF
	var choice: Array = []
	for station: Array in _nearby_stations(Rect2(feet - Vector2(256, 256), Vector2(512, 512))):
		var offset: Vector2 = station[2] - feet
		if station[0] == route or offset.dot(forward) < 16:
			continue
		var score := offset.length() + absf(offset.cross(forward))
		if score < best and not walker.failed_detours.has(station[2]) and _can_stand(walker.actor, station[2]):
			best = score
			choice = station
	if not choice.is_empty():
		var other: Walkway = choice[0]
		var along := other.sample(minf(other.length, choice[1] + 6)) - other.sample(maxf(0, choice[1] - 6))
		_set_detour(walker, other, choice[1], 1 if along.dot(forward) >= 0 else -1, choice[2])
	else:
		walker.detour_end = -1
		walker.detour_route = null
		walker.pause = 0.8


func _can_stand(actor: CharacterRig, point: Vector2) -> bool:
	var pose := actor.global_transform
	pose.origin = point
	return not actor.test_move(pose, Vector2.ZERO, null, 0.08, true)


func _set_detour(walker: Walker, route: Walkway, at: float, direction: int, goal: Vector2) -> void:
	walker.detour_goal = goal
	walker.detour_alongside = false
	walker.detour_route = route
	walker.detour_end = at
	walker.detour_direction = direction
	walker.detour_path = PedestrianPath.new()
	walker.blocked_time = 0
	walker.pass_offset = Vector2.ZERO
	walker.passing = null


func _follow_detour(walker: Walker, delta: float) -> void:
	var actor := walker.actor
	var goal := walker.detour_goal
	var start := actor.position
	var step := walker.detour_path.next_step(actor, goal, delta, null).limit_length(walker.speed * delta)
	var combat: Combat = actor.get_node("Combat")
	if _traffic and not _traffic.detour_may_step(start, start + step):
		combat.advance_gait(0, delta)
		return
	actor.move_and_collide(step)
	var moved := actor.position - start
	combat.advance_gait(moved.length(), delta)
	if moved.length_squared() > 0.0001:
		actor.facing = Contact.walking_facing(moved, actor.facing)
		walker.blocked_time = 0.0
	else:
		walker.blocked_time += delta
	if actor.position.distance_to(goal) < 2.0:
		var same_route := walker.route == walker.detour_route
		walker.route = walker.detour_route
		walker.distance = walker.detour_end
		walker.direction = walker.detour_direction
		walker.joining = false
		walker.detour_end = -1
		walker.detour_route = null
		if walker.detour_alongside and walker.distance != 0 and walker.distance != walker.route.length:
			_plan_detour(walker)
		elif not same_route:
			walker.lateral = 0
		elif walker.distance == 0 or walker.distance == walker.route.length:
			if not _take_sidewalk_turn(walker, walker.distance - walker.direction):
				walker.direction *= -1
	elif walker.blocked_time >= 0.9:
		walker.failed_detours.append(goal)
		_plan_detour(walker, walker.detour_end if walker.route == walker.detour_route else walker.distance)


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
	_starting_stations.clear()
	_pending_returns.clear()
	_pending_stations.clear()
	_spawn_area = nearby
	var quiet_street := _near_gunfire(view.get_center())
	var visible_area := view.grow(50)
	var retention := nearby.grow(220)
	_update_customers(retention)
	var local_count := 0
	for walker in active.duplicate():
		if nearby.has_point(walker.actor.position):
			_consider_visit(walker)
			local_count += 1
		if retention.has_point(walker.actor.position) or walker.actor.interacting:
			walker.outside = 0
		else:
			walker.outside += INTERVAL
			if walker.outside >= (1.2 if AppearanceBudget.limited else 3.0):
				walker.visit_door = null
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
		if not walker.condition.get("down", false) and (quiet_street or _near_gunfire(p) or walker.route.on_crossing(walker.distance)):
			continue
		if nearby.has_point(p) and not visible_area.has_point(p) and active.size() + _customers.size() < MAX_ACTIVE and (walker.condition.get("down", false) or _clear(p)):
			_pending_returns.append(walker)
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
	if AppearanceBudget.limited:
		target = mini(target, 3)
	var center := view.get_center()
	_pending_returns.sort_custom(func(a: Walker, b: Walker):
		return a.location().distance_squared_to(center) < b.location().distance_squared_to(center))
	var budget := target if _first else 2
	if _first:
		var on_screen := _nearby_stations(view.grow(-20))
		while not on_screen.is_empty() and local_count < ceili(target*0.55):
			var i := _rng.randi_range(0,on_screen.size()-1)
			var station: Array = on_screen.pop_at(i)
			if not _near_gunfire(station[2]) and _clear(station[2]) and _spaced(station[2]):
				_starting_stations.append(station)
				local_count += 1
				budget -= 1
	if budget <= 0 or local_count >= target or active.size() + _customers.size() >= MAX_ACTIVE:
		return
	# Shortlist a random sample, then fill from the routes nearest the approaching camera.
	var focus := center + (nearby.get_center() - center) * 2
	var candidates: Array[Array] = []
	for attempt in mini(80, stations.size()):
		var index := _rng.randi_range(0, stations.size()-1)
		var station: Array = stations[index]
		stations[index] = stations.back()
		stations.pop_back()
		if not visible_area.has_point(station[2]):
			candidates.append(station)
	candidates.sort_custom(func(a: Array, b: Array):
		return focus.distance_squared_to(a[2]) < focus.distance_squared_to(b[2]))
	for station in candidates:
		if local_count >= target or budget <= 0 or active.size() + _customers.size() + _pending_stations.size() >= MAX_ACTIVE:
			break
		if _feeds_view(station, view) and not _near_gunfire(station[2]) and _clear(station[2]) and _spaced(station[2]):
			_pending_stations.append(station)
			local_count += 1
			budget -= 1


func _process(_delta: float) -> void:
	if not is_physics_processing() or (_starting_stations.is_empty() and _pending_returns.is_empty() and _pending_stations.is_empty()):
		return
	if active.size() + _customers.size() >= MAX_ACTIVE or not AppearanceBudget.claim():
		return
	var vp := get_viewport()
	var view := vp.get_canvas_transform().affine_inverse() * vp.get_visible_rect()
	var visible_area := view.grow(50)
	var quiet := _near_gunfire(view.get_center())
	while not _starting_stations.is_empty():
		var station: Array = _starting_stations.pop_front()
		var at: Vector2 = station[2]
		if not quiet and view.get_center().distance_squared_to(_last_center) < 32.0 ** 2 and view.has_point(at) and not _near_gunfire(at) and _clear(at) and _spaced(at):
			_spawn(station, view.get_center())
			return
	while not _pending_returns.is_empty():
		var walker: Walker = _pending_returns.pop_front()
		var at := walker.location()
		if not sleeping.has(walker) or _elapsed - walker.slept_at > MEMORY_SECONDS:
			continue
		if visible_area.has_point(at) or not _spawn_area.has_point(at) or not view.grow(640).has_point(at):
			continue
		if not walker.condition.get("down", false) and (quiet or _near_gunfire(at) or not _clear(at)):
			continue
		sleeping.erase(walker)
		_activate(walker)
		return
	while not _pending_stations.is_empty():
		var station: Array = _pending_stations.pop_front()
		var at: Vector2 = station[2]
		if quiet or visible_area.has_point(at) or not view.grow(640).has_point(at) or _near_gunfire(at):
			continue
		if _clear(at) and _spaced(at):
			_spawn(station, view.get_center())
			return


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


func spawn_patrol_officer(station: Array) -> Combat:
	var walker := Walker.new()
	walker.is_officer = true
	walker.appearance_seed = _rng.randi()
	walker.route = station[0]
	walker.distance = station[1]
	walker.speed = _rng.randf_range(22, 32)
	walker.direction = 1
	walker.idle_in = 8.0
	_activate(walker)
	return walker.actor.get_node("Combat")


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
	walker.detour_route = null
	walker.blocked_time = 0.0
	if walker.is_officer:
		AppearanceBudget.reserve_dispatch()
		if officer == null:
			officer = OfficerScene.instantiate()
			officer.appearance_seed = walker.appearance_seed
		var combat: Combat = officer.get_node("Combat")
		if walker.police_armor:
			combat.armor = walker.police_armor
		var wanted := get_node_or_null("../Wanted")
		officer.prepare_appearance(wanted.level if wanted else 0)
		walker.police_armor = combat.armor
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
