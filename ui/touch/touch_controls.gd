extends Control

signal activated
signal action_pressed(action: StringName)
signal fire_pressed

const Minimap := preload("res://ui/minimap/minimap.gd")
const PAD := preload("res://ui/touch/pad.png")
const THUMB := preload("res://ui/touch/thumb.png")
const AIM := preload("res://ui/touch/aim.png")
const BUTTON := preload("res://ui/touch/button.png")
const PUNCH := preload("res://ui/touch/punch.png")
const EQUIP := [&"equip_pistol", &"equip_revolver", &"equip_uzi", &"equip_carbine", &"equip_shotgun", &"equip_ak47"]
const RADIUS := 31.0
const DEAD_ZONE := 4.0
const PANEL := Color(0.09, 0.09, 0.09, 0.76)
const EDGE := Color(0.88, 0.88, 0.88, 0.72)

var move_finger := -1
var aim_finger := -1
var movement := Vector2.ZERO
var aim_direction := Vector2.ZERO
var firing := false

var _origin := Vector2.ZERO
var _aim_origin := Vector2.ZERO
var _aim_offset := Vector2.ZERO
var _safe: Rect2
var _map: Minimap
var _weapons: Array
var _equipped: Texture2D
var _ammo := ""
var _combat := true
var _context := ""
var _operation := ""
var _progress := -1.0
var _menu := false
var _weapon_finger := -1
var _hold_time := 0.0
var _selected := -1


func setup(minimap: Minimap, weapons: Array) -> void:
	_map = minimap
	_weapons = weapons
	resized.connect(_layout)
	_map.toggled.connect(_layout)
	_layout()
	var preview := "--touch-controls" in OS.get_cmdline_user_args()
	if preview and not DisplayServer.is_touchscreen_available():
		Input.emulate_touch_from_mouse = true
	if preview or OS.has_feature("mobile") or DisplayServer.is_touchscreen_available():
		_enable()


func _enable() -> void:
	if not visible:
		show()
		_layout()
		activated.emit()


func _layout() -> void:
	_reset()
	_safe = Rect2(Vector2.ZERO, size)
	if OS.has_feature("mobile"):
		var display_area := Rect2(DisplayServer.get_display_safe_area())
		var usable := _safe.intersection(get_screen_transform().affine_inverse() * display_area)
		if usable.has_area():
			_safe = usable
	if _safe.has_area() and visible and not _map.expanded:
		_map.position = _safe.position + Vector2(8, 8)
		var inset := size.x - _safe.end.x
		var cash: Control = get_node("../Cash")
		cash.offset_right = -12 - inset
		cash.offset_top = 8 + _safe.position.y
		var stars: Control = get_node("../WantedStars")
		stars.offset_left = -75 - inset
		stars.offset_right = -12 - inset
		stars.offset_top = 33 + _safe.position.y
		stars.offset_bottom = 46 + _safe.position.y
	queue_redraw()


func set_state(combat: bool, context: String, operation: String, progress: float, weapon: Texture2D, ammo: String) -> void:
	if _combat == combat and _context == context and _operation == operation and _progress == progress and _equipped == weapon and _ammo == ammo:
		return
	if _combat != combat or (_progress < 0) != (progress < 0):
		_reset()
	_combat = combat
	_context = context
	_operation = operation
	_progress = progress
	_equipped = weapon
	_ammo = ammo
	queue_redraw()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_WINDOW_FOCUS_OUT, NOTIFICATION_PAUSED]:
		_reset()


func _reset() -> void:
	move_finger = -1
	movement = Vector2.ZERO
	aim_finger = -1
	aim_direction = Vector2.ZERO
	_aim_offset = Vector2.ZERO
	firing = false
	_weapon_finger = -1
	_menu = false
	_selected = -1
	queue_redraw()


func _move_center() -> Vector2:
	return (_origin if move_finger >= 0 else Vector2(_safe.position.x + 57, _safe.end.y - 51)).round()


func _aim_center() -> Vector2:
	return (_safe.end - Vector2(53, 51)).round()


func _context_center() -> Vector2:
	return (_safe.end - Vector2(129, 87)).round()


func _punch_center() -> Vector2:
	return (_safe.end - Vector2(122, 36)).round()


func _weapon_rect() -> Rect2:
	return Rect2((_safe.end - Vector2(104, 136)).round(), Vector2(43, 29))


func _ammo_rect() -> Rect2:
	return Rect2(_weapon_rect().position + Vector2(45, 0), Vector2(51, 29))


func _choice_rect(index: int) -> Rect2:
	var grid := _weapon_rect().position + Vector2(-54, -72)
	return Rect2(grid + Vector2(index % 3 * 50, floori(index / 3.0) * 34), Vector2(48, 32))


func _choice_at(point: Vector2) -> int:
	for i in _weapons.size():
		if _choice_rect(i).has_point(point):
			return i
	return -1


func _input(event: InputEvent) -> void:
	if not is_instance_valid(_map):
		return
	if not (event is InputEventScreenTouch or event is InputEventScreenDrag):
		return
	var local := make_input_local(event)
	if local is InputEventScreenTouch and local.pressed and not local.canceled:
		_enable()
		if _map.expanded or (not get_tree().paused and _map.get_global_rect().has_point(event.position)):
			_reset()
			_map.toggle()
			queue_redraw()
		elif not get_tree().paused:
			_press(local.index, local.position)
	elif local is InputEventScreenTouch:
		_release(local.index, local.position, local.canceled)
	elif not get_tree().paused:
		_drag(local.index, local.position)
	get_viewport().set_input_as_handled()


func _press(index: int, point: Vector2) -> void:
	if _menu:
		var choice := _choice_at(point)
		_close_menu(choice)
		return
	if not _safe.has_point(point):
		return
	if _combat and _weapon_rect().has_point(point):
		if _weapon_finger < 0:
			_weapon_finger = index
			_hold_time = 0
	elif _combat and _ammo_rect().has_point(point):
		action_pressed.emit(&"reload_revolver")
	elif not _context.is_empty() and _context_hit(point):
		action_pressed.emit(&"interact_vehicle")
	elif point.distance_to(_punch_center()) <= 22:
		if not _operation.is_empty():
			action_pressed.emit(&"operate_vehicle")
		elif _combat:
			action_pressed.emit(&"melee_attack")
	elif _combat and aim_finger < 0 and point.distance_to(_aim_center()) <= RADIUS + 8:
		aim_finger = index
		_aim_origin = point
	elif move_finger < 0 and _progress < 0 and point.x < _safe.get_center().x and point.y >= _safe.get_center().y:
		move_finger = index
		_origin = point
	queue_redraw()


func _context_hit(point: Vector2) -> bool:
	var half_width := maxf(22, _text_width(_context) / 2 + 7)
	return Rect2(_context_center() - Vector2(half_width, 21), Vector2(2 * half_width, 42)).has_point(point)


func _drag(index: int, point: Vector2) -> void:
	if index == move_finger:
		var offset := point - _origin
		movement = offset.normalized() * clampf((offset.length() - DEAD_ZONE) / (RADIUS - DEAD_ZONE), 0, 1)
	elif index == aim_finger:
		_aim_offset = (point - _aim_origin).limit_length(RADIUS)
		var distance := _aim_offset.length()
		aim_direction = _aim_offset.normalized() if distance >= DEAD_ZONE else Vector2.ZERO
		if not firing and distance >= RADIUS * 0.91:
			firing = true
			fire_pressed.emit()
		elif distance < RADIUS * 0.72:
			firing = false
	elif index == _weapon_finger:
		if _menu:
			_selected = _choice_at(point)
		elif not _weapon_rect().grow(6).has_point(point):
			_weapon_finger = -1
	else:
		return
	queue_redraw()


func _release(index: int, point: Vector2, canceled: bool) -> void:
	if index == move_finger:
		move_finger = -1
		movement = Vector2.ZERO
	elif index == aim_finger:
		aim_finger = -1
		_aim_offset = Vector2.ZERO
		aim_direction = Vector2.ZERO
		firing = false
	elif index == _weapon_finger:
		_weapon_finger = -1
		if canceled:
			_close_menu(-1)
		elif _menu and not _weapon_rect().grow(6).has_point(point):
			_close_menu(_choice_at(point))
	queue_redraw()


func _close_menu(choice: int) -> void:
	_menu = false
	_selected = -1
	_weapon_finger = -1
	if choice >= 0:
		action_pressed.emit(EQUIP[choice])
	queue_redraw()


func _process(delta: float) -> void:
	if get_tree().paused:
		if move_finger >= 0 or aim_finger >= 0 or _menu or _weapon_finger >= 0:
			_reset()
	elif _weapon_finger >= 0 and not _menu:
		_hold_time += delta
		if _hold_time >= 0.32:
			_menu = true
			queue_redraw()


func _stamp(texture: Texture2D, at: Vector2) -> void:
	draw_texture(texture, (at - texture.get_size() * 0.5).round())


func _panel(rect: Rect2, selected := false) -> void:
	draw_rect(rect, PANEL)
	draw_rect(rect, Color.WHITE if selected else EDGE, false, 1)


func _text_width(caption: String) -> float:
	return get_theme_default_font().get_string_size(caption, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x


func _label(caption: String, center: Vector2) -> void:
	var font := get_theme_default_font()
	var baseline := (center + Vector2(-_text_width(caption) / 2, (font.get_ascent(11) - font.get_descent(11)) / 2)).round()
	draw_string_outline(font, baseline, caption, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, 3, Color(0.10, 0.10, 0.10))
	draw_string(font, baseline, caption, HORIZONTAL_ALIGNMENT_LEFT, -1, 11)


func _show_weapon(texture: Texture2D, rect: Rect2) -> void:
	if texture:
		var extent := texture.get_size()
		var scale_factor := minf((rect.size.x - 8) / extent.x, (rect.size.y - 8) / extent.y)
		extent = (extent * scale_factor).round()
		draw_texture_rect(texture, Rect2((rect.get_center() - extent / 2).round(), extent), false)


func _draw() -> void:
	if not is_instance_valid(_map) or _map.expanded:
		return
	if _progress < 0:
		_stamp(PAD, _move_center())
		_stamp(THUMB, _move_center() + movement * 22)
	if _combat:
		_stamp(PAD, _aim_center())
		_stamp(AIM, _aim_center() + _aim_offset * 0.70)
		_stamp(PUNCH, _punch_center())
		_panel(_weapon_rect(), _weapon_finger >= 0)
		_show_weapon(_equipped, _weapon_rect())
		_panel(_ammo_rect())
		_label(_ammo, _ammo_rect().get_center())
	if not _operation.is_empty():
		_stamp(BUTTON, _punch_center())
		_label(_operation, _punch_center())
	if not _context.is_empty():
		var center := _context_center()
		var width := _text_width(_context)
		if width <= 24:
			_stamp(BUTTON, center)
		else:
			_panel(Rect2(center - Vector2(width / 2 + 5, 13), Vector2(width + 10, 26)))
		if _progress >= 0:
			draw_arc(center, 18, -PI / 2, -PI / 2 + TAU * _progress, 48, Color.WHITE, 2)
		_label(_context, center)
	if _menu:
		for i in _weapons.size():
			var rect := _choice_rect(i)
			_panel(rect, i == _selected or _weapons[i] == _equipped)
			_show_weapon(_weapons[i], rect)
