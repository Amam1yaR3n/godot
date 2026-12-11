extends RefCounted

const VehicleCondition := preload("res://vehicles/damage/vehicle_condition.gd")
const Combat := preload("res://characters/npc_combat.gd")


static func residents(observer: Node2D) -> Array[Combat]:
	var active: Array[Combat] = []
	for npc: Combat in observer.get_tree().get_nodes_in_group("npc_combat"):
		if npc.behavior != Combat.Behavior.DEAD and npc.rig.is_visible_in_tree() and not npc.rig.is_queued_for_deletion() and npc.rig.get_world_2d() == observer.get_world_2d():
			active.append(npc)
	return active



static func obstacle(shooter: PhysicsBody2D, origin: Vector2, direction: Vector2, length: float,
		occupied: Array[VehicleChassis] = [], penetrating_hit: Contact = null, solid_vehicle: VehicleChassis = null) -> Dictionary:
	var excluded: Array[RID] = [shooter.get_rid()]
	if shooter is VehicleChassis:
		excluded.append(shooter.condition.get_rid())
	var ray := PhysicsRayQueryParameters2D.create(origin, origin+direction*length, 1 | VehicleCondition.SHOT_LAYER, excluded)
	ray.hit_from_inside = true
	ray.collide_with_areas = true
	var space := shooter.get_world_2d().direct_space_state
	var hit := space.intersect_ray(ray)
	while not hit.is_empty():
		var body: Node = hit.collider
		if body is VehicleCondition:
			body = body.get_parent()
		elif body is PhysicsBody2D and body.get_parent().has_node("Condition"):
			# Articulated trailers belong to the towing chassis.
			body = body.get_parent()
		if body == solid_vehicle:
			hit.collider = body
			return hit
		if not body is Area2D and not body.is_in_group(&"vehicle_wrecks") and not VehicleCondition.is_cycle(body):
			# A shot lined up with a driver can pass their own cabin. A trailer or other cover still stops it.
			var vehicle := body.get_node_or_null("Condition") as VehicleCondition if penetrating_hit else null
			if vehicle:
				penetrating_hit.first_distance = minf(penetrating_hit.first_distance, origin.distance_to(hit.position))
				if vehicle not in penetrating_hit.vehicles:
					penetrating_hit.vehicles.append(vehicle)
			elif not (body is VehicleChassis and body in occupied
					and (hit.rid == body.get_rid() or hit.rid == body.condition.get_rid())
					and is_finite(driver_contact(body, origin, direction, length))):
				hit.collider = body
				return hit
		excluded.append(hit.rid)
		ray.exclude = excluded
		hit = space.intersect_ray(ray)
	return hit


static func clear_length(player: CharacterRig, origin: Vector2, direction: Vector2, length: float) -> float:
	var wall := obstacle(player, origin, direction, length)
	return length if wall.is_empty() else origin.distance_to(wall.position)


# Test the current drawing, including a reclining body or either independent
# hand. Transparent corners and the empty space between parts let a shot pass.
static func sprite_contact(sprite: Sprite2D, origin: Vector2, direction: Vector2, limit: float) -> float:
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
	var vehicles: Array[VehicleCondition] = []
	var npc: Combat
	var rider: VehicleChassis
	var distance: float
	var first_distance := INF


static func rig_contact(rig: CharacterRig, origin: Vector2, direction: Vector2, limit: float) -> float:
	var closest := sprite_contact(rig.body, origin, direction, limit)
	for hand in rig.hands:
		closest = minf(closest, sprite_contact(hand, origin, direction, minf(closest, limit)))
	return closest


static func driver_contact(car: VehicleChassis, origin: Vector2, direction: Vector2, limit: float) -> float:
	if car.mounted_rig:
		return rig_contact(car.mounted_rig, origin, direction, limit)
	# Enclosed special vehicles paint the windows into the body. Only the occupied seat can take a hit.
	var center := car.driver_aim_point()
	const SEAT_RADIUS := 5.0
	if origin.distance_squared_to(center) <= SEAT_RADIUS * SEAT_RADIUS:
		return 0.0
	if limit <= 0.0:
		return INF
	var fraction := Geometry2D.segment_intersects_circle(origin, origin + direction * limit, center, SEAT_RADIUS)
	return fraction * limit if fraction >= 0.0 else INF


static func trace(active: Array[Combat], origin: Vector2, direction: Vector2, limit: float,
		riders: Array[VehicleChassis] = []) -> Contact:
	var result := Contact.new()
	result.distance = limit
	for npc in active:
		var closest := rig_contact(npc.rig, origin, direction, result.distance)
		if closest < result.distance:
			result.npc = npc
			result.distance = closest
	for cycle in riders:
		var closest := driver_contact(cycle, origin, direction, result.distance)
		if closest < result.distance:
			result.npc = null
			result.rider = cycle
			result.distance = closest
	return result


# Include point-blank contacts between the chest and the raised muzzle.
static func shot_start(chest: Vector2, muzzle: Vector2, ray: Vector2) -> Vector2:
	return muzzle - ray * maxf(0, (muzzle - chest).dot(ray))


static func shot_contact(player: CharacterRig, active: Array[Combat], origin: Vector2, direction: Vector2,
		length: float, riders: Array[VehicleChassis], pierces_vehicles: bool) -> Contact:
	if pierces_vehicles:
		# Stop collecting chassis at the first character, solid wall or range limit.
		var hit := trace(active, origin, direction, length, riders)
		var wall := obstacle(player, origin, direction, hit.distance, riders, hit)
		if not wall.is_empty():
			hit.distance = origin.distance_to(wall.position)
			hit.npc = null
			hit.rider = null
		if hit.npc or hit.rider or not wall.is_empty():
			hit.first_distance = minf(hit.first_distance, hit.distance)
		return hit

	var wall := obstacle(player, origin, direction, length, riders)
	var limit := length if wall.is_empty() else origin.distance_to(wall.position)
	var hit := trace(active, origin, direction, limit, riders)
	if not hit.npc and not hit.rider and not wall.is_empty():
		var vehicle := wall.collider.get_node_or_null("Condition") as VehicleCondition
		if vehicle:
			hit.vehicles.append(vehicle)
	if hit.npc or hit.rider or not wall.is_empty():
		hit.first_distance = hit.distance
	return hit


static func observe(player: CharacterRig, target: Vector2) -> Combat:
	return observe_target(player, target) as Combat


static func observe_target(player: CharacterRig, target: Vector2, driver_query := Callable()) -> Node:
	var origin := player.to_global(player.aim_center)
	var direction := origin.direction_to(target)
	if direction.is_zero_approx():
		return null
	var active := residents(player)
	var obstruction := obstacle(player, origin, direction, Combat.AIM_RADIUS)
	var limit := Combat.AIM_RADIUS if obstruction.is_empty() else origin.distance_to(obstruction.position)
	var contact := trace(active, origin, direction, limit)
	var aimed: Node = contact.npc
	if driver_query.is_valid():
		var vehicle: Node = driver_query.call(origin, direction, contact.distance, obstruction)
		if vehicle:
			aimed = vehicle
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
	return null if aimed is Combat and aimed.fallen() else aimed
