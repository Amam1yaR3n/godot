extends "res://buildings/jewelry/contact_location.gd"


func _inside() -> bool:
	var feet := visitor.position
	var closed := latch_poses[0]
	var east := leaf.position.x + clampf((feet.y - leaf.position.y) / closed.y, 0, 1) * closed.x
	return feet.x < east and feet.y < 149
