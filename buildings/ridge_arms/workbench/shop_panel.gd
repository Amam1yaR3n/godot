extends PanelContainer
signal dismissed

const TouchID := preload("res://ui/touch/touch_id.gd")
const SafeArea := preload("res://ui/safe_area.gd")

const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const SERVICE_THEME := preload("res://ui/service_theme.tres")
const PAPER := Color("#eadbc0")
const GREEN := Color("#9acb9a")
const AMBER := Color("#eed09b")
var arsenal: Arsenal
var scroll: ScrollContainer
var touch_id := -1
var touch_at := Vector2.ZERO
var scroll_start := 0
var dragged := false
var pressed_button: Button
var _rest_tint := Color.WHITE


func _style(color: Color, horizontal := 6, vertical := 2) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = color
	box.content_margin_left = horizontal
	box.content_margin_right = horizontal
	box.content_margin_top = vertical
	box.content_margin_bottom = vertical
	return box


func _label(parent: Container, pixels: int, color: Color) -> Label:
	var label := Label.new()
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_font_size_override("font_size", pixels)
	label.add_theme_color_override("font_color", color)
	parent.add_child(label)
	return label


func _button(parent: Container, caption: String, callback: Callable) -> Button:
	var button := Button.new()
	button.theme = SERVICE_THEME
	button.text = caption
	button.custom_minimum_size.y = 22
	button.add_theme_font_size_override("font_size", 12)
	button.add_theme_stylebox_override("normal", _style(Color("#394a43")))
	button.add_theme_stylebox_override("hover", _style(Color("#586953")))
	button.add_theme_stylebox_override("pressed", _style(Color("#665a43")))
	button.add_theme_color_override("font_color", PAPER)
	parent.add_child(button)
	button.pressed.connect(callback)
	return button


func _safe_bounds() -> Rect2:
	return SafeArea.bounds_for(get_viewport_rect(), get_viewport().get_screen_transform())


func _arrive(inventory: Arsenal) -> void:
	arsenal = inventory
	_cancel_touch()
	show()


func _release_highlight() -> void:
	if is_instance_valid(pressed_button):
		pressed_button.self_modulate = _rest_tint
	pressed_button = null


func _cancel_touch() -> void:
	_release_highlight()
	touch_id = -1


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_WINDOW_FOCUS_OUT] or (what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree()):
		_cancel_touch()


func _button_contains(button: Button, point: Vector2) -> bool:
	return button.is_visible_in_tree() and not button.disabled and button.get_global_rect().has_point(point) and (
			not scroll or not scroll.is_ancestor_of(button) or scroll.get_global_rect().has_point(point))


func _hit(point: Vector2) -> Button:
	for node: Button in find_children("*", "Button", true, false):
		if _button_contains(node, point):
			return node
	return null


func _back() -> void:
	dismissed.emit()


func _medicine_input(event: InputEvent) -> bool:
	var slots := get_tree().get_first_node_in_group(&"medicine_slots")
	return slots != null and slots.handle_input(event)


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if _medicine_input(event):
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("ui_cancel"):
		_cancel_touch()
		_back()
	elif event is InputEventScreenTouch:
		if event.pressed and not event.canceled and touch_id < 0:
			touch_id = TouchID.from_index(event.index)
			touch_at = event.position
			scroll_start = scroll.scroll_vertical if scroll else 0
			pressed_button = _hit(event.position)
			if pressed_button:
				_rest_tint = pressed_button.self_modulate
				pressed_button.self_modulate = _rest_tint.darkened(0.24)
			dragged = false
		elif (not event.pressed or event.canceled) and TouchID.from_index(event.index) == touch_id:
			var hit := _hit(event.position)
			var activate: bool = not event.canceled and not dragged and hit != null and hit == pressed_button
			_cancel_touch()
			if activate:
				hit.grab_focus()
				hit.pressed.emit()
	elif event is InputEventScreenDrag and TouchID.from_index(event.index) == touch_id:
		dragged = dragged or touch_at.distance_to(event.position) > 5
		if dragged or (is_instance_valid(pressed_button) and not _button_contains(pressed_button, event.position)):
			_release_highlight()
		if dragged and scroll and scroll.get_global_rect().has_point(touch_at):
			scroll.scroll_vertical = scroll_start + roundi(touch_at.y - event.position.y)
	else:
		return
	get_viewport().set_input_as_handled()
