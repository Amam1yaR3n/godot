@tool
extends "res://vehicles/towing.gd"

func _sort_trailer() -> void:
	# The trailer material resolves the overlapping surfaces after the tractor is drawn.
	trailer.show_behind_parent = false
	if trailer.get_index() != get_child_count() - 1 and not Engine.is_editor_hint():
		move_child(trailer, get_child_count() - 1)
