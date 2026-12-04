@tool
extends StaticBody2D

@export var installed := true:
	set(value):
		installed = value and not has_meta(&"post_displaced")
		if is_node_ready():
			_apply_state()


func _ready() -> void:
	_apply_state()


func _apply_state() -> void:
	$Art.visible = installed
	$Shade.visible = installed
	$Socket.visible = not installed
	$Foot.set_deferred("disabled", not installed)
