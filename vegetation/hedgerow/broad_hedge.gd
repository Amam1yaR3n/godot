@tool
extends "res://vegetation/hedgerow/hedge_module.gd"


func _art_height() -> int:
	return 14 if knee_high else 23
