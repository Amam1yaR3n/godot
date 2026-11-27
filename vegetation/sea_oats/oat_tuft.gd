@tool
extends Node2D

@export var bends_left := false:
	set(value):
		bends_left = value
		if is_node_ready():
			$Art.frame = int(bends_left)

func _ready() -> void:
	$Art.frame = int(bends_left)
