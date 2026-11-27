@tool
extends StaticBody2D

## Pick which printed face of the cabinet points towards the camera.
@export_enum("Cinema", "Seaside concert") var face := 0:
	set(value):
		face = value
		if is_node_ready():
			_show_face()

func _ready() -> void:
	_show_face()

func _show_face() -> void:
	$Art.frame = face
	$Glow.frame = face
