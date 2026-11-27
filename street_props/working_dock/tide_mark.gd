@tool
extends "res://street_props/beach/ground_footprint.gd"

func _update_sprites() -> void:
	super()
	var variation := posmod(hash(Vector2i(global_position.round())), 3)
	$Art.frame_coords = Vector2i(facing, variation)
	$SunShadow.frame_coords = Vector2i(facing, variation)
