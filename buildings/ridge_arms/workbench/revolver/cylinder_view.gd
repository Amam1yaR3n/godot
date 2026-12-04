extends Node2D

const Rev := preload("res://characters/items/revolver_parts.gd")
const HELD := preload("res://buildings/ridge_arms/workbench/revolver/held.png")
const RECT := Rect2(-10,-17,40,28)
var rows := PackedInt32Array()

const FACES := preload("res://buildings/ridge_arms/workbench/revolver/faces.png")
var capacity := 6
var seated := 0
var openness := 0.0
var gleam := -1
var spin: Tween


func configure(mask: int) -> void:
	rows = PackedInt32Array([0])
	for slot: int in [Rev.Slot.GRIP, Rev.Slot.TRIGGER, Rev.Slot.BARREL, Rev.Slot.CYLINDER, Rev.Slot.SIGHT]:
		var variant := Rev.variant(mask, slot)
		rows.append(Rev.FIRST[slot] + variant if variant else 1 + Rev.PARTS.size() + slot)
	if spin:
		spin.kill()
	_set_gleam(-1)


func turn_flutes() -> void:
	if spin:
		spin.kill()
	_set_gleam(0)
	spin = create_tween()
	for offset in [2, 4, -1]:
		spin.tween_interval(0.04)
		spin.tween_callback(_set_gleam.bind(offset))


func _set_gleam(offset: int) -> void:
	gleam = offset
	queue_redraw()


func _draw() -> void:
	for row in rows:
		draw_texture_rect_region(HELD,RECT,Rect2(0,28*row,40,28))
	if openness > 0.08:
		var dest := Rect2(Vector2(0, -15) + Vector2(-4, 7)*openness, Vector2(19,19)*0.8)
		draw_texture_rect_region(FACES, dest, Rect2(seated*19,(capacity-5)*19,19,19))
	elif gleam >= 0:
		draw_line(Vector2(5,-9+gleam),Vector2(8,-9+gleam),Color("#c0cbd0"))
