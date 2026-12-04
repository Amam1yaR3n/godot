extends Control

signal activated
signal action_pressed(action: StringName)
signal fire_pressed
signal aim_started
signal aim_released
signal world_tapped(viewport_position: Vector2)

const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const Minimap := preload("res://ui/minimap/minimap.gd")
const VitalsHUD := preload("res://ui/vitals_hud.gd")
const PAD := preload("res://ui/touch/pad.png")
const THUMB := preload("res://ui/touch/thumb.png")
const AIM := preload("res://ui/touch/aim.png")
const BUTTON := preload("res://ui/touch/button.png")
const PUNCH := preload("res://ui/touch/punch.png")
const EQUIP := [&"equip_pistol", &"equip_revolver", &"equip_uzi", &"equip_carbine", &"equip_shotgun", &"equip_ak47", &"equip_sniper", &"equip_grenade", &"equip_sticky"]
const RADIUS := 42.0
const STICK_HIT_RADIUS := RADIUS + 4.0
const DEAD_ZONE := 4.0
const PICKER_HOLD := 0.32
const PANEL := Color(0.09, 0.09, 0.09, 0.76)
const EDGE := Color(0.88, 0.88, 0.88, 0.72)

var move_finger := -1
var aim_finger := -1
var movement := Vector2.ZERO
var aim_direction := Vector2.ZERO
var sprint_requested := false
var firing := false

var _aim_offset := Vector2.ZERO
var _safe: Rect2
@onready var _phone_button: TextureButton = $"../PhoneButton"
@onready var _vitals: VitalsHUD = $"../Vitals"
@onready var _customs_shop := get_node_or_null("../Vitals/CustomsShop")
@onready var _paint_shop := get_node_or_null("../Vitals/PaintShop")
@onready var _station_service := get_node_or_null("../Vitals/StationService")
var _map: Minimap
var _weapon_actions: Array = []
var _weapons: Array
var _equipped: Texture2D
var _ammo := ""
var _can_accelerate := true
var _combat := true
var _context := ""
var _operation := ""
var _holding_item := false
@onready var _discard_hint: Label = $"../DiscardHint"
var _progress := -1.0
var _menu := false
var _context_finger := -1
var _weapon_finger := -1
var _hold_time := 0.0
var _tap_finger := -1
var _tap_origin := Vector2.ZERO
var _selected := -1
var _flash_rect := Rect2()
var _round_flash := false
var _flash_alpha := 0.0:
	set(value):
		_flash_alpha = value
		queue_redraw()
var _flash_tween: Tween
var _picker_inset := 0.0:
	set(value):
		_picker_inset = value
		queue_redraw()
var _picker_tween: Tween


func setup(minimap: Minimap, catalogue: Array, owned: Dictionary) -> void:
	_map = minimap
	set_owned_weapons(catalogue, owned)
	resized.connect(_layout)
	_map.toggled.connect(_layout)
	_layout()
	var preview := "--touch-controls" in OS.get_cmdline_user_args()
	if preview and not DisplayServer.is_touchscreen_available():
		Input.emulate_touch_from_mouse = true
	if preview or OS.has_feature("mobile") or DisplayServer.is_touchscreen_available():
		_enable()


func set_owned_weapons(catalogue: Array, owned: Dictionary) -> void:
	_weapons = []
	_weapon_actions = []
	for index in catalogue.size():
		if owned.has(catalogue[index]):
			_weapons.append(catalogue[index])
			_weapon_actions.append(EQUIP[index])
	queue_redraw()


func _enable() -> void:
	if not visible:
		show()
		_layout()
		activated.emit()


func set_holding_item(holding: bool) -> void:
	if _holding_item == holding:
		return
	_holding_item = holding
	_update_discard_hint()
	queue_redraw()


func _update_discard_hint() -> void:
	_discard_hint.visible = _holding_item and not visible and not _map.expanded


func _layout() -> void:
	_update_discard_hint()
	_reset()
	_safe = Rect2(Vector2.ZERO, size)
	if OS.has_feature("mobile"):
		var display_area := Rect2(DisplayServer.get_display_safe_area())
		var usable := _safe.intersection(get_screen_transform().affine_inverse() * display_area)
		if usable.has_area():
			_safe = usable
	if _safe.has_area():
		_map.safe_inset = _safe.position
		var cash: HBoxContainer = $"../Cash"
		var center_offset := _safe.get_center().x - size.x * 0.5
		cash.offset_left = center_offset
		cash.offset_right = center_offset
		cash.offset_top = _safe.position.y + 8
		var jewels := get_node_or_null("../JewelryValue") as HBoxContainer
		if jewels:
			jewels.offset_left = _safe.position.x
			jewels.offset_right = _safe.end.x - size.x
			jewels.offset_top = cash.offset_top + cash.get_combined_minimum_size().y + 1
		if _map.expanded:
			_map.legend.position = _safe.position + Vector2(8, 8)
		else:
			_map.position = Vector2(_safe.end.x - 8 - _map.size.x, _safe.position.y + 8)
			var below_map := _map.position.y + _map.size.y
			var stars: Control = $"../WantedStars"
			stars.position = Vector2(_safe.end.x - 8 - stars.size.x, below_map + 30)
		_phone_button.position = Vector2(_safe.position.x + 6, _safe.end.y - 6 - _phone_button.size.y)
		_vitals.position = _safe.position + Vector2(8, 8)
	queue_redraw()


func set_state(combat: bool, context: String, operation: String, progress: float, weapon: Texture2D, ammo: String, can_accelerate: bool) -> void:
	if progress >= 0:
		progress = snappedf(progress, 1.0 / 64)
	if _combat == combat and _context == context and _operation == operation and _progress == progress and _equipped == weapon and _ammo == ammo and _can_accelerate == can_accelerate:
		return
	if _combat != combat or (_progress < 0) != (progress < 0):
		_reset()
	_combat = combat
	_context = context
	_operation = operation
	_progress = progress
	_equipped = weapon
	_can_accelerate = can_accelerate
	_ammo = ammo
	queue_redraw()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_WINDOW_FOCUS_OUT, NOTIFICATION_PAUSED]:
		_reset()


func _reset() -> void:
	_tap_finger = -1
	set_process(false)
	if _flash_tween:
		_flash_tween.kill()
	_flash_alpha = 0
	if _picker_tween:
		_picker_tween.kill()
	_picker_inset = 0
	move_finger = -1
	movement = Vector2.ZERO
	sprint_requested = false
	aim_finger = -1
	aim_direction = Vector2.ZERO
	_aim_offset = Vector2.ZERO
	firing = false
	_context_finger = -1
	_weapon_finger = -1
	_menu = false
	_selected = -1
	queue_redraw()


func _move_center() -> Vector2:
	return Vector2(_safe.position.x + 86, _safe.end.y - 82).round()


func _aim_center() -> Vector2:
	return (_safe.end - Vector2(84, 82)).round()


func _context_center() -> Vector2:
	return (_safe.end - Vector2(150, 111)).round()


func _punch_center() -> Vector2:
	return (_safe.end - Vector2(147, 49)).round()


func _weapon_rect() -> Rect2:
	return Rect2(Vector2(_safe.get_center().x - 48, _safe.end.y - 43).round(), Vector2(43, 29))


func _ammo_rect() -> Rect2:
	return Rect2(_weapon_rect().position + Vector2(45, 0), Vector2(51, 29))


func _choice_rect(index: int) -> Rect2:
	var columns := mini(_weapons.size(), 3)
	var rows := ceili(_weapons.size() / 3.0)
	var grid := Vector2(_safe.get_center().x - (columns * 50 - 2) * 0.5, _weapon_rect().position.y - rows * 34 - 4).round()
	return Rect2(grid + Vector2(index % 3 * 50, floori(index / 3.0) * 34), Vector2(48, 32))


func _choice_at(point: Vector2) -> int:
	for i in _weapons.size():
		if _choice_rect(i).has_point(point):
			return i
	return -1


func _input(event: InputEvent) -> void:
	if not is_instance_valid(_map) or _map.expanded:
		return
	if not (event is InputEventScreenTouch or event is InputEventScreenDrag):
		return
	var local := make_input_local(event)
	if local is InputEventScreenTouch and local.pressed and not local.canceled:
		_enable()
	if not get_tree().paused and (
			(_customs_shop and _customs_shop.handle_touch(event)) or (_paint_shop and _paint_shop.handle_touch(event))
			or (_station_service and _station_service.handle_touch(event))):
		get_viewport().set_input_as_handled()
		return
	if local is InputEventScreenTouch and local.pressed and not local.canceled:
		if not get_tree().paused and _phone_button.is_visible_in_tree() and _phone_button.get_global_rect().has_point(event.position):
			_phone_button.pressed.emit()
		elif not get_tree().paused and _map.is_visible_in_tree() and _map.get_global_rect().has_point(event.position):
			_reset()
			_map.toggle(event)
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
	if _combat and _vitals.focus_touch_rect().has_point(get_transform() * point):
		action_pressed.emit(&"toggle_bullet_time")
	elif _combat and _weapon_rect().has_point(point):
		if _weapon_finger < 0:
			_weapon_finger = index
			_hold_time = 0
			set_process(true)
	elif _combat and _ammo_rect().has_point(point):
		_flash(_ammo_rect())
		action_pressed.emit(&"reload_revolver")
	elif not _context.is_empty() and _context_hit(point):
		if _progress >= 0:
			_context_finger = index
		else:
			var width := _text_width(_context)
			var extent := Vector2(30, 30) if width <= 24 else Vector2(width + 10, 26)
			_flash(Rect2(_context_center() - extent * 0.5, extent), width <= 24)
		action_pressed.emit(&"interact_vehicle")
	elif point.distance_to(_punch_center()) <= 22:
		if _holding_item or not _operation.is_empty():
			_flash(Rect2(_punch_center() - Vector2(15, 15), Vector2(30, 30)), true)
			action_pressed.emit(&"discard_item" if _holding_item else &"operate_vehicle")
		elif _combat:
			_flash(Rect2(_punch_center() - Vector2(15, 15), Vector2(30, 30)), true)
			action_pressed.emit(&"melee_attack")
	elif _combat and point.distance_to(_aim_center()) <= STICK_HIT_RADIUS:
		if aim_finger < 0:
			aim_finger = index
			_update_aim(point, false)
	elif _progress < 0 and point.distance_to(_move_center()) <= STICK_HIT_RADIUS:
		if move_finger < 0:
			move_finger = index
			_update_movement(point, false)
	else:
		_tap_finger = index
		_tap_origin = point
	queue_redraw()


func _context_hit(point: Vector2) -> bool:
	var half_width := maxf(22, _text_width(_context) / 2 + 7)
	return Rect2(_context_center() - Vector2(half_width, 21), Vector2(2 * half_width, 42)).has_point(point)


func aim_pressure() -> float:
	return clampf((_aim_offset.length() - DEAD_ZONE) / (RADIUS - DEAD_ZONE), 0.0, 1.0)


func _update_movement(point: Vector2, dragged: bool) -> void:
	var offset := point - _move_center()
	var distance := offset.length()
	sprint_requested = dragged and distance > RADIUS
	movement = offset.normalized() * clampf((distance - DEAD_ZONE) / (RADIUS - DEAD_ZONE), 0, 1)


func _update_aim(point: Vector2, dragged: bool) -> void:
	var offset := point - _aim_center()
	var distance := offset.length()
	_aim_offset = offset.limit_length(RADIUS)
	var was_aiming := not aim_direction.is_zero_approx()
	aim_direction = _aim_offset.normalized() if distance > DEAD_ZONE else Vector2.ZERO
	if not was_aiming and not aim_direction.is_zero_approx():
		aim_started.emit()
	elif was_aiming and aim_direction.is_zero_approx():
		aim_released.emit()
	if dragged and not firing and distance > RADIUS:
		firing = true
		fire_pressed.emit()
	elif distance <= RADIUS:
		firing = false


func _drag(index: int, point: Vector2) -> void:
	if index == _tap_finger and point.distance_to(_tap_origin) > DEAD_ZONE:
		_tap_finger = -1
	if index == move_finger:
		_update_movement(point, true)
	elif index == aim_finger:
		_update_aim(point, true)
	elif index == _weapon_finger:
		if _menu:
			_selected = _choice_at(point)
		elif not _weapon_rect().grow(6).has_point(point):
			_weapon_finger = -1
			set_process(false)
	else:
		return
	queue_redraw()


func _release(index: int, point: Vector2, canceled: bool) -> void:
	if index == _tap_finger:
		_tap_finger = -1
		if not canceled and not get_tree().paused and point.distance_to(_tap_origin) <= DEAD_ZONE:
			world_tapped.emit(get_global_transform_with_canvas() * point)
	if index == move_finger:
		move_finger = -1
		movement = Vector2.ZERO
		sprint_requested = false
	elif index == aim_finger:
		aim_finger = -1
		_aim_offset = Vector2.ZERO
		aim_direction = Vector2.ZERO
		aim_released.emit()
		firing = false
	elif index == _context_finger:
		_context_finger = -1
	elif index == _weapon_finger:
		set_process(false)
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
	if _picker_tween:
		_picker_tween.kill()
	if choice >= 0:
		_flash(_weapon_rect())
		action_pressed.emit(_weapon_actions[choice])
	queue_redraw()


func _process(delta: float) -> void:
	if get_tree().paused:
		if move_finger >= 0 or aim_finger >= 0 or _menu or _weapon_finger >= 0:
			_reset()
	elif _weapon_finger >= 0 and not _menu:
		_hold_time += delta
		if _hold_time >= PICKER_HOLD:
			_menu = true
			set_process(false)
			_picker_inset = 4
			_picker_tween = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			_picker_tween.tween_property(self, "_picker_inset", 0.0, 0.14)
		queue_redraw()


func _flash(rect: Rect2, rounded := false) -> void:
	if _flash_tween:
		_flash_tween.kill()
	_flash_rect = rect
	_round_flash = rounded
	_flash_alpha = 0.35
	_flash_tween = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_flash_tween.tween_property(self, "_flash_alpha", 0.0, 0.15)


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


func _draw_active_rim(center: Vector2, direction: Vector2) -> void:
	var angle := direction.angle()
	draw_arc(center, RADIUS, angle - PI / 4, angle + PI / 4, 20, Color.WHITE, 2)


func _draw() -> void:
	if not is_instance_valid(_map) or _map.expanded:
		return
	if _progress < 0:
		_stamp(PAD, _move_center())
		if sprint_requested and _can_accelerate:
			_draw_active_rim(_move_center(), movement)
		_stamp(THUMB, _move_center() + movement * 29)
	if _combat:
		_stamp(PAD, _aim_center())
		if firing and Arsenal.GUNS.has(_equipped):
			_draw_active_rim(_aim_center(), aim_direction)
		_stamp(AIM, _aim_center() + _aim_offset * 0.56)
		_stamp(PUNCH, _punch_center())
		_panel(_weapon_rect(), _weapon_finger >= 0)
		if _weapon_finger >= 0 and not _menu:
			var bar := _weapon_rect().grow(-2)
			draw_rect(Rect2(bar.position.x, bar.end.y - 2, roundf(bar.size.x * _hold_time / PICKER_HOLD), 2), EDGE)
		_show_weapon(_equipped, _weapon_rect())
		_panel(_ammo_rect())
		_label(_ammo, _ammo_rect().get_center())
	if _holding_item or not _operation.is_empty():
		_stamp(BUTTON, _punch_center())
		_label("丢弃" if _holding_item else _operation, _punch_center())
	if not _context.is_empty():
		var center := _context_center()
		if _progress >= 0:
			draw_circle(center, 19, Color(0.10, 0.10, 0.10))
			draw_arc(center, 17, -PI / 2, TAU - PI / 2, 48, Color(0.44, 0.44, 0.44), 2)
			if _progress > 0:
				draw_arc(center, 17, -PI / 2, -PI / 2 + TAU * _progress, 48, Color.WHITE, 2)
			if _context_finger >= 0:
				draw_circle(center, 14, Color(0.34, 0.34, 0.34))
				center.y += 1
		else:
			var width := _text_width(_context)
			if width <= 24:
				_stamp(BUTTON, center)
			else:
				_panel(Rect2(center - Vector2(width / 2 + 5, 13), Vector2(width + 10, 26)))
		_label(_context, center)
	if _flash_alpha > 0:
		var tint := Color(Color.WHITE, _flash_alpha)
		if _round_flash:
			draw_circle(_flash_rect.get_center(), _flash_rect.size.x * 0.5, tint)
		else:
			draw_rect(_flash_rect, tint)
	if _menu:
		for i in _weapons.size():
			var rect := _choice_rect(i)
			_panel(rect, i == _selected or _weapons[i] == _equipped)
			_show_weapon(_weapons[i], rect.grow(-roundf(_picker_inset)))
