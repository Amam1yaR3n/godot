extends "res://ui/phone/phone_page.gd"

signal choose_requested
signal book_requested
signal cancel_requested

const BOOK := 310
const CHOOSE := 311
const BACK := 312
const CANCEL := 313
const PRIMARY := Rect2(16, 207, 118, 23)
const SECONDARY := Rect2(16, 234, 118, 23)
const PINK := Color("#e465a7")
const INK := Color("#1c1927")
const CARD := Color("#302b3c")
const PAPER := Color("#fff5f8")
const MINT := Color("#82d9c0")
const CAB := preload("res://vehicles/island_taxi/rolling.png")
var waypoint := Vector2.INF
var place := ""
var status := "":
	set(value):
		if value != status:
			status = value
			reveal_area(Rect2(16, 165, 118, 28), INK)
			queue_redraw()
var available := true
var pending := false
var focused := CHOOSE
var box := StyleBoxFlat.new()


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	hide()


func open() -> void:
	focused = CANCEL if pending else (BOOK if available and waypoint.is_finite() else CHOOSE)
	show()
	queue_redraw()


func press_rect(action: int, _point: Vector2) -> Rect2:
	match action:
		BACK: return Rect2(12, 24, 22, 20)
		BOOK: return PRIMARY
	return SECONDARY


func target(point: Vector2) -> int:
	if press_rect(BACK, point).has_point(point):
		return BACK
	if pending and SECONDARY.has_point(point):
		return CANCEL
	if available:
		if waypoint.is_finite() and PRIMARY.has_point(point):
			return BOOK
		if SECONDARY.has_point(point):
			return CHOOSE
	return -1


func activate(id: int) -> void:
	if id == BACK:
		get_parent().back()
	elif pending and id == CANCEL:
		cancel_requested.emit()
		reveal_area(Rect2(11, 197, 128, 66), INK)
	elif available and id == BOOK and waypoint.is_finite():
		book_requested.emit()
	elif available and id == CHOOSE:
		choose_requested.emit()


func navigate(event: InputEvent) -> void:
	if event.is_action_pressed("ui_accept"):
		activate(focused)
	elif available and (event.is_action_pressed("ui_down") or event.is_action_pressed("ui_up")):
		focused = BOOK if focused == CHOOSE and waypoint.is_finite() else CHOOSE
		queue_redraw()


func _panel(rect: Rect2, color: Color, radius := 3) -> void:
	box.bg_color = color
	box.set_corner_radius_all(radius)
	draw_style_box(box, rect)


func _label(at: Vector2, caption: String, extent: float, pixels: int, ink := PAPER, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(get_theme_default_font(), at, caption, align, extent, pixels, ink)


func _button(rect: Rect2, caption: String, id: int) -> void:
	_panel(rect, PINK if focused == id else CARD)
	_panel(rect.grow(-1), INK)
	_label(rect.position + Vector2(8, 16), caption, 101, 10)


func _draw() -> void:
	draw_rect(Rect2(10, 24, 130, 243), INK)
	draw_rect(Rect2(10, 24, 130, 20), PINK)
	_label(Vector2(16, 39), "‹", 12, 15, INK)
	_label(Vector2(28, 38), "行程详情", 94, 10, INK, HORIZONTAL_ALIGNMENT_CENTER)
	_panel(Rect2(16, 51, 118, 47), CARD)
	draw_circle(Vector2(25, 65), 3.5, MINT)
	draw_colored_polygon(PackedVector2Array([Vector2(22,66), Vector2(28,66), Vector2(25,71)]), MINT)
	draw_circle(Vector2(25, 65), 1.3, CARD)
	_label(Vector2(34, 70), "目的地", 90, 9)
	draw_line(Vector2(22, 76), Vector2(128, 76), Color("#474052"))
	_label(Vector2(22, 91), place if waypoint.is_finite() else "待指定", 106, 10)
	_panel(Rect2(16, 104, 118, 58), CARD)
	var cell := CAB.get_size() / Vector2(12, 8)
	draw_texture_rect_region(CAB, Rect2(Vector2(18, 105), cell * 0.49), Rect2(Vector2.ZERO, cell))
	_label(Vector2(78, 137), "海岛出租车", 53, 9)
	if not status.is_empty():
		_label(Vector2(16, 186), status, 118, 10, PINK, HORIZONTAL_ALIGNMENT_CENTER)
	if not (pending or available):
		return
	_panel(Rect2(11, 197, 128, 66), Color("#38303f"))
	draw_line(Vector2(60, 201), Vector2(90, 201), Color("#a49ba8"), 1)
	if available:
		if waypoint.is_finite():
			_button(PRIMARY, "前往目的地", BOOK)
		_button(SECONDARY, "指定目的地", CHOOSE)
	else:
		_button(SECONDARY, "取消行程", CANCEL)
