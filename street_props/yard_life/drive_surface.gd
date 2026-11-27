@tool
extends Node2D

@export var horizontal := false:
	set(value):
		horizontal = value
		if is_node_ready():
			_layout()

@export_range(1, 32) var segments := 4:
	set(value):
		segments = maxi(value, 1)
		if is_node_ready():
			_layout()

func _ready() -> void:
	_layout()

func _layout() -> void:
	for strip: Sprite2D in [$NorthSouth, $EastWest]:
		var east := strip == $EastWest
		strip.visible = horizontal == east
		var size := strip.texture.get_size()
		var repeats := Vector2(segments,1) if east else Vector2(1,segments)
		strip.region_rect = Rect2(Vector2.ZERO, size * repeats)
