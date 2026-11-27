@tool
extends "res://street_props/traffic/traffic_prop.gd"

@export_enum("One span", "Two joined spans") var length_variant: int = 0:
	set(value):
		length_variant = value
		if is_node_ready():
			_update_sprites()


func _update_sprites() -> void:
	super()
	for sprite: Sprite2D in [$Art, $SunShadow]:
		sprite.frame_coords = Vector2i(facing, length_variant)
	var length_px := (length_variant + 1) * 32.0
	var axis: Vector2 = [Vector2.RIGHT, Vector2.LEFT, Vector2.DOWN, Vector2.UP][facing]
	var side := axis.orthogonal() * 3.0
	var start := -axis * 3.0
	var end := axis * (length_px + 3.0)
	$Foot.polygon = PackedVector2Array([
		(start-side) * Vector2(1.0, 0.6), (end-side) * Vector2(1.0, 0.6),
		(end+side) * Vector2(1.0, 0.6), (start+side) * Vector2(1.0, 0.6)])
