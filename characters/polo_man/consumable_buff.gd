extends Resource

enum Slot { FOOD, DRINK, ADDICTIVE }

const PENALTY_PREFIX := "代价  "
const STAT_NAMES := ["生命", "耐力", "专注"]

@export var slot: Slot
@export var duration := 900.0
## Maximum health, stamina and focus, in points.
@export var capacity := Vector3i.ZERO
## Natural stamina and focus recovery bonuses, in percent.
@export var recovery_percent := Vector2i.ZERO


func stat_lines() -> PackedStringArray:
	var capacities := PackedStringArray()
	var penalties := PackedStringArray()
	var all_caps_rise := capacity[capacity.min_axis_index()] > 0
	for i in 3:
		if capacity[i] < 0:
			penalties.append("%s上限 −%d" % [STAT_NAMES[i], -capacity[i]])
		elif capacity[i] > 0:
			var name: String = STAT_NAMES[i] if all_caps_rise else STAT_NAMES[i] + "上限"
			capacities.append("%s +%d" % [name, capacity[i]])
	var lines := PackedStringArray()
	if not penalties.is_empty():
		lines.append(PENALTY_PREFIX + "  ".join(penalties))
	if not capacities.is_empty():
		lines.append(("上限  " if all_caps_rise else "") + "  ".join(capacities))
	if recovery_percent.x != 0 and recovery_percent.y != 0:
		lines.append("自然恢复速度")
		lines.append("耐力 %+d%%  专注 %+d%%" % [recovery_percent.x, recovery_percent.y])
	else:
		for i in 2:
			if recovery_percent[i] != 0:
				lines.append("%s自然恢复速度 %+d%%" % [STAT_NAMES[i + 1], recovery_percent[i]])
	return lines
