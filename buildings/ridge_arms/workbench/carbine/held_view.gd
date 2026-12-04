extends "res://buildings/ridge_arms/workbench/part_layers.gd"

const Layout := preload("res://buildings/ridge_arms/workbench/carbine/atlas_layout.gd")
const Carbine := preload("res://characters/items/carbine_parts.gd")
const HELD := preload("res://buildings/ridge_arms/workbench/carbine/held.png")
const PREVIEW := preload("res://buildings/ridge_arms/workbench/carbine/preview.png")


static func paint_preview(canvas: CanvasItem, origin: Vector2, pitch: float, mask: int) -> void:
	for slot: int in Carbine.DRAW_ORDER:
		var i := slot * 4 + variant(mask, slot)
		var src: Rect2 = Layout.PREVIEW_REGIONS[i]
		var dest := Rect2(origin + Layout.PREVIEW_OFFSETS[i] * pitch, src.size * pitch)
		canvas.draw_texture_rect_region(PREVIEW, dest, src)


func _draw() -> void:
	for slot: int in Carbine.DRAW_ORDER:
		if detached and slot == Carbine.Slot.MAGAZINE:
			continue
		var rect: Rect2 = Layout.HELD_RECTS[slot]
		var src := Rect2(Vector2(variant(parts, slot) * rect.size.x, Layout.HELD_Y[slot]), rect.size)
		draw_texture_rect_region(HELD, Rect2(Vector2(-25,-22) + rect.position * 0.5, rect.size * 0.5), src)
