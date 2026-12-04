extends "res://buildings/ridge_arms/workbench/part_layers.gd"

const Layout := preload("res://buildings/ridge_arms/workbench/ak/atlas_layout.gd")
const Ak := preload("res://characters/items/ak_parts.gd")
const HELD := preload("res://buildings/ridge_arms/workbench/ak/held.png")
const PREVIEW := preload("res://buildings/ridge_arms/workbench/ak/preview.png")
# Native held canvas origin (8,24) plus the right-palm contact (22,14) at 2x.
const HELD_ORIGIN := Vector2(-26,-26)


static func paint_plate(canvas: CanvasItem, art: Texture2D, regions: Array, offsets: Array,
		origin: Vector2, pitch: float, mask: int, empty: bool) -> void:
	var base: Rect2 = regions[0]
	canvas.draw_texture_rect_region(art, Rect2(origin + offsets[0]*pitch, base.size*pitch), base)
	for slot: int in Ak.DRAW_ORDER:
		if empty and slot == Ak.Slot.MAGAZINE:
			continue
		var index := 1 + 4*slot + variant(mask,slot)
		var src: Rect2 = regions[index]
		canvas.draw_texture_rect_region(art, Rect2(origin + offsets[index]*pitch, src.size*pitch), src)


static func paint_preview(canvas: CanvasItem, origin: Vector2, pitch: float, mask: int) -> void:
	paint_plate(canvas, PREVIEW, Layout.PREVIEW_REGIONS, Layout.PREVIEW_OFFSETS, origin, pitch, mask, false)


func _draw() -> void:
	paint_plate(self, HELD, Layout.HELD_REGIONS, Layout.HELD_OFFSETS, HELD_ORIGIN, 0.5, parts, detached)
