@tool
extends Sprite2D

@export var directional_sheet: Texture2D


func update_heading(heading: int) -> void:
	if directional_sheet:
		texture = directional_sheet
		frame = heading
