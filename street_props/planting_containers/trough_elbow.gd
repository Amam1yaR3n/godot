@tool
extends StaticBody2D

@export_enum("West–North", "East–North", "East–South", "West–South") var facing := 0:
	set(value):
		facing = value
		if is_node_ready():
			_apply()


func _ready() -> void:
	_apply()


func _apply() -> void:
	var east := facing == 1 or facing == 2
	var south := facing >= 2
	$Art.frame = facing
	$Foot.position.x = 4 if east else -4
	$Return.position.y = 2.5 if south else -2.5
	var left := -8 if east else -16
	var right := 16 if east else 8
	var back := -5 if south else -10
	var front := 10 if south else 5
	$Shade.polygon = PackedVector2Array([
		Vector2(left, -5), Vector2(-8, back), Vector2(8, back), Vector2(right,-5),
		Vector2(right+4, 0), Vector2(right+4, 6), Vector2(11, front+2),
		Vector2(-5, front+2), Vector2(left+2,6)])
