@tool
extends "res://street_props/beach/ground_footprint.gd"

@export var on_bench := false:
	set(value):
		on_bench = value
		if is_node_ready():
			_update_sprites()


func _update_sprites() -> void:
	super()
	if on_bench and not is_in_group(&"mounted_seedling_trays"):
		add_to_group(&"mounted_seedling_trays")
	elif not on_bench and is_in_group(&"mounted_seedling_trays"):
		remove_from_group(&"mounted_seedling_trays")
	$Art.position.y = -16 if on_bench else 0
	$SunShadow.visible = not on_bench
	$Foot.disabled = on_bench
	z_index = 3 if on_bench else 2
