@tool
extends Node2D

@export var median: PackedVector2Array
@export var lane: PackedVector2Array
@export var edge: PackedVector2Array


func _draw() -> void:
	if not edge.is_empty():
		draw_multiline(edge, Color("#f1e6cf"), 2.0)
	if not lane.is_empty():
		draw_multiline(lane, Color("#fff1d8"), 2.5)
	if not median.is_empty():
		draw_multiline(median, Color("#fbd389"), 2.5)
