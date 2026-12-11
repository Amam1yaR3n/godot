extends "res://buildings/jewelry/contact_location.gd"

@onready var tray: Sprite2D = $Room/RepairCabinet/Tray
@onready var tray_rest := tray.position
var tray_open := false


func _ready() -> void:
	super()
	var plaque: Sprite2D = leaf.get_node("Plaque")
	leaf.frame_changed.connect(func(): plaque.frame = leaf.frame)


func _at_tray() -> bool:
	return Rect2(267, 109, 66, 18).has_point(visitor.position)


func _context_label() -> String:
	if _at_tray():
		return "推回寄修托盘" if tray_open else "抽出寄修托盘"
	return super()


func _interact() -> bool:
	if _at_tray():
		tray_open = not tray_open
		tray.position = tray_rest + (Vector2(0, 6) if tray_open else Vector2.ZERO)
		return true
	return super()


func _update_cutaway() -> void:
	super()
	$Room/WorkshopWall.visible = contact.visible
	$Room/WestPartition.modulate.a = 0.30 if contact.visible else 1.0
	$Room/EastPartition.modulate.a = $Room/WestPartition.modulate.a
