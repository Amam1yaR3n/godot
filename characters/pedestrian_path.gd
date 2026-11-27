extends RefCounted
## A short local route using the moving body's actual collision shape.

var _cell_size: float
var _waypoint_radius: float
const LOOK_AHEAD := 176.0
const MAX_VISITS := 180
const NEIGHBORS := [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP,
		Vector2i(1, 1), Vector2i(-1, 1), Vector2i(-1, -1), Vector2i(1, -1)]

var _route := PackedVector2Array()
var _hit := KinematicCollision2D.new()
var _goal := Vector2.INF
var _retry_in := 0.0


func _init(cell_size := 16.0, waypoint_radius := 2.0) -> void:
	_cell_size = cell_size
	_waypoint_radius = waypoint_radius


func next_step(actor: PhysicsBody2D, destination: Vector2, delta: float, target: PhysicsBody2D) -> Vector2:
	var at := actor.global_position
	var direct := destination - at
	var probe := direct.limit_length(LOOK_AHEAD)
	if _clear(actor, at, probe, target):
		_route.clear()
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
		_goal = destination
		_retry_in = 0.28
	return Vector2.ZERO if _route.is_empty() else _route[-1] - at


func _clear(actor: PhysicsBody2D, at: Vector2, motion: Vector2, target: PhysicsBody2D = null) -> bool:
	var pose := actor.global_transform
	pose.origin = at
	if not target:
		return not actor.test_move(pose, motion)
	return not actor.test_move(pose, motion, _hit) or _hit.get_collider() == target


func _find_route(actor: PhysicsBody2D, start: Vector2, goal: Vector2, target: PhysicsBody2D) -> PackedVector2Array:
	var open: Array[Vector2i] = [Vector2i.ZERO]
	var cost: Dictionary[Vector2i, float] = {Vector2i.ZERO: 0.0}
	var score: Dictionary[Vector2i, float] = {Vector2i.ZERO: start.distance_to(goal)}
	var parent: Dictionary[Vector2i, Vector2i] = {}
	var end := Vector2i.ZERO
	var closest := start.distance_squared_to(goal)
	for visit in MAX_VISITS:
		if open.is_empty():
			break
		var best := 0
		for i in range(1, open.size()):
			if score[open[i]] < score[open[best]]:
				best = i
		var cell: Vector2i = open.pop_at(best)
		var point := start + Vector2(cell) * _cell_size
		var remaining := point.distance_squared_to(goal)
		if remaining < closest:
			closest = remaining
			end = cell
		if cell != Vector2i.ZERO and _clear(actor, point, (goal - point).limit_length(LOOK_AHEAD), target):
			end = cell
			break
		for offset: Vector2i in NEIGHBORS:
			var next := cell + offset
			var step := Vector2(offset) * _cell_size
			var distance := cost[cell] + step.length()
			if distance >= cost.get(next, INF) or not _clear(actor, point, step):
				continue
			cost[next] = distance
			score[next] = distance + (point + step).distance_to(goal)
			parent[next] = cell
			if not open.has(next):
				open.append(next)
	var route := PackedVector2Array()
	while end != Vector2i.ZERO:
		route.append(start + Vector2(end) * _cell_size)
		end = parent[end]
	return route
