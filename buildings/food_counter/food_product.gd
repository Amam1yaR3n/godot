extends "res://characters/items/everyday/world_item.gd"

enum Category { 主食, 配餐, 饮品, 烟草及电子烟 }

@export_range(1, 250, 1, "or_greater") var price := 1
@export var category: Category = Category.主食
@export var buff: PlayerVitals.Buff


func apply_effect(vitals: PlayerVitals) -> void:
	if buff:
		vitals.consume(buff)
