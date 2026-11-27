@tool
extends "res://street_props/beach/ground_footprint.gd"

## Turn the chair 30 degrees from its chosen cardinal direction to sight along the shore.
@export var angle_along_shore := false:
	set(value):
		angle_along_shore = value
		if is_node_ready(): _update_sprites()

func _update_sprites() -> void:
	super()
	if not angle_along_shore: return
	var angles := [0.0, PI, PI/2.0, -PI/2.0]
	var projected := PackedVector2Array()
	for corner in ground_outline:
		var p := corner.rotated(angles[facing]+PI/6.0)
		projected.append(Vector2(p.x,p.y*.6))
	$Foot.polygon = projected
	$Art.frame = 4+facing
	$SunShadow.frame = 4+facing
