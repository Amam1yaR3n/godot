@tool
extends "res://street_props/traffic/traffic_prop.gd"

const TURN := [0.0, PI, PI / 2.0, -PI / 2.0]

func project_ground(point: Vector2) -> Vector2:
	var turned := point.rotated(TURN[facing])
	return Vector2(turned.x, turned.y * 0.6).round()


func _update_sprites() -> void:
	super()
	for child in get_children():
		if child.has_meta("ground_anchor"):
			child.position = project_ground(child.get_meta("ground_anchor"))
		if child is CollisionPolygon2D:
			var outline := PackedVector2Array()
			for corner in child.get_meta("ground_outline"):
				outline.append(project_ground(corner))
			child.polygon = outline
