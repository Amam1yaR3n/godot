extends Node2D
## Check approaching vehicles at 10 Hz and when a pedestrian is ready to react.

const Combat := preload("res://characters/npc_combat.gd")
const AppearanceBudget := preload("res://world/main_island/appearance_budget.gd")
const SCAN_INTERVAL := 0.1
const LOOK_AHEAD := 1.15
const FAST_LOOK_AHEAD := 0.96
const MIN_SPEED := 55.0
const FOOT_RADIUS := 9.0

var _elapsed := 0.0
var _next_scan := 0.0
# Each pedestrian has to see the same car approaching continuously.
var _reaction_deadlines: Dictionary[Array, float] = {}


func _physics_process(delta: float) -> void:
	_elapsed += delta
	if _elapsed < _next_scan:
		return
	_next_scan = _elapsed + SCAN_INTERVAL
	var visible_threats: Dictionary[Array, float] = {}
	# Filter once per scan instead of repeating scene-tree queries per vehicle.
	var residents: Array[Combat] = []
	var world := get_world_2d()
	for npc: Combat in get_tree().get_nodes_in_group(&"npc_combat"):
		var rig := npc.rig
		if rig and rig.get_collision_layer_value(2) and rig.is_visible_in_tree() and rig.get_world_2d() == world:
			residents.append(npc)
	var earliest: Dictionary[Combat, float] = {}
	var group := VehicleChassis.ACTIVE_TRAFFIC if AppearanceBudget.limited else &"drivable_vehicles"
	for car: CharacterBody2D in get_tree().get_nodes_in_group(group):
		var speed := car.velocity.length()
		if speed < MIN_SPEED or not car.is_visible_in_tree() or car.get_world_2d() != world:
			continue
		var look_ahead := lerpf(LOOK_AHEAD, FAST_LOOK_AHEAD, smoothstep(150.0, 250.0, speed))
		var origin := car.global_position
		var forward := car.velocity / speed
		var side := forward.orthogonal()
		var footprint := car.get_node("Footprint") as CollisionPolygon2D
		var nose := -INF
		var tail := INF
		var left := INF
		var right := -INF
		var pose := footprint.global_transform
		pose.origin -= origin
		for point: Vector2 in pose * footprint.polygon:
			nose = maxf(nose, point.dot(forward))
			tail = minf(tail, point.dot(forward))
			left = minf(left, point.dot(side))
			right = maxf(right, point.dot(side))
		for npc: Combat in residents:
			var rig := npc.rig
			var offset := rig.global_position - origin
			var ahead := offset.dot(forward)
			var lateral := offset.dot(side)
			var arrival := maxf(0.0, (ahead - nose - FOOT_RADIUS) / speed)
			if ahead <= 0.0 or arrival > look_ahead:
				continue
			if lateral < left - FOOT_RADIUS or lateral > right + FOOT_RADIUS:
				continue
			# A wall between the vehicle and the pedestrian shields them from this pass.
			if not npc.can_see(car, INF):
				continue
			var pair := [rig.get_rid(), car.get_rid()]
			var react_at: float = _reaction_deadlines.get(pair, _elapsed + npc.vehicle_reaction_time)
			visible_threats[pair] = react_at
			if _elapsed < react_at:
				_next_scan = minf(_next_scan, react_at)
				continue
			if arrival >= earliest.get(npc, INF):
				continue
			var margin := FOOT_RADIUS + 12.0
			var near_exit := side * (right + margin - lateral)
			var far_exit := side * (left - margin - lateral)
			if far_exit.length_squared() < near_exit.length_squared():
				var swap := far_exit
				far_exit = near_exit
				near_exit = swap
			if npc.dodge_vehicle(near_exit, far_exit, forward, (ahead - tail + FOOT_RADIUS) / speed):
				earliest[npc] = arrival
	_reaction_deadlines = visible_threats
