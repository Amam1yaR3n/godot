extends RefCounted

const Combat := preload("res://characters/npc_combat.gd")


static func residents(player: CharacterRig) -> Array[Combat]:
	var active: Array[Combat] = []
	for npc: Combat in player.get_tree().get_nodes_in_group("npc_combat"):
		if npc.behavior != Combat.Behavior.DEAD and npc.rig.is_visible_in_tree() and not npc.rig.is_queued_for_deletion() and npc.rig.get_world_2d() == player.get_world_2d():
			active.append(npc)
	return active


static func clear_length(player: CharacterRig, origin: Vector2, direction: Vector2, length: float) -> float:
	var ray := PhysicsRayQueryParameters2D.create(origin, origin+direction*length, 1, [player.get_rid()])
	ray.hit_from_inside = true
	var wall := player.get_world_2d().direct_space_state.intersect_ray(ray)
	return length if wall.is_empty() else origin.distance_to(wall.position)


# Test the current drawing, including a reclining body or either independent
# hand. Transparent corners and the empty space between parts let a shot pass.
static func _sprite_contact(sprite: Sprite2D, origin: Vector2, direction: Vector2, limit: float) -> float:
	var local_rect := sprite.get_rect()
	var bounds := sprite.global_transform * local_rect
	var center := bounds.get_center()-origin
	var radius := bounds.size.length()*0.5
	var along := center.dot(direction)
	if along+radius < 0 or along-radius > limit or absf(center.cross(direction)) > radius:
		return INF
	var distance := maxf(0,along-radius)
	var end := minf(limit,along+radius)
	var inv := sprite.global_transform.affine_inverse()
	var point := inv * (origin+direction*distance)
	var step := inv.basis_xform(direction)*0.5
	while distance <= end:
		if local_rect.has_point(point) and sprite.is_pixel_opaque(point):
			return distance
		point += step
		distance += 0.5
	return INF


class Contact:
	var npc: Combat
	var distance: float


static func rig_contact(rig: CharacterRig, origin: Vector2, direction: Vector2, limit: float) -> float:
	var closest := _sprite_contact(rig.body, origin, direction, limit)
	for hand in rig.hands:
		closest = minf(closest, _sprite_contact(hand, origin, direction, minf(closest, limit)))
	return closest


static func trace(active: Array[Combat], origin: Vector2, direction: Vector2, limit: float) -> Contact:
	var result := Contact.new()
	result.distance = limit
	for npc in active:
		var closest := rig_contact(npc.rig, origin, direction, result.distance)
		if closest < result.distance:
			result.npc = npc
			result.distance = closest
	return result


static func observe(player: CharacterRig, target: Vector2) -> Combat:
	var origin := player.to_global(player.aim_center)
	var direction := origin.direction_to(target)
	if direction.is_zero_approx():
		return null
	var active := residents(player)
	var limit := clear_length(player,origin,direction,Combat.AIM_RADIUS)
	var aimed := trace(active,origin,direction,limit).npc
	for npc in active:
		if npc.fallen():
			continue
		if npc == aimed:
			npc.notice_weapon(player,true)
			continue
		var offset := npc.rig.global_position-player.global_position
		var distance := offset.length()
		if distance < Combat.NOTICE_RADIUS and (distance < 1 or clear_length(player,player.global_position,offset.normalized(),distance) >= distance):
			npc.notice_weapon(player,false)
	return aimed if aimed and not aimed.fallen() else null
