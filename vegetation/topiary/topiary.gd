@tool
extends StaticBody2D

@export var large := false:
	set(value):
		large = value
		if is_node_ready():
			_apply_size()


func _ready() -> void:
	_apply_size()


func _apply_size() -> void:
	$Art.frame = int(large)
	$Shade.frame = int(large)
	$Foot.scale = Vector2(1.5, 1.5) if large else Vector2.ONE
