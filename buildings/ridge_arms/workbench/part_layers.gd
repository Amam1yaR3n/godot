extends Node2D

var atlas: Texture2D
var bounds: Rect2
var slots: Array
var parts := 0
var detached := false


func configure(mask: int, empty: bool) -> void:
	if parts != mask or detached != empty:
		parts = mask
		detached = empty
		queue_redraw()


static func variant(mask: int, slot: int) -> int:
	for i in 3:
		if mask & (1 << (slot * 3 + i)):
			return i + 1
	return 0


# Each slot has one factory row followed by three variants. Slot zero is the magazine.
static func paint(canvas: CanvasItem, art: Texture2D, dest: Rect2, mask: int, order: Array, empty := false) -> void:
	var cell := Vector2(art.get_width(), art.get_height() / (4 * order.size()))
	for slot: int in order:
		if empty and slot == 0:
			continue
		var row := slot * 4 + variant(mask, slot)
		canvas.draw_texture_rect_region(art, dest, Rect2(Vector2(0, row * cell.y), cell))


func _draw() -> void:
	paint(self, atlas, bounds, parts, slots, detached)
