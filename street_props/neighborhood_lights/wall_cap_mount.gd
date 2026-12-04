@tool
extends StaticBody2D

@export var mount_height := 0:
	set(value):
		mount_height = value
		if is_node_ready():
			_mount()


func _ready() -> void:
	_mount()


func _mount() -> void:
	z_index = 3 if mount_height else 1
	for part in [$Art,$Glow,$SunShadow]:
		part.position.y = -mount_height
	$Pool.position.y = 16 - mount_height
