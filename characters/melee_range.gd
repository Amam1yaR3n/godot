extends RefCounted

const DIRECTIONS := [Vector2.DOWN, Vector2.UP, Vector2.RIGHT, Vector2.LEFT]
const DAMAGE := [14, 17, 23]
const MAX_REACH := 32.0


static func facing(delta: Vector2) -> CharacterRig.Facing:
	if absf(delta.x) >= absf(delta.y):
		return CharacterRig.Facing.LEFT if delta.x < 0 else CharacterRig.Facing.RIGHT
	return CharacterRig.Facing.BACK if delta.y < 0 else CharacterRig.Facing.FRONT


# Keep the current walking axis through small changes around a diagonal.
static func walking_facing(direction: Vector2, current: CharacterRig.Facing) -> CharacterRig.Facing:
	var horizontal := current == CharacterRig.Facing.LEFT or current == CharacterRig.Facing.RIGHT
	var switch_ratio := 1.0 / 1.18 if horizontal else 1.18
	if absf(direction.x) > absf(direction.y) * switch_ratio:
		return CharacterRig.Facing.LEFT if direction.x < 0 else CharacterRig.Facing.RIGHT
	return CharacterRig.Facing.BACK if direction.y < 0 else CharacterRig.Facing.FRONT


static func target_position(target: PhysicsBody2D) -> Vector2:
	var mount := target as VehicleChassis
	if target is CharacterRig:
		mount = target.exposed_mount as VehicleChassis
	return mount.rider_ground_position() if mount else target.global_position


static func distance_to_target(source: CharacterRig, target: PhysicsBody2D) -> float:
	var contact := target_position(target)
	var distance := distance_to_point(source, contact)
	if not is_finite(distance):
		return INF
	var excluded: Array[RID] = [source.get_rid(), target.get_rid()]
	if target is CharacterRig and target.exposed_mount:
		excluded.append(target.exposed_mount.get_rid())
	var ray := PhysicsRayQueryParameters2D.create(source.global_position, contact, 1, excluded)
	if not source.get_world_2d().direct_space_state.intersect_ray(ray).is_empty():
		return INF
	return distance


static func distance_to_point(source: CharacterRig, contact: Vector2) -> float:
	var offset := contact - source.global_position
	offset.y /= 0.78
	var forward: Vector2 = DIRECTIONS[source.facing]
	var depth := offset.dot(forward)
	if depth < 0 or depth > 30 or absf(offset.cross(forward)) > 15 or offset.length() > MAX_REACH:
		return INF
	return offset.length()
