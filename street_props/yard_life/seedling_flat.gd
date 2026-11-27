@tool
extends "res://street_props/beach/ground_footprint.gd"

@export var on_bench := false:
	set(value):
		on_bench = value
		if is_node_ready():
			_update_sprites()


func _update_sprites() -> void:
	super()
	$Art.position.y = -16 if on_bench else 0
	$SunShadow.visible = not on_bench
	$Foot.disabled = on_bench
	z_index = 3 if on_bench else 2
