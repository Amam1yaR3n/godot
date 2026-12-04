@tool
extends Node2D

enum Facing { FRONT, BACK, LEFT, RIGHT }

@export var facing: Facing = Facing.FRONT:
	get:
		return Facing.FRONT if is_in_group(&"camera_facing_signs") else facing
	set(value):
		facing = value
		if is_node_ready():
			_update_sprites()


func _ready() -> void:
	_update_sprites()


func _update_sprites() -> void:
	for child in get_children():
		if child is Sprite2D:
			child.frame = facing
