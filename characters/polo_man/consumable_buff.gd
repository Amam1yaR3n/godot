extends Resource

enum Slot { FOOD, DRINK, ADDICTIVE }

@export var slot: Slot
@export var duration := 900.0
## Maximum health, stamina and focus, in points.
@export var capacity := Vector3i.ZERO
## Natural stamina and focus recovery bonuses, in percent.
@export var recovery_percent := Vector2i.ZERO


func stat_lines() -> PackedStringArray:
	var capacities := PackedStringArray()
	var names := ["生命", "耐力", "专注"]
	for i in 3:
		if capacity[i] != 0:
			capacities.append("%s%+d" % [names[i], capacity[i]])
	var lines := PackedStringArray(["上限 " + "  ".join(capacities)])
	var rates := PackedStringArray()
	for i in 2:
		if recovery_percent[i] != 0:
			rates.append("%s%+d%%" % [names[i + 1], recovery_percent[i]])
	if not rates.is_empty():
		lines.append("恢复 " + "  ".join(rates))
	return lines
