extends "res://buildings/ridge_arms/workbench/part_layers.gd"

const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const Layout := preload("res://buildings/ridge_arms/workbench/pistol_atlas.gd")
const HELD := preload("res://buildings/ridge_arms/workbench/pistol_held_parts.png")
const PREVIEW := preload("res://buildings/ridge_arms/workbench/pistol_preview.png")
const EMPTY := preload("res://characters/items/sidearm_empty.png")
# Atlas rows 0–4 are the frame, slide, grip panel, floorplate and trigger.
const FACTORY_ROWS := [-1, 3, -1, 4, 1, 2]
const FIRST_VARIANT := 5


static func layer_for(mask: int, slot: int, empty: bool) -> int:
	if empty and slot == Arsenal.Slot.MAGAZINE:
		return -1
	var part := Arsenal.slot_part(mask, slot)
	return FIRST_VARIANT + part if part >= 0 else FACTORY_ROWS[slot]


static func paint_layers(canvas: CanvasItem, origin: Vector2, factor: float, mask: int, empty: bool, preview: bool) -> void:
	var art := PREVIEW if preview else HELD
	var regions := Layout.PREVIEW_REGIONS if preview else Layout.HELD_REGIONS
	var offsets := Layout.PREVIEW_OFFSETS if preview else Layout.HELD_OFFSETS
	var layers := [0]
	for slot: int in Arsenal.DRAW_ORDER:
		var layer := layer_for(mask, slot, empty)
		if layer >= 0:
			layers.append(layer)
	for layer: int in layers:
		var src: Rect2 = regions[layer]
		var dest := Rect2(origin + offsets[layer] * factor, src.size * factor)
		canvas.draw_texture_rect_region(art, dest, src)


func _draw() -> void:
	if parts == 0:
		draw_texture_rect(EMPTY if detached else Arsenal.PISTOL, Rect2(-4,-8,20,15), false)
	else:
		paint_layers(self, Vector2(-18,-16), 0.5, parts, detached, false)
