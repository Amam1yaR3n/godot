extends RefCounted
## Level I uses the original purchase bit. Additional levels are per gun and part.

static func apply(result: Dictionary, mask: int, parts: Array, levels: Dictionary) -> void:
	for index in parts.size():
		if not (mask & (1 << index)):
			continue
		var part: Dictionary = parts[index]
		var level: int = levels.get(index, 1)
		var changes: Dictionary = part.upgrades[level - 2].changes if level > 1 else part.changes
		for key in changes:
			if key in ["enter", "leave", "settle", "micro"]:
				result[key] *= changes[key]
			else:
				result[key] = result.get(key, 0) + changes[key]


# Multiple slots can reach a timing or spread floor. Keep the extra investment
# effective by letting the reticle recover faster after the shot.
static func apply_floor(stats: Dictionary, key: String, minimum: float, recovery_per_unit: float) -> void:
	var excess := minimum - float(stats[key])
	if excess > 0.00001:
		stats[key] = minimum
		var bonus := excess * recovery_per_unit
		stats.recovery = float(stats.get("recovery", 1.0)) + bonus
		stats.floor_bonus = float(stats.get("floor_bonus", 0.0)) + bonus


static func breakpoint_spread(stats: Dictionary, shot: int, moving: bool) -> float:
	var degrees: float = stats.spread_deg
	if moving:
		degrees *= float(stats.get("moving_factor", 1.0))
	else:
		degrees += float(stats.get("stationary", 0.0))
	if shot <= 1:
		degrees += float(stats.get("opening1", 0.0))
	if shot <= 2:
		degrees += float(stats.get("opening2", 0.0))
	if shot <= 3:
		degrees += float(stats.get("opening3", 0.0))
	if shot >= 4:
		degrees += float(stats.get("fourth", 0.0))
	if shot >= 5:
		degrees += float(stats.get("fifth", 0.0))
	if shot >= 6:
		degrees += float(stats.get("sixth", 0.0))
	return degrees
