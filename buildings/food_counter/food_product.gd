extends "res://characters/items/everyday/world_item.gd"

enum Category { 主食, 配餐, 饮品, 烟草及电子烟 }

@export_range(1, 250, 1, "or_greater") var price := 1
@export var category: Category = Category.主食


func stat_lines() -> PackedStringArray:
	return buff.stat_lines() if buff else PackedStringArray()


func benefit_stats() -> PackedInt32Array:
	var stats := PackedInt32Array()
	if buff:
		for stat in 3:
			if buff.capacity[stat] > 0 or (stat > 0 and buff.recovery_percent[stat - 1] > 0):
				stats.append(stat)
	return stats
