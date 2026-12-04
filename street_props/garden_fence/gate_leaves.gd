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
	$Art.frame_coords.x = int(open)
	var standing := get_node_or_null("StandingLeaf") as Sprite2D
	if standing:
		standing.frame_coords.x = int(open)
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


func knock_leaf(side: int, travel: Vector2, animate: bool) -> void:
	var leaf := get_node("LeafWest" if side == 0 else "LeafEast") as CollisionPolygon2D
	leaf.disabled = true
	leaf.hide()
	var fallen := $Art.duplicate(0) as Sprite2D
	var double_gate := has_node("LeafEast")
	if double_gate:
		var parts := preload("res://street_props/garden_fence/vehicle_gate_parts.png")
		fallen.texture = parts
		fallen.vframes = 3
		fallen.frame_coords = Vector2i(int(open), side)
		$Art.texture = parts
		$Art.vframes = 3
		$Art.frame_coords = Vector2i(int(open), 2)
		var standing := get_node_or_null("StandingLeaf") as Sprite2D
		if standing:
			standing.hide()
		else:
			standing = $Art.duplicate(0)
			standing.name = "StandingLeaf"
			standing.frame_coords = Vector2i(int(open), 1 - side)
			add_child(standing)
	else:
		$Art.hide()
		collision_layer = 0
	add_child(fallen)
	var pivot := leaf.position + Vector2(0, -11)
	if not open:
		pivot.x += leaf.get_node("Tip").position.x * 0.5
	fallen.offset -= pivot
	fallen.position = pivot
	var angle := -1.1 if travel.x < 0 else 1.1
	if animate:
		var tween := create_tween().set_parallel().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tween.tween_property(fallen, "position", pivot + travel, 0.38)
		tween.tween_property(fallen, "rotation", angle, 0.38)
	else:
		fallen.position += travel
		fallen.rotation = angle
