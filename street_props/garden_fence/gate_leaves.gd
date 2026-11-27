@tool
extends StaticBody2D

@export var open := false:
	set(value):
		open = value
		if is_node_ready():
			_apply()

func _ready() -> void:
	_apply()

func _apply() -> void:
	$Art.frame = int(open)
	for side: CollisionPolygon2D in find_children("Leaf*", "CollisionPolygon2D", false, false):
		var span := absf(side.get_node("Tip").position.x)
		var direction := signf(side.get_node("Tip").position.x)
		var far_x := direction * (3.0 if open else span)
		var far_y := -roundf(0.6 * span) if open else -2.0
		side.polygon = PackedVector2Array([
			Vector2(0, far_y), Vector2(far_x, far_y), Vector2(far_x, 2), Vector2(0, 2)])
		var caster := side.get_node_or_null("LightBarrier") as LightOccluder2D
		if caster:
			caster.occluder.polygon = side.polygon
