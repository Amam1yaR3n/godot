extends RefCounted

const DIRECTIONS := [Vector2.DOWN, Vector2.UP, Vector2.RIGHT, Vector2.LEFT]
const DAMAGE := [14, 17, 23]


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


# Feet are the common ground-plane anchor, including on tall and short sprites.
static func distance_to_target(source: CharacterRig, target: CharacterRig) -> float:
	var offset := target.global_position - source.global_position
	offset.y /= 0.78
	var forward: Vector2 = DIRECTIONS[source.facing]
	var depth := offset.dot(forward)
	if depth < 0 or depth > 30 or absf(offset.cross(forward)) > 15 or offset.length() > 32:
		return INF
	var ray := PhysicsRayQueryParameters2D.create(source.global_position, target.global_position, 1,
			[source.get_rid(), target.get_rid()])
	if not source.get_world_2d().direct_space_state.intersect_ray(ray).is_empty():
		return INF
	return offset.length()
