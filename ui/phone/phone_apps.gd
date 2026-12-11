extends Control

signal scan_requested

const WHATUP := 0
const SCAN := 3
const ICONS := preload("res://ui/phone/app_icons.png")
const CHROME := preload("res://ui/phone/screen_chrome.png")
const NAMES := ["聊么", "Snapmatic", "健身", "AI爽窥", "BuckMe", "坐我行", "飞车兄弟", "罪恶城地产", "美团外卖"]
const PAGE_BACKGROUNDS := [
	Color("#f4f0eb"), Color("#563628"), Color("#25223e"), Color("#2c454c"),
	Color("#f4eefa"), Color("#242537"), Color("#203c36"), Color("#342439"), Color("#fff9ed"),
]
const SCREEN := Rect2(9, 7, 132, 282)
# Once the panel covers the screen, blend its badge into the live page.
const CONTENT_START := 0.58
const PhonePage := preload("res://ui/phone/phone_page.gd")
const ICON_SIZE := 24.0
const COLUMNS := 4
const PAPER := Color("#fff2e8")

const Wallet := preload("res://characters/polo_man/wallet.gd")
const BUCKME := 4
var account := preload("res://ui/phone/buckme_app.gd").new()
const RIDE := 5
var ride := preload("res://ui/phone/ride_app.gd").new()
const SCOOTER := 6
var scooter := preload("res://ui/phone/scooter_bros.gd").new()
const TAKEAWAY := 8
var takeaway := preload("res://ui/phone/takeaway_app.gd").new()
const ESTATE := 7
## Launcher order. IDs also select the original atlas cells and app pages.
const HOME_APPS: Array[int] = [BUCKME, SCOOTER, ESTATE, SCAN, RIDE, WHATUP, TAKEAWAY]
var whatup := preload("res://ui/phone/whatup.gd").new()
var estate := preload("res://ui/phone/estate_app.gd").new()
var selected: int = HOME_APPS[0]
var active := -1
var _progress := 0.0
var _returning := false
var _motion: Tween
var _page: PhonePage
var _press := ColorRect.new()
var _pressed_icon := -1
var _panel := StyleBoxFlat.new()


func _ready() -> void:
	_panel.anti_aliasing = false
	add_child(whatup)
	add_child(estate)
	add_child(scooter)
	add_child(ride)
	add_child(takeaway)
	add_child(account)
	account.hide()
	_press.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_press)
	_press.hide()


func bind_wallet(wallet: Wallet) -> void:
	account.bind_wallet(wallet)


func reset() -> void:
	if _motion:
		_motion.kill()
	if _page:
		_page.hide()
	_page = null
	estate.reset()
	clear_press()
	selected = WHATUP if whatup.has_unread() else HOME_APPS[0]
	active = -1
	_returning = false
	_progress = 0.0
	queue_redraw()


func _slot_center(slot: int) -> Vector2:
	var column := slot % COLUMNS
	var row_size := mini(COLUMNS, HOME_APPS.size() - (slot - column))
	var row := floori(slot / float(COLUMNS))

	return Vector2(75 + (2 * column - row_size + 1) * 15, 143 + row * 40)


func estate_interactive() -> bool:
	return estate.visible and _page_interactive()


func _page_interactive() -> bool:
	return not _returning and _page != null and _page.modulate.a >= 0.5


func app_at(point: Vector2) -> int:
	if active >= 0 and not _page_interactive():
		return -1
	if takeaway.visible:
		return takeaway.target(point)
	if whatup.visible:
		return whatup.target(point)
	if ride.visible:
		return ride.target(point)
	if scooter.visible:
		return scooter.target(point)
	if estate.visible:
		return estate.target(point)
	if active < 0:
		for slot in HOME_APPS.size():
			if Rect2(_slot_center(slot) - Vector2(15,18), Vector2(30,36)).has_point(point):
				return HOME_APPS[slot]
	return -1


func show_press(action: int, point: Vector2) -> void:
	clear_press()
	if active < 0:
		_pressed_icon = action
		queue_redraw()
	elif _page:
		var rect := _page.press_rect(action, point)
		var light_page := active in [ESTATE, WHATUP, TAKEAWAY]
		_set_press_rect(rect, Color(0.15, 0.11, 0.17, 0.18) if light_page else Color(1, 1, 1, 0.18))


func press_home() -> void:
	clear_press()
	_set_press_rect(Rect2(56, 280, 38, 3), Color(0.5, 0.5, 0.5, 0.8))


func _set_press_rect(rect: Rect2, tint: Color) -> void:
	_press.color = tint
	_press.position = rect.position
	_press.size = rect.size
	_press.visible = rect.has_area()


func clear_press() -> void:
	if _pressed_icon >= 0:
		_pressed_icon = -1
		queue_redraw()
	_press.hide()


func select(index: int) -> void:
	if active < 0 and index != selected and HOME_APPS.has(index):
		selected = index
		queue_redraw()


func navigate(event: InputEvent) -> void:
	if active >= 0 and not _page_interactive():
		return
	if active >= 0:
		if takeaway.visible:
			takeaway.navigate(event)
		elif whatup.visible:
			whatup.navigate(event)
		elif ride.visible:
			ride.navigate(event)
		elif scooter.visible:
			scooter.navigate(event)
		elif estate.visible:
			estate.navigate(event)
		return
	var slot := HOME_APPS.find(selected)
	if event.is_action_pressed(&"ui_accept"):
		open_app(selected)
	elif event.is_action_pressed(&"ui_left", true) and slot % COLUMNS > 0:
		select(HOME_APPS[slot - 1])
	elif event.is_action_pressed(&"ui_right", true) and slot % COLUMNS < COLUMNS - 1 and slot + 1 < HOME_APPS.size():
		select(HOME_APPS[slot + 1])
	elif event.is_action_pressed(&"ui_up", true) and slot >= COLUMNS:
		select(HOME_APPS[slot - COLUMNS])
	elif event.is_action_pressed(&"ui_down", true) and slot + COLUMNS < HOME_APPS.size():
		select(HOME_APPS[slot + COLUMNS])


func open_app(index: int) -> void:
	if active >= 0 and not _page_interactive():
		return
	if takeaway.visible:
		takeaway.activate(index)
		return
	if whatup.visible:
		whatup.activate(index)
		return
	if ride.visible:
		ride.activate(index)
		return
	if scooter.visible:
		scooter.activate(index)
		return
	if estate.visible:
		estate.activate(index)
		return
	if active >= 0 or not HOME_APPS.has(index):
		return
	select(index)
	if index == SCAN:
		scan_requested.emit()
		return
	active = index
	_panel.bg_color = PAGE_BACKGROUNDS[index]
	match index:
		TAKEAWAY:
			if takeaway.service:
				_page = takeaway
				takeaway.open()
		BUCKME:
			_page = account
			account.show()
		WHATUP:
			_page = whatup
			whatup.open()
		RIDE:
			_page = ride
			ride.open()
		SCOOTER:
			if scooter.registry:
				_page = scooter
				scooter.open()
		ESTATE:
			if estate.registry:
				_page = estate
				estate.show()
	_set_progress(0.0)
	_transition(false)


func back() -> bool:
	if active < 0:
		return false
	if _returning:
		return true
	if takeaway.visible and takeaway.back():
		return true
	if whatup.visible and whatup.back():
		return true
	if scooter.visible and scooter.back():
		return true
	if estate.visible and estate.back():
		return true
	_transition(true)
	return true


func _transition(returning: bool) -> void:
	if _motion:
		_motion.kill()
	_returning = returning
	var target := 0.0 if returning else 1.0
	if DisplayServer.accessibility_should_reduce_animation():
		_set_progress(target)
		if returning:
			_finish_return()
		return
	var duration := (0.18 if returning else 0.27) * absf(target - _progress)
	_motion = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_motion.tween_method(_set_progress, _progress, target, duration)
	if returning:
		_motion.tween_callback(_finish_return)


func _set_progress(value: float) -> void:
	_progress = value
	if _page:
		_page.modulate.a = smoothstep(CONTENT_START, 1.0, value)
	queue_redraw()


func _finish_return() -> void:
	if _page:
		_page.hide()
	_page = null
	estate.reset()
	active = -1
	_returning = false
	queue_redraw()


func _icon(index: int, center: Vector2, extent: Vector2, alpha := 1.0) -> void:
	var cell := ICONS.get_height()
	draw_texture_rect_region(ICONS, Rect2(-extent * 0.5 + center, extent),
			Rect2(index * cell, 0, cell, cell), Color(Color.WHITE, alpha))


func _caption(title: String, baseline: float, font_size: int, alpha := 1.0) -> void:
	draw_string(get_theme_default_font(), Vector2(SCREEN.position.x, baseline), title,
			HORIZONTAL_ALIGNMENT_CENTER, SCREEN.size.x, font_size, Color(PAPER, alpha))


func _draw() -> void:
	if _progress < CONTENT_START:
		for slot in HOME_APPS.size():
			var i := HOME_APPS[slot]
			var center := _slot_center(slot)
			if selected == i:
				draw_circle(center, 14.0, PAPER)
				draw_circle(center, 13.0, Color("#334447"))
			_icon(i, center, Vector2.ONE * (ICON_SIZE - 2 if i == _pressed_icon else ICON_SIZE))
			if i == WHATUP and whatup.has_unread():
				draw_circle(center + Vector2(9, -9), 3.5, Color("#f16c58"))
		_caption(NAMES[selected], _slot_center(HOME_APPS.size() - 1).y + 39, 10)
	if active < 0:
		return

	# The page expands from the selected badge, then contracts to the same cell.
	var start := _slot_center(HOME_APPS.find(active))
	var start_rect := Rect2(start - Vector2.ONE * 12.0, Vector2.ONE * ICON_SIZE)
	var expansion := ease(minf(1.0, _progress / CONTENT_START), 0.5)
	var page := Rect2(start_rect.position.lerp(SCREEN.position, expansion),
			start_rect.size.lerp(SCREEN.size, expansion))
	_panel.set_corner_radius_all(roundi(lerpf(12, 11, _progress)))
	draw_style_box(_panel, page)
	var badge_alpha := 1.0 - _page.modulate.a if _page else 1.0
	var chrome_tint := Color.WHITE
	if active == WHATUP or active == TAKEAWAY:
		chrome_tint = Color("#555065")
	elif active == BUCKME:
		chrome_tint = Color("#694c76")
	if badge_alpha <= 0.0:
		draw_texture(CHROME, Vector2.ZERO, chrome_tint)
		return
	var center := start.lerp(Vector2(75, 137), expansion)
	var extent := Vector2.ONE * lerpf(24, 36, expansion)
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
	_icon(active, Vector2.ZERO, extent, badge_alpha)
	draw_set_transform(Vector2.ZERO)
	_caption(NAMES[active], 170, 13, smoothstep(0.6, 1.0, expansion) * badge_alpha)
	draw_texture(CHROME, Vector2.ZERO, chrome_tint)
