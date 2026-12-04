extends Control

const ICONS := preload("res://ui/phone/app_icons.png")
const CHROME := preload("res://ui/phone/screen_chrome.png")
const NAMES := ["聊么", "Snapmatic", "健身", "AI爽窥", "元交", "坐我行", "飞车兄弟", "罪恶城地产"]
const PAGE_BACKGROUNDS := [
	Color("#163d46"), Color("#563628"), Color("#25223e"), Color("#2c454c"),
	Color("#372445"), Color("#242537"), Color("#203c36"), Color("#342439"),
]
const SCREEN := Rect2(9, 7, 132, 282)
const ICON_SIZE := 24.0
const COLUMNS := 4
const PAPER := Color("#fff2e8")

const SCOOTER := 6
var scooter := preload("res://ui/phone/scooter_bros.gd").new()
const ESTATE := 7
var estate := preload("res://ui/phone/estate_app.gd").new()
var selected := 0
var active := -1
var _progress := 0.0
var _returning := false
var _motion: Tween
var _panel := StyleBoxFlat.new()


func _ready() -> void:
	_panel.anti_aliasing = false
	add_child(estate)
	add_child(scooter)


func reset() -> void:
	if _motion:
		_motion.kill()
	estate.reset()
	scooter.hide()
	selected = 0
	active = -1
	_returning = false
	_progress = 0.0
	queue_redraw()


func _center(index: int) -> Vector2:
	return Vector2(30 + (index % COLUMNS) * 30, 121 + floori(index / float(COLUMNS)) * 43)


func app_at(point: Vector2) -> int:
	if scooter.visible:
		return scooter.target(point)
	if estate.visible:
		return estate.target(point)
	if active < 0:
		for i in NAMES.size():
			if Rect2(_center(i) - Vector2(15,18), Vector2(30,36)).has_point(point):
				return i
	return -1


func select(index: int) -> void:
	if active < 0 and index >= 0 and index < NAMES.size() and index != selected:
		selected = index
		queue_redraw()


func navigate(event: InputEvent) -> void:
	if active >= 0:
		if scooter.visible:
			scooter.navigate(event)
		elif estate.visible:
			estate.navigate(event)
		return
	if event.is_action_pressed(&"ui_accept"):
		open_app(selected)
	elif event.is_action_pressed(&"ui_left", true):
		select(selected - 1 if selected % COLUMNS > 0 else selected)
	elif event.is_action_pressed(&"ui_right", true):
		select(selected + 1 if selected % COLUMNS < COLUMNS - 1 else selected)
	elif event.is_action_pressed(&"ui_up", true):
		select(selected - COLUMNS if selected >= COLUMNS else selected)
	elif event.is_action_pressed(&"ui_down", true):
		select(selected + COLUMNS if selected + COLUMNS < NAMES.size() else selected)


func open_app(index: int) -> void:
	if scooter.visible:
		scooter.activate(index)
		return
	if estate.visible:
		estate.activate(index)
		return
	if active >= 0:
		return
	select(index)
	active = index
	_panel.bg_color = PAGE_BACKGROUNDS[index]
	_transition(false)


func back() -> bool:
	if active < 0:
		return false
	if scooter.visible and scooter.back():
		return true
	if estate.visible and estate.back():
		return true
	if not _returning:
		estate.reset()
		scooter.hide()
		_transition(true)
	return true


func _transition(returning: bool) -> void:
	if _motion:
		_motion.kill()
	_returning = returning
	var target := 0.0 if returning else 1.0
	var duration := (0.18 if returning else 0.27) * absf(target - _progress)
	_motion = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_motion.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_motion.tween_method(_set_progress, _progress, target, duration)
	if returning:
		_motion.tween_callback(_finish_return)


func _set_progress(value: float) -> void:
	_progress = value
	if active == SCOOTER and scooter.registry and _progress >= 1 and not scooter.visible and not _returning:
		scooter.open()
	estate.visible = active == ESTATE and estate.registry != null and _progress >= 1 and not _returning
	queue_redraw()


func _finish_return() -> void:
	active = -1
	_returning = false
	queue_redraw()


func _icon(index: int, center: Vector2, extent: Vector2) -> void:
	var cell := ICONS.get_height()
	draw_texture_rect_region(ICONS, Rect2(-extent * 0.5 + center, extent),
			Rect2(index * cell, 0, cell, cell))


func _caption(title: String, baseline: float, font_size: int, alpha := 1.0) -> void:
	draw_string(get_theme_default_font(), Vector2(SCREEN.position.x, baseline), title,
			HORIZONTAL_ALIGNMENT_CENTER, SCREEN.size.x, font_size, Color(PAPER, alpha))


func _draw() -> void:
	if _progress < 1.0:
		for i in NAMES.size():
			var center := _center(i)
			if selected == i:
				draw_circle(center, 14.0, PAPER)
				draw_circle(center, 13.0, Color("#334447"))
			_icon(i, center, Vector2.ONE * ICON_SIZE)
		_caption(NAMES[selected], 223.0, 10)
	if active < 0:
		return

	# The page expands from the selected badge, then contracts to the same cell.
	var start := _center(active)
	var start_rect := Rect2(start - Vector2.ONE * 12.0, Vector2.ONE * ICON_SIZE)
	var page := Rect2(start_rect.position.lerp(SCREEN.position, _progress),
			start_rect.size.lerp(SCREEN.size, _progress))
	_panel.set_corner_radius_all(roundi(lerpf(12, 11, _progress)))
	draw_style_box(_panel, page)
	var center := start.lerp(Vector2(75, 137), _progress)
	var extent := Vector2.ONE * lerpf(24, 36, _progress)
	var accent := sin(PI * _progress)
	var angle := 0.0
	match active:
		0: center.y -= accent * 3.0
		1: extent *= 1.0 + 0.12 * accent
		2: extent.x *= 1.0 + 0.15 * accent
		3: angle = -0.48 * accent
		4: extent.x *= 1.0 - 0.38 * accent
		5: center.x += accent * 5.0
		6: angle = -0.12 * accent
		7: center.y += accent * 5.0
	draw_set_transform(center, angle)
	_icon(active, Vector2.ZERO, extent)
	draw_set_transform(Vector2.ZERO)
	_caption(NAMES[active], 170, 13, smoothstep(0.6, 1.0, _progress))
	draw_texture(CHROME, Vector2.ZERO)
