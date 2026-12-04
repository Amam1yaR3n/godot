extends Sprite2D

@onready var chassis := get_parent() as Sprite2D


func _ready() -> void:
	chassis.frame_changed.connect(_align_wheels)
	_align_wheels()


func _align_wheels() -> void:
	frame_coords = Vector2i(0, chassis.frame_coords.y)
