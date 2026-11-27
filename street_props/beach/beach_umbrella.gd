@tool
extends "res://street_props/traffic/traffic_prop.gd"

@export_enum("Coral and cream", "Seafoam and cream") var fabric: int = 0:
	set(value):
		fabric = value
		if is_node_ready():
			_update_sprites()


func _update_sprites() -> void:
	super()
	$Canopy.frame_coords = Vector2i(facing, fabric)
