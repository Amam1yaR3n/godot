extends "res://buildings/jewelry/contact_location.gd"


func _ready() -> void:
	super()
	var plaque: Sprite2D = leaf.get_node("Plaque")
	leaf.frame_changed.connect(func(): plaque.frame = leaf.frame)
	plaque.frame = leaf.frame


func _update_cutaway() -> void:
	super()
	var inside := contact.visible
	$Room/TailorWall.visible = inside
	$Room/LeftPartition.modulate.a = 0.30 if inside else 1.0
	$Room/RightPartition.modulate.a = 0.30 if inside else 1.0
