extends RefCounted
## A short local route using the moving body's actual collision shape.

const AppearanceBudget := preload("res://world/main_island/appearance_budget.gd")
const VISITS_PER_TICK := 24
const VISITS_PER_SLICE := 8
var _cell_size: float
var _waypoint_radius: float
const LOOK_AHEAD := 176.0
const MAX_VISITS := 180
const NEIGHBORS := [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP,
		Vector2i(1, 1), Vector2i(-1, 1), Vector2i(-1, -1), Vector2i(1, -1)]

# Keep the cheapest cell at the end. Packed-array bsearch runs in the engine.
# Preserve discovery order for equal estimates, including a lowered estimate.
class Frontier:
	var cells: Array[Vector2i] = []
	var priorities := PackedFloat64Array()
	var sequence := PackedInt32Array()
	var next_sequence := 0

	func put(cell: Vector2i, estimate: float, discovered: bool) -> void:
		var previous := cells.find(cell) if discovered else -1
		var order := next_sequence
		if previous >= 0:
			order = sequence[previous]
			cells.remove_at(previous)
			priorities.remove_at(previous)
			sequence.remove_at(previous)
		else:
			next_sequence += 1
		var priority := -estimate
		var at := priorities.bsearch(priority)
		if previous >= 0:
			while at < priorities.size() and priorities[at] == priority and sequence[at] > order:
				at += 1
		cells.insert(at, cell)
		priorities.insert(at, priority)
		sequence.insert(at, order)

	func take() -> Vector2i:
		var last := cells.size() - 1
		priorities.resize(last)
		sequence.resize(last)
		return cells.pop_back()


# A blocked street can require up to 1,440 shape sweeps. Keep the frontier
# between ticks on slow devices. Each actor owns at most one unfinished route.
class Search:
	var start: Vector2
	var goal: Vector2
	var open := Frontier.new()
	var cost: Dictionary[Vector2i, float] = {Vector2i.ZERO: 0.0}
	var parent: Dictionary[Vector2i, Vector2i] = {}
	var end := Vector2i.ZERO
	var closest: float
	var visits := 0
	var target: PhysicsBody2D
	var complete := false

	func _init(origin: Vector2, destination: Vector2) -> void:
		start = origin
		goal = destination
		closest = start.distance_squared_to(goal)
		open.put(Vector2i.ZERO, start.distance_to(goal), false)


var _pending: Search
var _route := PackedVector2Array()
var _hit := KinematicCollision2D.new()
var _goal := Vector2.INF
var _retry_in := 0.0
var split_over_frames := false


func _init(cell_size := 16.0, waypoint_radius := 2.0) -> void:
	_cell_size = cell_size
	_waypoint_radius = waypoint_radius


func next_step(actor: PhysicsBody2D, destination: Vector2, delta: float, target: PhysicsBody2D) -> Vector2:
	var at := actor.global_position
	var direct := destination - at
	var probe := direct.limit_length(LOOK_AHEAD)
	if _clear(actor, at, probe, target):
		_route.clear()
		_pending = null
		_retry_in = 0
		return direct

	_retry_in -= delta
	if destination.distance_squared_to(_goal) > 32 * 32:
		_route.clear()
		_retry_in = 0
	while not _route.is_empty() and at.distance_squared_to(_route[-1]) <= _waypoint_radius * _waypoint_radius:
		_route.resize(_route.size() - 1)
	if not _route.is_empty() and not _clear(actor, at, _route[-1] - at):
		_route.clear()
	if _route.is_empty() and _retry_in <= 0:
		_route = _find_route(actor, at, destination, target)
		if _pending:
			return Vector2.ZERO
		_goal = destination
		_retry_in = 0.28
		# Obstacles may have moved since a multi-tick search started.
		if AppearanceBudget.limited and not _route.is_empty() and not _clear(actor, at, _route[-1] - at):
			_route.clear()
			_retry_in = 0.0
	return Vector2.ZERO if _route.is_empty() else _route[-1] - at


func _clear(actor: PhysicsBody2D, at: Vector2, motion: Vector2, target: PhysicsBody2D = null) -> bool:
	var pose := actor.global_transform
	pose.origin = at
	if not target:
		return not actor.test_move(pose, motion)
	return not actor.test_move(pose, motion, _hit) or _hit.get_collider() == target


func _find_route(actor: PhysicsBody2D, start: Vector2, goal: Vector2, target: PhysicsBody2D) -> PackedVector2Array:
	if not _pending or start.distance_squared_to(_pending.start) > _waypoint_radius ** 2 \
			or goal.distance_squared_to(_pending.goal) > LOOK_AHEAD ** 2 or target != _pending.target:
		_pending = Search.new(start, goal)
		_pending.target = target
	if not _pending.complete:
		var visits := VISITS_PER_SLICE if split_over_frames else VISITS_PER_TICK
		_advance(actor, visits if AppearanceBudget.limited else MAX_VISITS)
	if not _pending.complete:
		return PackedVector2Array()
	var route := PackedVector2Array()
	var end := _pending.end
	while end != Vector2i.ZERO:
		route.append(_pending.start + Vector2(end) * _cell_size)
		end = _pending.parent[end]
	_pending = null
	return route


# The single-threaded Web runtime can survey between simulation ticks.
# Only next_step consumes a finished route, after checking the current pose.
func survey(actor: PhysicsBody2D) -> void:
	if _pending and not _pending.complete and actor.is_inside_tree():
		_advance(actor, VISITS_PER_SLICE)


func _advance(actor: PhysicsBody2D, visits: int) -> void:
	var search := _pending
	var start := search.start
	var goal := search.goal
	var target := search.target if is_instance_valid(search.target) else null
	var open := search.open
	var cost := search.cost
	var parent := search.parent
	var end := search.end
	var closest := search.closest
	var pose := actor.global_transform
	var stop := search.visits + visits
	while search.visits < MAX_VISITS:
		if open.cells.is_empty():
			break
		if search.visits == stop:
			search.end = end
			search.closest = closest
			return
		search.visits += 1
		var cell := open.take()
		var point := start + Vector2(cell) * _cell_size
		var remaining := point.distance_squared_to(goal)
		if remaining < closest:
			closest = remaining
			end = cell
		pose.origin = point
		if cell != Vector2i.ZERO:
			var blocked := actor.test_move(pose, (goal - point).limit_length(LOOK_AHEAD), _hit if target else null)
			if not blocked or (target and _hit.get_collider() == target):
				end = cell
				break
		var cell_cost := cost[cell]
		for offset: Vector2i in NEIGHBORS:
			var next := cell + offset
			var step := Vector2(offset) * _cell_size
			var distance := cell_cost + step.length()
			var previous_cost: float = cost.get(next, INF)
			if distance >= previous_cost or actor.test_move(pose, step):
				continue
			cost[next] = distance
			parent[next] = cell
			open.put(next, distance + (point + step).distance_to(goal), previous_cost != INF)
	search.end = end
	search.complete = true
