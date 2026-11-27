extends Control

const STARS := preload("res://ui/wanted/stars.png")
const ICON_SIZE := Vector2(11, 13)
const SPACING := 13
var lit := 0


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST


func show_level(count: int) -> void:
	if count != lit:
		lit = count
		queue_redraw()


func _draw() -> void:
	var frame := Vector2(STARS.get_width() / 2.0, STARS.get_height())
	for star in 5:
		var source := Rect2(Vector2(frame.x if star < lit else 0.0, 0), frame)
		draw_texture_rect_region(STARS, Rect2(Vector2(star * SPACING, 0), ICON_SIZE), source)
