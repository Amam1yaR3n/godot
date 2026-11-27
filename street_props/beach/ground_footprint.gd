@tool
extends "res://street_props/traffic/traffic_prop.gd"

## Footprint in unprojected ground pixels, in the front orientation.
@export var ground_outline: PackedVector2Array:
	set(value):
		ground_outline = value
		if is_node_ready():
			_update_sprites()


func _update_sprites() -> void:
	super()
	var angles := PackedFloat32Array([0.0, PI, PI / 2.0, -PI / 2.0])
	var projected := PackedVector2Array()
	for corner in ground_outline:
		var rotated := corner.rotated(angles[facing])
		projected.append(Vector2(rotated.x, rotated.y * 0.6))
	$Foot.polygon = projected
	var caster := $Foot.get_node_or_null("LightBarrier") as LightOccluder2D
	if caster:
		caster.occluder.polygon = projected
