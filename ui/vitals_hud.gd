extends Control

const Vitals := preload("res://characters/polo_man/vitals.gd")
const ICONS := preload("res://ui/vitals_icons.png")
const HEALTH := Color("#e5a1c2")
const STAMINA := Color("#77ebd1")
const TIRED_STAMINA := Color("#779d99")
const FOCUS := Color("#a381f4")
const ROW_HEIGHT := 12
const FOCUS_WIDTH := 44
const EDGE := Color("#251f26")
const TRACK := Color("#463d45")

var _vitals: Vitals


func bind(vitals: Vitals) -> void:
	_vitals = vitals
	_vitals.changed.connect(queue_redraw)
	_vitals.countdown_changed.connect(queue_redraw)
	queue_redraw()


func _draw() -> void:
	if not _vitals:
		return
	_draw_meter(0, 72, _vitals.health, _vitals.extra_health, HEALTH)
	_draw_meter(1, 51, _vitals.stamina, _vitals.extra_stamina, TIRED_STAMINA if _vitals.exhausted else STAMINA)
	_draw_meter(2, FOCUS_WIDTH, _vitals.focus, _vitals.extra_focus, FOCUS)


func focus_touch_rect() -> Rect2:
	var width := roundi(FOCUS_WIDTH * _vitals.focus_cap / Vitals.BASE_CAP) if _vitals else FOCUS_WIDTH
	return Rect2(position + Vector2(0, 2 * ROW_HEIGHT - 2), Vector2(16 + width, ROW_HEIGHT + 10))


func _draw_meter(row: int, base_width: int, value: float, bonus: float, tint: Color) -> void:
	var diameter := ICONS.get_width()
	var y := row * ROW_HEIGHT
	var locked := row == 1 and _vitals.exhausted
	draw_texture_rect_region(ICONS, Rect2(0, y, 11, 11), Rect2(0, row * diameter, diameter, diameter),
			Color.SILVER if locked else Color.WHITE)
	var total_width := base_width + roundi(base_width * bonus / Vitals.BASE_CAP)
	var filled := roundi(base_width * value / Vitals.BASE_CAP)
	if locked:
		filled = mini(filled, total_width - 1)
	draw_rect(Rect2(13, y + 2, total_width + 2, 7), EDGE)
	draw_rect(Rect2(14, y + 3, total_width, 5), TRACK)
	if filled > 0:
		draw_rect(Rect2(14, y + 3, mini(filled, base_width), 5), tint)
	if filled > base_width:
		draw_rect(Rect2(14 + base_width, y + 3, filled - base_width, 5), tint.lightened(0.22))
	if total_width > base_width:
		draw_rect(Rect2(14 + base_width, y + 3, 1, 2), EDGE)
		draw_rect(Rect2(14 + base_width, y + 6, 1, 2), EDGE)

	var seconds := _vitals.seconds_left(row)
	if seconds > 0:
		var clock := "%d:%02d" % [floori(seconds / 60.0), seconds % 60]
		var baseline := Vector2(18 + total_width, y + 9)
		var font := get_theme_default_font()
		draw_string_outline(font, baseline, clock, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, 2, EDGE)
		draw_string(font, baseline, clock, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, tint)
