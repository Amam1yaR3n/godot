extends "res://buildings/ridge_arms/workbench/part_layers.gd"

const Uzi := preload("res://characters/items/uzi_parts.gd")


func _init() -> void:
	atlas = preload("res://buildings/ridge_arms/workbench/uzi/held.png")
	bounds = Rect2(-35, -24, 68, 40)
	slots = Uzi.DRAW_ORDER
