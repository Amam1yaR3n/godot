extends Control

signal activated
signal action_pressed(action: StringName)
signal fire_pressed
signal cancel_throw_requested
signal fire_released(canceled: bool)
signal aim_started
signal aim_released
signal world_tapped(viewport_position: Vector2)

const TouchID := preload("res://ui/touch/touch_id.gd")
const SafeArea := preload("res://ui/safe_area.gd")

const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const Minimap := preload("res://ui/minimap/minimap.gd")
const VitalsHUD := preload("res://ui/vitals_hud.gd")
const PAD := preload("res://ui/touch/pad.png")
const SPRINT_RING := preload("res://ui/touch/sprint_ring.png")
const THUMB := preload("res://ui/touch/thumb.png")
const AIM := preload("res://ui/aim_cursor.png")
const FIRE_BUTTON := preload("res://ui/touch/fire_button.png")
const BULLET := preload("res://ui/touch/aim.png")
const BUTTON := preload("res://ui/touch/button.png")
const CANCEL_THROW := preload("res://ui/touch/cancel_throw.png")
const PUNCH := preload("res://ui/touch/punch.png")
const RADIUS := 42.0
const SPRINT_RADIUS := 56.0
const STICK_HIT_RADIUS := RADIUS + 4.0
const FIRE_HIT_RADIUS := 28.0
const FIRE_BUTTON_INSET := Vector2(34, 184)
const BOTTOM_ROW_INSET := 20.0
const MEDICINE_WEAPON_GAP := 40.0
const WEAPON_BUTTON_SIZE := Vector2(43, 30)
const DEAD_ZONE := 4.0
const PICKER_HOLD := 0.32
const PANEL := preload("res://ui/touch/hud_button.tres")

var move_finger := -1
var fire_finger := -1
var aim_finger := -1
var movement := Vector2.ZERO
var _move_offset := Vector2.ZERO
var aim_direction := Vector2.ZERO
var sprint_requested := false
var firing := false

var _grenade_held := false
var _cancel_hovered := false
var _aim_offset := Vector2.ZERO
var _safe: Rect2
@onready var _desktop_ammo: Label = $"../RevolverAmmo"
@onready var _phone_button: TextureButton = $"../PhoneButton"
@onready var _medicine_slots := $"../MedicineSlots"
@onready var _vitals: VitalsHUD = $"../Vitals"
@onready var _customs_shop := get_node_or_null("../Vitals/CustomsShop")
@onready var _paint_shop := get_node_or_null("../Vitals/PaintShop")
@onready var _station_service := get_node_or_null("../Vitals/StationService")
@onready var _grenade_slot := $"../GrenadeSlot"
var _map: Minimap
var _weapon_actions: Array = []
var _weapons: Array
var _equipped: Texture2D
var _ammo := ""
var _reload_available := false
var _context_verb := ""
var _context_detail := ""
var _can_accelerate := true
var _combat := true
var _show_focus_button := false
var _vehicle_action := ""
var _context := ""
var _operation := ""
var _holding_item := false
@onready var _discard_hint: Label = $"../DiscardHint"
var _progress := -1.0
var _menu := false
var _context_finger := -1
var _weapon_finger := -1
var _hold_time := 0.0
var _weapon_down_ms := 0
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


func setup(minimap: Minimap, carried: Array[Texture2D]) -> void:
	_map = minimap
	set_carried_weapons(carried)
	resized.connect(_layout)
	SafeArea.watch(self, _layout)
	_map.toggled.connect(_layout)
	_layout()
	var preview := "--touch-controls" in OS.get_cmdline_user_args()
	if preview and not DisplayServer.is_touchscreen_available():
		Input.emulate_touch_from_mouse = true
	if preview or OS.has_feature("mobile") or DisplayServer.is_touchscreen_available():
		_enable()


func set_carried_weapons(carried: Array[Texture2D]) -> void:
	_weapons = []
	_weapon_actions = []
	for slot in carried.size():
		var gun := carried[slot]
		if gun:
			_weapons.append(gun)
			_weapon_actions.append(Arsenal.GUN_SLOT_ACTIONS[slot])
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
	_safe = SafeArea.bounds_for(Rect2(Vector2.ZERO, size), get_screen_transform())
	if _safe.has_area():
		_map.safe_inset = _safe.position
		_map.touch_area = _safe if visible else Rect2()
		var cash: HBoxContainer = $"../Cash"
		var center_offset := _safe.get_center().x - size.x * 0.5
		cash.offset_left = center_offset
		cash.offset_right = center_offset
		cash.offset_top = _safe.position.y + 8
		var jewels := get_node_or_null("../JewelryValue") as Control
		if jewels:
			jewels.offset_left = _safe.position.x
			jewels.offset_right = _safe.end.x - size.x
			jewels.offset_top = cash.offset_top + cash.get_combined_minimum_size().y + 1
		if _map.expanded:
			_map.legend.position = _safe.position + Vector2(8, 8)
		else:
			var map_top := 24 if visible else 12
			_map.position = Vector2(_safe.end.x - 8 - _map.size.x, _safe.position.y + map_top)
			var below_map := _map.position.y + _map.size.y
			var stars: Control = $"../WantedStars"
			stars.position = Vector2(_safe.end.x - 8 - stars.size.x, below_map + 30)
			if visible:
				stars.position.x = minf(stars.position.x, _focus_center().x - FIRE_HIT_RADIUS - stars.size.x)
		var row_y := _bottom_row_center_y()
		_phone_button.position = Vector2(_safe.position.x + 6, row_y - _phone_button.size.y * 0.5).round()
		_desktop_ammo.position.y = roundf(row_y - _desktop_ammo.size.y * 0.5)
		_medicine_slots.position = Vector2(
			_weapon_rect().position.x - MEDICINE_WEAPON_GAP - _medicine_slots.size.x,
			row_y - _medicine_slots.size.y * 0.5).round()
		_grenade_slot.position = Vector2(_ammo_rect().end.x + 14, row_y - _grenade_slot.size.y * 0.5).round()
		_vitals.position = _safe.position + Vector2(8, 8)
	queue_redraw()


func set_state(combat: bool, context: String, operation: String, progress: float, weapon: Texture2D, ammo: String, can_accelerate: bool, explosives_allowed := true, vehicle_action := "", reload_available := false, show_focus_button := false) -> void:
	if _map:
		_grenade_slot.visible = combat and explosives_allowed and not _map.expanded
	if progress >= 0:
		progress = snappedf(progress, 1.0 / 64)
	if _combat == combat and _vehicle_action == vehicle_action and _context == context and _operation == operation and _progress == progress and _equipped == weapon and _ammo == ammo and _reload_available == reload_available and _can_accelerate == can_accelerate and _show_focus_button == show_focus_button:
		return
	if _combat != combat or (_progress < 0) != (progress < 0):
		_reset()
	_combat = combat
	_show_focus_button = show_focus_button
	_vehicle_action = vehicle_action
	if _context != context:
		_set_context_caption(context)
	_reload_available = reload_available
	_operation = operation
	_progress = progress
	_equipped = weapon
	_can_accelerate = can_accelerate
	_ammo = ammo
	queue_redraw()


func _set_context_caption(caption: String) -> void:
	_context = caption
	_context_verb = caption
	_context_detail = ""
	if _text_width(caption) <= 24:
		return
	if caption.begins_with("与") and caption.ends_with("交谈"):
		_context_verb = "交谈"
		_context_detail = caption.trim_prefix("与").trim_suffix("交谈")
		return
	for verb: String in ["拿起", "使用", "购买", "打开", "拿取", "取走", "搜刮", "查看", "关闭", "开启", "破坏", "推回", "抽出", "进入", "离开", "吃", "喝", "拿"]:
		if caption.begins_with(verb):
			_context_verb = verb
			_context_detail = caption.trim_prefix(verb).strip_edges()
			return
	_context_verb = "互动"
	_context_detail = caption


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
	if fire_finger >= 0:
		_release_fire(true)
	move_finger = -1
	movement = Vector2.ZERO
	_move_offset = Vector2.ZERO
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
	return Vector2(_safe.position.x + 94, _safe.end.y - 90).round()


func _fire_center() -> Vector2:
	return Vector2(_safe.position.x + FIRE_BUTTON_INSET.x, _safe.end.y - FIRE_BUTTON_INSET.y).round()


func _cancel_center() -> Vector2:
	return _move_center() + Vector2(52, -58)


func set_grenade_held(held: bool) -> void:
	_grenade_held = held
	_cancel_hovered = false
	queue_redraw()


func _cancel_hit(point: Vector2) -> bool:
	return _combat and _grenade_held and point.distance_to(_cancel_center()) <= FIRE_HIT_RADIUS


func _cancel_throw() -> void:
	fire_finger = -1
	firing = false
	cancel_throw_requested.emit()


func _release_fire(canceled: bool) -> void:
	fire_finger = -1
	firing = false
	fire_released.emit(canceled)


func _aim_center() -> Vector2:
	return (_safe.end - Vector2(84, 82)).round()


func _focus_center() -> Vector2:
	return (_safe.end - FIRE_BUTTON_INSET).round()


func _context_center() -> Vector2:
	return (_safe.end - Vector2(150, 111)).round()


func _vehicle_center() -> Vector2:
	return _context_center() + Vector2.UP * 44


func _punch_center() -> Vector2:
	return (_safe.end - Vector2(147, 49)).round()


func _bottom_row_center_y() -> float:
	return roundf(_safe.end.y - BOTTOM_ROW_INSET)


func _weapon_rect() -> Rect2:
	var top := _bottom_row_center_y() - WEAPON_BUTTON_SIZE.y * 0.5
	return Rect2(Vector2(_safe.get_center().x - 48, top).round(), WEAPON_BUTTON_SIZE)


func _ammo_rect() -> Rect2:
	return Rect2(_weapon_rect().position + Vector2(WEAPON_BUTTON_SIZE.x + 8, 0), Vector2(51, WEAPON_BUTTON_SIZE.y))


func _phone_hit_rect() -> Rect2:
	var icon := _phone_button.get_global_rect()
	var hit := Rect2(icon.get_center() - Vector2(22, 22), Vector2(44, 44))
	hit.position = hit.position.clamp(_safe.position, _safe.end - hit.size)
	return hit


func _has_weapon_choice() -> bool:
	return _weapons.size() > 1 or (_weapons.size() == 1 and _weapons[0] != _equipped)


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
	var finger := TouchID.from_index(event.index)
	if local is InputEventScreenTouch and local.pressed and not local.canceled:
		if not visible:
			_medicine_slots.show_touch_icons(event.position)
			_grenade_slot.show_touch_icons(event.position)
		_enable()
	if not _menu and _weapon_finger < 0 and (_medicine_slots.handle_input(event) or _grenade_slot.handle_input(event)):
		get_viewport().set_input_as_handled()
		return
	if not get_tree().paused and (
			(_customs_shop and _customs_shop.handle_touch(event)) or (_paint_shop and _paint_shop.handle_touch(event))
			or (_station_service and _station_service.handle_touch(event))):
		get_viewport().set_input_as_handled()
		return
	if local is InputEventScreenTouch and local.pressed and not local.canceled:
		if not get_tree().paused and _phone_button.is_visible_in_tree() and _phone_hit_rect().has_point(local.position):
			_phone_button.pressed.emit()
		elif not get_tree().paused and _map.is_visible_in_tree() and _map.get_global_rect().has_point(event.position):
			_reset()
			_map.toggle(event)
			queue_redraw()
		elif not get_tree().paused:
			_press(finger, local.position)
	elif local is InputEventScreenTouch:
		_release(finger, local.position, local.canceled)
	elif not get_tree().paused:
		_drag(finger, local.position)
	get_viewport().set_input_as_handled()


func _press(index: int, point: Vector2) -> void:
	if _menu:
		var choice := _choice_at(point)
		_close_menu(choice)
		return
	if not _safe.has_point(point):
		return
	if _cancel_hit(point):
		_cancel_throw()
	elif _show_focus_button and point.distance_to(_focus_center()) <= FIRE_HIT_RADIUS:
		_flash(Rect2(_focus_center() - Vector2(19, 19), Vector2(38, 38)), true)
		action_pressed.emit(&"toggle_bullet_time")
	elif _combat and _vitals.focus_touch_rect().has_point(get_transform() * point):
		action_pressed.emit(&"toggle_bullet_time")
	elif _combat and _weapon_rect().has_point(point):
		if _weapon_finger < 0 and not _medicine_slots.is_selecting() and not _grenade_slot.is_selecting():
			_weapon_finger = index
			_weapon_down_ms = Time.get_ticks_msec()
			_hold_time = 0
			set_process(_has_weapon_choice())
	elif _combat and _ammo_rect().has_point(point):
		if _reload_available:
			_flash(_ammo_rect())
			action_pressed.emit(&"reload_revolver")
	elif not _vehicle_action.is_empty() and point.distance_to(_vehicle_center()) <= 21:
		_flash(Rect2(_vehicle_center() - Vector2(15, 15), Vector2(30, 30)), true)
		action_pressed.emit(&"touch_vehicle")
	elif not _context.is_empty() and _context_hit(point):
		if _progress >= 0:
			_context_finger = index
		else:
			_flash(Rect2(_context_center() - Vector2(15, 15), Vector2(30, 30)), true)
		action_pressed.emit(&"interact_vehicle")
	elif point.distance_to(_punch_center()) <= 22:
		if _holding_item or not _operation.is_empty():
			_flash(Rect2(_punch_center() - Vector2(15, 15), Vector2(30, 30)), true)
			action_pressed.emit(&"discard_item" if _holding_item else &"operate_vehicle")
		elif _combat:
			_flash(Rect2(_punch_center() - Vector2(15, 15), Vector2(30, 30)), true)
			action_pressed.emit(&"melee_attack")
	elif _combat and point.distance_to(_fire_center()) <= FIRE_HIT_RADIUS:
		if fire_finger < 0:
			fire_finger = index
			firing = true
			fire_pressed.emit()
	elif _combat and point.distance_to(_aim_center()) <= STICK_HIT_RADIUS:
		if aim_finger < 0:
			aim_finger = index
			_update_aim(point)
	elif _progress < 0 and point.distance_to(_move_center()) <= STICK_HIT_RADIUS:
		if move_finger < 0:
			move_finger = index
			_update_movement(point, false)
	else:
		_tap_finger = index
		_tap_origin = point
	queue_redraw()


func _context_hit(point: Vector2) -> bool:
	return point.distance_to(_context_center()) <= 21.0


func aim_pressure() -> float:
	return clampf((_aim_offset.length() - DEAD_ZONE) / (RADIUS - DEAD_ZONE), 0.0, 1.0)


func _update_movement(point: Vector2, dragged: bool) -> void:
	var offset := point - _move_center()
	var distance := offset.length()
	_move_offset = offset.limit_length(SPRINT_RADIUS + 8)
	sprint_requested = dragged and distance > SPRINT_RADIUS
	movement = offset.normalized() * clampf((distance - DEAD_ZONE) / (RADIUS - DEAD_ZONE), 0, 1)


func _update_aim(point: Vector2) -> void:
	var offset := point - _aim_center()
	var distance := offset.length()
	_aim_offset = offset.limit_length(RADIUS)
	var was_aiming := not aim_direction.is_zero_approx()
	aim_direction = _aim_offset.normalized() if distance > DEAD_ZONE else Vector2.ZERO
	if not was_aiming and not aim_direction.is_zero_approx():
		aim_started.emit()
	elif was_aiming and aim_direction.is_zero_approx():
		aim_released.emit()


func _drag(index: int, point: Vector2) -> void:
	if index == _tap_finger and point.distance_to(_tap_origin) > DEAD_ZONE:
		_tap_finger = -1
	if index == move_finger:
		_update_movement(point, true)
	elif index == fire_finger and _grenade_held:
		_cancel_hovered = _cancel_hit(point)
	elif index == aim_finger:
		_update_aim(point)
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
		_move_offset = Vector2.ZERO
		sprint_requested = false
	elif index == aim_finger:
		aim_finger = -1
		_aim_offset = Vector2.ZERO
		aim_direction = Vector2.ZERO
		aim_released.emit()
	elif index == fire_finger:
		if not canceled and _cancel_hit(point):
			_cancel_throw()
		else:
			_release_fire(canceled)
	elif index == _context_finger:
		_context_finger = -1
	elif index == _weapon_finger:
		if _has_weapon_choice() and not _menu and not canceled and Time.get_ticks_msec() - _weapon_down_ms >= PICKER_HOLD * 1000:
			_open_weapon_picker()
		set_process(false)
		_weapon_finger = -1
		if canceled:
			_close_menu(-1)
		elif _menu and not _weapon_rect().grow(6).has_point(point):
			_close_menu(_choice_at(point))
		elif not _menu and _weapon_rect().has_point(point) and Arsenal.EXPLOSIVES.has(_equipped):
			var last := _weapons.find(_desktop_ammo.get_node("Weapon").texture)
			if last >= 0:
				action_pressed.emit(_weapon_actions[last])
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
		if move_finger >= 0 or aim_finger >= 0 or fire_finger >= 0 or _menu or _weapon_finger >= 0:
			_reset()
	elif _weapon_finger >= 0 and not _menu:
		_hold_time += delta / maxf(Engine.time_scale, 0.000001)
		if _hold_time >= PICKER_HOLD:
			_open_weapon_picker()
		queue_redraw()


func _open_weapon_picker() -> void:
	_menu = true
	set_process(false)
	_picker_inset = 0 if DisplayServer.accessibility_should_reduce_animation() else 4
	if _picker_inset > 0:
		_picker_tween = create_tween().set_ignore_time_scale(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_picker_tween.tween_property(self, "_picker_inset", 0.0, 0.14)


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
	draw_style_box(PANEL, rect)
	if selected:
		draw_rect(rect.grow(-1), Color.WHITE, false, 1)


func _text_width(caption: String, font_size := 11) -> float:
	return get_theme_default_font().get_string_size(caption, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x


func _label(caption: String, center: Vector2, font_size := 11) -> void:
	var font := get_theme_default_font()
	var baseline := (center + Vector2(-_text_width(caption, font_size) / 2, (font.get_ascent(font_size) - font.get_descent(font_size)) / 2)).round()
	draw_string_outline(font, baseline, caption, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 3, Color(0.10, 0.10, 0.10))
	var price_at := caption.find("$")
	if price_at < 0:
		draw_string(font, baseline, caption, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size)
		return
	var action := caption.left(price_at)
	draw_string(font, baseline, action, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size)
	draw_string(font, baseline + Vector2(_text_width(action, font_size), 0), caption.substr(price_at),
			HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color("#a6d99e"))


func _show_weapon(texture: Texture2D, rect: Rect2) -> void:
	if texture:
		var extent := texture.get_size()
		var scale_factor := minf((rect.size.x - 8) / extent.x, (rect.size.y - 8) / extent.y)
		extent = (extent * scale_factor).round()
		draw_texture_rect(texture, Rect2((rect.get_center() - extent / 2).round(), extent), false)


func _draw_move_pad() -> void:
	var center := _move_center()
	_stamp(PAD, center)
	var edge := Vector2.ONE * (SPRINT_RADIUS + 1)
	var ring_rect := Rect2(center - edge, edge * 2 + Vector2.ONE)
	var opacity := 1.0 if move_finger >= 0 else 0.72
	if not _can_accelerate:
		opacity = 0.36
	draw_texture_rect(SPRINT_RING, ring_rect, false, Color(Color.WHITE, opacity))
	if sprint_requested and _can_accelerate:
		var angle := _move_offset.angle()
		draw_arc(center, SPRINT_RADIUS, angle - PI / 4, angle + PI / 4, 24, Color("#232323"), 5)
		draw_arc(center, SPRINT_RADIUS, angle - PI / 4, angle + PI / 4, 24, Color.WHITE, 3)
	_stamp(THUMB, center + _move_offset)


func _draw_cancel_throw() -> void:
	var center := _cancel_center()
	_stamp(CANCEL_THROW, center)
	if _cancel_hovered:
		draw_circle(center, 13, Color("#954931"))
	_label("取消", center + Vector2(0, -5), 9)
	_label("投掷", center + Vector2(0, 5), 9)


func _draw() -> void:
	if not is_instance_valid(_map) or _map.expanded:
		return
	if _progress < 0:
		_draw_move_pad()
	if _combat:
		_stamp(PAD, _aim_center())
		var fire_at := _fire_center()
		_stamp(FIRE_BUTTON, fire_at)
		if firing:
			draw_circle(fire_at, 19, Color(0.35, 0.35, 0.35))
		draw_texture_rect(BULLET, Rect2(fire_at - Vector2(9, 16), Vector2(18, 32)), false)
		if _grenade_held:
			_draw_cancel_throw()
		_stamp(AIM, _aim_center() + _aim_offset * 0.56)
		if _show_focus_button:
			var center := _focus_center()
			_stamp(FIRE_BUTTON, center)
			VitalsHUD.draw_stat_icon(self, 2, center - Vector2(15, 15), Color.WHITE, 30)
		_stamp(PUNCH, _punch_center())
		_panel(_weapon_rect(), _weapon_finger >= 0)
		if _weapon_finger >= 0 and not _menu and _has_weapon_choice():
			var bar := _weapon_rect().grow(-2)
			draw_rect(Rect2(bar.position.x, bar.end.y - 2, roundf(bar.size.x * minf(_hold_time / PICKER_HOLD, 1.0)), 2), PANEL.border_color)
		_show_weapon(_desktop_ammo.get_node("Weapon").texture, _weapon_rect())
		if _reload_available:
			_panel(_ammo_rect())
		else:
			draw_rect(_ammo_rect(), Color(PANEL.bg_color, 0.44))
		_label(_ammo, _ammo_rect().get_center())
	if _holding_item or not _operation.is_empty():
		_stamp(BUTTON, _punch_center())
		_label("丢弃" if _holding_item else _operation, _punch_center())
	if not _vehicle_action.is_empty():
		_stamp(BUTTON, _vehicle_center())
		_label(_vehicle_action, _vehicle_center())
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
			_label(_context, center)
		else:
			_stamp(BUTTON, center)
			_label(_context_verb, center)
			if not _context_detail.is_empty():
				var width := _text_width(_context_detail)
				var right := center.x - 20
				draw_rect(Rect2(right - width - 7, center.y - 9, width + 7, 18), PANEL.bg_color)
				_label(_context_detail, Vector2(right - 3 - width * 0.5, center.y))
	if _flash_alpha > 0:
		var tint := Color(Color.WHITE, _flash_alpha)
		if _round_flash:
			draw_circle(_flash_rect.get_center(), _flash_rect.size.x * 0.5, tint)
		else:
			draw_rect(_flash_rect, tint)
	if _menu:
		for i in _weapons.size():
			var rect := _choice_rect(i)
			_panel(rect, i == _selected)
			_show_weapon(_weapons[i], rect.grow(-roundf(_picker_inset)))
			if _weapons[i] == _equipped:
				# A small check stays on the equipped item as the target outline moves.
				var at := rect.position + Vector2(3, 4)
				draw_line(at, at + Vector2(2, 2), Color.WHITE, 1)
				draw_line(at + Vector2(2, 2), at + Vector2(6, -2), Color.WHITE, 1)
