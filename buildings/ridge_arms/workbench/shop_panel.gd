extends PanelContainer
signal dismissed

const Arsenal := preload("res://characters/polo_man/arsenal.gd")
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
	var bounds := get_viewport_rect()
	if OS.has_feature("mobile"):
		var safe := Rect2(DisplayServer.get_display_safe_area())
		var clipped := bounds.intersection(get_viewport().get_screen_transform().affine_inverse() * safe)
		if clipped.has_area():
			bounds = clipped
	return bounds


func _arrive(inventory: Arsenal) -> void:
	arsenal = inventory
	touch_id = -1
	pressed_button = null
	show()


func _hit(point: Vector2) -> Button:
	for node: Button in find_children("*", "Button", true, false):
		if node.is_visible_in_tree() and not node.disabled and node.get_global_rect().has_point(point):
			if not scroll or not scroll.is_ancestor_of(node) or scroll.get_global_rect().has_point(point):
				return node
	return null


func _back() -> void:
	dismissed.emit()


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if event.is_action_pressed("ui_cancel"):
		touch_id = -1
		_back()
	elif event is InputEventScreenTouch:
		if event.pressed and touch_id < 0:
			touch_id = event.index
			touch_at = event.position
			scroll_start = scroll.scroll_vertical if scroll else 0
			pressed_button = _hit(event.position)
			dragged = false
		elif not event.pressed and event.index == touch_id:
			touch_id = -1
			var hit := _hit(event.position)
			if not event.canceled and not dragged and hit != null and hit == pressed_button:
				hit.grab_focus()
				hit.pressed.emit()
			pressed_button = null
	elif event is InputEventScreenDrag and event.index == touch_id:
		dragged = dragged or touch_at.distance_to(event.position) > 5
		if dragged and scroll and scroll.get_global_rect().has_point(touch_at):
			scroll.scroll_vertical = scroll_start + roundi(touch_at.y - event.position.y)
	else:
		return
	get_viewport().set_input_as_handled()
