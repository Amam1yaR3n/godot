extends Node2D
## Check the predicted ground footprint of moving vehicles ten times a second.

const Combat := preload("res://characters/npc_combat.gd")
const LOOK_AHEAD := 0.85
const MIN_SPEED := 55.0
const FOOT_RADIUS := 9.0

var _scan_in := 0.0


func _physics_process(delta: float) -> void:
	_scan_in -= delta
	if _scan_in > 0.0:
		return
	_scan_in = 0.1
	var residents := get_tree().get_nodes_in_group(&"npc_combat")
	var earliest: Dictionary[Combat, float] = {}
	for car: CharacterBody2D in get_tree().get_nodes_in_group(&"drivable_vehicles"):
		var speed := car.velocity.length()
		if speed < MIN_SPEED or not car.is_visible_in_tree() or car.get_world_2d() != get_world_2d():
			continue
		var forward := car.velocity / speed
		var side := forward.orthogonal()
		var footprint := car.get_node("Footprint") as CollisionPolygon2D
		var nose := -INF
		var tail := INF
		var left := INF
		var right := -INF
		for corner in footprint.polygon:
			var point := footprint.to_global(corner) - car.global_position
			nose = maxf(nose, point.dot(forward))
			tail = minf(tail, point.dot(forward))
			left = minf(left, point.dot(side))
			right = maxf(right, point.dot(side))
		for npc: Combat in residents:
			var rig := npc.rig
			if not rig or not rig.get_collision_layer_value(2) or not rig.is_visible_in_tree() or rig.get_world_2d() != car.get_world_2d():
				continue
			var offset := rig.global_position - car.global_position
			var ahead := offset.dot(forward)
			var lateral := offset.dot(side)
			var arrival := maxf(0.0, (ahead - nose - FOOT_RADIUS) / speed)
			if ahead <= 0.0 or arrival > LOOK_AHEAD or arrival >= earliest.get(npc, INF):
				continue
			if lateral < left - FOOT_RADIUS or lateral > right + FOOT_RADIUS:
				continue
			# A wall between the vehicle and the pedestrian shields them from this pass.
			if not npc.can_see(car, INF):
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
