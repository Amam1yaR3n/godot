extends HBoxContainer

const TouchID := preload("res://ui/touch/touch_id.gd")
const PANEL := preload("res://ui/touch/hud_button.tres")
const CHOICE_SIZE := Vector2(48, 32)
const HOLD_TIME := 0.32
const NO_POINTER := -2
const MOUSE_POINTER := -1

var current_slot := 0
var current_button := Button.new()
var picker := CanvasLayer.new()
var alternate_button := Button.new()
var _normal_style: StyleBoxFlat = PANEL
var _selected_style: StyleBoxFlat
var _touch_icons := false
var _desktop_pressed: Button
var _first_touch_rect := Rect2()
var _pointer := NO_POINTER
var _hold_time := 0.0
var _press_started_ms := 0
var _hover_slot := -1
var _progress := ColorRect.new()


func _ready() -> void:
	_selected_style = _normal_style.duplicate() as StyleBoxFlat
	_selected_style.border_color = Color.WHITE
	_selected_style.bg_color = PANEL.bg_color.lightened(0.12)
	_style_button(current_button, Vector2(43, 30))
	add_child(current_button)
	current_button.draw.connect(_draw_press.bind(current_button))
	_progress.color = PANEL.border_color
	_progress.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_progress.position = Vector2(2, 26)
	current_button.add_child(_progress)
	picker.hide()
	add_child(picker)
	_style_button(alternate_button, current_button.custom_minimum_size)
	add_child(alternate_button)
	alternate_button.draw.connect(_draw_press.bind(alternate_button))
	item_rect_changed.connect(_place_choices)
	visibility_changed.connect(_close)
	set_process(false)


func _style_button(button: Button, extent: Vector2) -> void:
	button.custom_minimum_size = extent
	button.focus_mode = Control.FOCUS_NONE
	button.mouse_filter = Control.MOUSE_FILTER_PASS
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for state in [&"normal", &"hover", &"pressed", &"hover_pressed", &"disabled"]:
		button.add_theme_stylebox_override(state, _normal_style)
	button.add_theme_font_size_override("font_size", 11)
	button.add_theme_color_override("font_color", Color.WHITE)
	button.add_theme_color_override("font_outline_color", Color(0.1, 0.1, 0.1))
	button.add_theme_constant_override("outline_size", 3)
	button.add_theme_constant_override("h_separation", 2)
	button.add_theme_constant_override("icon_max_width", 27)


func _draw_press(button: Button) -> void:
	var held := button == _desktop_pressed or (button == current_button and _pointer != NO_POINTER and not picker.visible)
	if held and not button.disabled:
		button.draw_rect(Rect2(Vector2.ZERO, button.size).grow(-1), Color.WHITE, false, 1)


func show_touch_icons(press_at := Vector2.INF) -> void:
	if _touch_icons:
		return
	_close()
	_touch_icons = true
	# Finish the first touch on the slot that was under the finger before the row collapsed.
	for button: Button in [current_button, alternate_button]:
		if is_visible_in_tree() and button.get_global_rect().has_point(press_at):
			_first_touch_rect = button.get_global_rect()
			current_slot = 0 if button == current_button else 1
			break
	alternate_button.reparent(picker, false)
	alternate_button.custom_minimum_size = CHOICE_SIZE
	alternate_button.reset_size()
	reset_size()
	_refresh()


func _refresh() -> void:
	pass


func _has_alternative() -> bool:
	return false


func _use(_slot: int) -> void:
	pass


func _select(slot: int) -> void:
	_close()
	if slot >= 0:
		_use(slot)


func _alternate_rect() -> Rect2:
	var entry := current_button.get_global_rect()
	return Rect2(Vector2(entry.get_center().x - CHOICE_SIZE.x * 0.5,
			entry.position.y - CHOICE_SIZE.y - 4), CHOICE_SIZE)


func _place_choices() -> void:
	if picker.visible:
		alternate_button.position = _alternate_rect().position


func _open() -> void:
	_progress.hide()
	set_process(false)
	if not _has_alternative():
		return
	picker.layer = get_canvas_layer_node().layer + 2
	picker.show()
	current_button.queue_redraw()
	_place_choices()
	_highlight()


func _highlight() -> void:
	alternate_button.add_theme_stylebox_override("normal", _selected_style if _hover_slot >= 0 else _normal_style)
	current_button.add_theme_stylebox_override("normal", _selected_style if picker.visible else _normal_style)


func _close() -> void:
	_first_touch_rect = Rect2()
	if _desktop_pressed:
		_desktop_pressed.queue_redraw()
		_desktop_pressed = null
	picker.hide()
	_pointer = NO_POINTER
	current_button.queue_redraw()
	_hover_slot = -1
	_hold_time = 0.0
	_progress.hide()
	set_process(false)
	_highlight()


func _choice_at(point: Vector2) -> int:
	if picker.visible and alternate_button.get_global_rect().has_point(point):
		return 1 - current_slot
	return -1


func handle_input(event: InputEvent) -> bool:
	if not is_visible_in_tree() or not can_process():
		return false
	if is_selecting() and event.is_action_pressed("ui_cancel"):
		_close()
		return true
	if event is InputEventScreenTouch:
		if not _touch_icons and event.pressed and not event.canceled and get_global_rect().has_point(event.position):
			show_touch_icons(event.position)
		return _pointer_button(TouchID.from_index(event.index), event.position, event.pressed, event.canceled)
	if event is InputEventScreenDrag:
		return _motion(TouchID.from_index(event.index), event.position)
	if event is InputEventMouse and (Input.emulate_touch_from_mouse or event.device == InputEvent.DEVICE_ID_EMULATION):
		return false
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		return _pointer_button(MOUSE_POINTER, event.position, event.pressed, event.canceled)
	if event is InputEventMouseMotion:
		return _motion(MOUSE_POINTER, event.position)
	return false


func is_selecting() -> bool:
	return _desktop_pressed != null or _pointer != NO_POINTER or picker.visible


func _entry_rect() -> Rect2:
	return _first_touch_rect if _first_touch_rect.has_area() else current_button.get_global_rect()


func _pointer_button(pointer: int, point: Vector2, pressed: bool, canceled: bool) -> bool:
	if not _touch_icons and pointer != MOUSE_POINTER:
		return false
	var button: Button
	if _entry_rect().has_point(point):
		button = current_button
	elif not _touch_icons and alternate_button.get_global_rect().has_point(point):
		button = alternate_button
	if pressed and not is_selecting() and button:
		for panel: Control in get_tree().get_nodes_in_group(&"dialogue_panels"):
			var layer := panel.get_canvas_layer_node()
			if layer and layer.layer >= get_canvas_layer_node().layer and panel.is_visible_in_tree() and panel.get_global_rect().has_point(point):
				_close()
				return false
	if not _touch_icons:
		if pressed and not canceled and button:
			_desktop_pressed = button
			button.queue_redraw()
			return true
		if (not pressed or canceled) and _desktop_pressed:
			if not canceled and button == _desktop_pressed and not _desktop_pressed.disabled:
				_use(0 if button == current_button else 1)
			else:
				_close()
			return true
		return false
	var handled := _touch_button(pointer, point, pressed, canceled)
	if _pointer == NO_POINTER:
		_first_touch_rect = Rect2()
	return handled


func _touch_button(pointer: int, point: Vector2, pressed: bool, canceled: bool) -> bool:
	var on_button := _entry_rect().has_point(point)
	if canceled or not pressed:
		if pointer != _pointer:
			return false
		if canceled:
			_close()
			return true
		# A slow frame can deliver the release before the hold is drawn.
		var held := _hold_time >= HOLD_TIME or Time.get_ticks_msec() - _press_started_ms >= HOLD_TIME * 1000
		if held and not picker.visible:
			_open()
		if picker.visible:
			if on_button:
				_pointer = NO_POINTER
			else:
				_select(_choice_at(point))
		elif on_button and not held:
			_use(current_slot)
		else:
			_close()
		return true
	if _pointer != NO_POINTER:
		return on_button
	if picker.visible:
		_select(_choice_at(point))
		return true
	if not on_button:
		return false
	_pointer = pointer
	current_button.queue_redraw()
	_press_started_ms = Time.get_ticks_msec()
	_hold_time = 0.0
	_progress.size = Vector2(0, 2)
	_progress.visible = _has_alternative()
	set_process(true)
	return true


func _motion(pointer: int, point: Vector2) -> bool:
	if pointer == _pointer and not picker.visible and not _entry_rect().grow(6).has_point(point):
		_close()
		return true
	if picker.visible and (pointer == _pointer or (pointer == MOUSE_POINTER and _pointer == NO_POINTER)):
		var slot := _choice_at(point)
		if slot != _hover_slot:
			_hover_slot = slot
			_highlight()
	return pointer == _pointer


func _process(delta: float) -> void:
	_hold_time += delta / Engine.time_scale
	_progress.size.x = roundf((current_button.size.x - 4) * minf(_hold_time / HOLD_TIME, 1.0))
	if _hold_time >= HOLD_TIME:
		_open()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_PAUSED, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT]:
		if is_instance_valid(picker) and picker.is_inside_tree():
			_close()


func _flash(button: Button) -> void:
	var flash := ColorRect.new()
	flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	flash.color = Color(Color.WHITE, 0.35)
	button.add_child(flash)
	flash.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var tween := flash.create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(flash, "color:a", 0.0, 0.15)
	tween.tween_callback(flash.queue_free)


func _input(event: InputEvent) -> void:
	if handle_input(event):
		get_viewport().set_input_as_handled()
