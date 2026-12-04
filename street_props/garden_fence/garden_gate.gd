@tool
extends StaticBody2D

@export var open := false:
	set(value):
		open = value or has_meta(&"structural_damage")
		if is_node_ready():
			_apply()


func _ready() -> void:
	_apply()


func _apply() -> void:
	$Art.frame = int(open)
	$Leaf.polygon = (PackedVector2Array([Vector2(2,-29), Vector2(6,-29), Vector2(6,0), Vector2(2,0)])
			if open else PackedVector2Array([Vector2(2,-2), Vector2(47,-2), Vector2(47,2), Vector2(2,2)]))
	var caster := $Leaf.get_node_or_null("LightBarrier") as LightOccluder2D
	if caster:
		caster.occluder.polygon = $Leaf.polygon
