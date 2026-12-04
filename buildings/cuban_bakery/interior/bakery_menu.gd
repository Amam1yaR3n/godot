extends PanelContainer

signal ordered(product: Product)
signal dismissed

const Product := preload("res://buildings/food_counter/food_product.gd")
const DRAG_SLOP := 5.0
const NO_POINTER := -2
const MOUSE := -1

@export var fit_to_stock := false

@onready var line: Label = $Contents/Header/Line
@onready var leave: Button = $Contents/Header/Leave
@onready var scroll: ScrollContainer = $Contents/Scroll
@onready var choices: GridContainer = $Contents/Scroll/Choices
var stock: Array[Product] = []
var _pointer := NO_POINTER
var _origin := Vector2.ZERO
var _scroll_at_press := 0
var _dragging := false
var _mouse_selecting := false
var _pressed: Button
var _opening: Tween


func _ready() -> void:
	leave.pressed.connect(dismissed.emit)
	get_viewport().size_changed.connect(_layout)


func open(greetings: PackedStringArray) -> void:
	if choices.get_child_count() == 0:
		for group in Product.Category.values():
			for product in stock:
				if product.category == group:
					_add_product(product)
	_mouse_selecting = false
	line.text = greetings[randi_range(0, greetings.size() - 1)]
	show()
	_layout()
	scroll.scroll_vertical = 0
	choices.get_child(0).grab_focus()
	choices.modulate.a = 0.25
	if _opening:
		_opening.kill()
	_opening = create_tween()
	_opening.tween_property(choices, "modulate:a", 1.0, 0.17)


func _layout() -> void:
	var safe := get_viewport_rect()
	if OS.has_feature("mobile"):
		var device := Rect2(DisplayServer.get_display_safe_area())
		var clipped := safe.intersection(get_viewport().get_screen_transform().affine_inverse() * device)
		if clipped.has_area():
			safe = clipped
	var width := minf(374, safe.size.x - 16)
	choices.columns = 2 if width >= 300 else 1
	var max_height := clampf(floorf(safe.size.y * 0.32), 70, 111)
	if fit_to_stock:
		scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
		scroll.custom_minimum_size.y = minf(max_height, choices.get_combined_minimum_size().y)
	else:
		scroll.custom_minimum_size.y = max_height
	size = Vector2(width, get_combined_minimum_size().y)
	position = Vector2(safe.get_center().x - size.x * 0.5, safe.end.y - size.y - 8).round()


func _add_product(product: Product) -> void:
	var button := Button.new()
	button.text = product.item_name
	button.icon = product.texture
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.custom_minimum_size.y = 37
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	choices.add_child(button)
	button.pressed.connect(ordered.emit.bind(product))
	button.mouse_entered.connect(_on_choice_mouse_entered.bind(button))

	var price := Label.new()
	price.text = "$%d" % product.price
	price.mouse_filter = Control.MOUSE_FILTER_IGNORE
	price.add_theme_color_override("font_color", Color("#37623e"))
	price.add_theme_font_size_override("font_size", 12)
	button.add_child(price)
	price.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	price.offset_right = -8
	price.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	price.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	if product.buff:
		_add_effect_details(button, price, product.buff.stat_lines())


func _add_effect_details(button: Button, price: Label, lines: PackedStringArray) -> void:
	var footer_height := 15 * lines.size() + 3
	button.custom_minimum_size.y += footer_height
	for state in [&"normal", &"hover", &"pressed", &"hover_pressed"]:
		var box := button.get_theme_stylebox(state).duplicate() as StyleBox
		box.content_margin_bottom = box.get_margin(SIDE_BOTTOM) + footer_height
		box.content_margin_right = 36
		button.add_theme_stylebox_override(state, box)
	price.offset_bottom = -footer_height
	var details := Label.new()
	button.add_child(details)
	details.mouse_filter = Control.MOUSE_FILTER_IGNORE
	details.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	details.offset_left = 7
	details.offset_right = -5
	details.offset_top = -footer_height
	details.offset_bottom = -2
	details.add_theme_font_size_override("font_size", 10)
	details.add_theme_color_override("font_color", Color("#58463c"))
	details.add_theme_constant_override("line_spacing", 0)
	details.text = "\n".join(lines)


func _choice_at(point: Vector2) -> Button:
	if leave.get_global_rect().has_point(point):
		return leave
	if scroll.get_global_rect().has_point(point):
		for button: Button in choices.get_children():
			if button.get_global_rect().has_point(point):
				return button
	return null


# Pointer selection must leave a partially visible row under the cursor.
# Keyboard navigation keeps the ScrollContainer's normal focus tracking.
func _focus_choice(choice: Button) -> void:
	if choice and not choice.has_focus(true):
		scroll.follow_focus = false
		choice.grab_focus()
		scroll.follow_focus = true


# Scrolling with the wheel can move a new row under a stationary mouse.
func _on_choice_mouse_entered(choice: Button) -> void:
	if _mouse_selecting:
		_focus_choice(choice)


func _clear_press() -> void:
	if is_instance_valid(_pressed):
		_pressed.modulate = Color.WHITE
	_pressed = null
	_pointer = NO_POINTER
	_dragging = false


func _begin(id: int, point: Vector2) -> void:
	if _pointer != NO_POINTER:
		return
	_pointer = id
	_origin = point
	_scroll_at_press = scroll.scroll_vertical
	_pressed = _choice_at(point)
	if _pressed:
		_pressed.modulate = Color("#dcc9a8")


func _move(id: int, point: Vector2) -> void:
	if id != _pointer:
		return
	if point.distance_to(_origin) > DRAG_SLOP:
		_dragging = true
		if _pressed:
			_pressed.modulate = Color.WHITE
			_pressed = null
	if _dragging and scroll.get_global_rect().has_point(_origin):
		scroll.scroll_vertical = _scroll_at_press + roundi(_origin.y - point.y)


func _end(id: int, point: Vector2, canceled: bool) -> void:
	if id != _pointer:
		return
	_move(id, point)
	var button := _pressed
	_clear_press()
	if not canceled and button and button == _choice_at(point):
		_focus_choice(button)
		button.pressed.emit()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_PAUSED, NOTIFICATION_VISIBILITY_CHANGED]:
		_clear_press()


# Screen touches have no emulated mouse in this project. Both pointers use the
# same slop and release rule. The ScrollContainer owns its wheel and scrollbar.
func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if event is InputEventKey or event is InputEventJoypadButton or event is InputEventJoypadMotion or event is InputEventAction:
		_mouse_selecting = false
	if event.is_action_pressed("ui_cancel"):
		dismissed.emit()
	elif event is InputEventScreenTouch:
		_mouse_selecting = false
		if event.pressed and not event.canceled:
			_begin(event.index, event.position)
		else:
			_end(event.index, event.position, event.canceled)
	elif event is InputEventScreenDrag:
		_move(event.index, event.position)
	elif event is InputEventPanGesture or (event is InputEventMouseButton and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]):
		_mouse_selecting = true
		return
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_mouse_selecting = false
		if event.pressed:
			var bar := scroll.get_v_scroll_bar()
			if bar.visible and bar.get_global_rect().has_point(event.position):
				return
			_begin(MOUSE, event.position)
		elif _pointer == MOUSE:
			_end(MOUSE, event.position, event.canceled)
		else:
			return
	elif event is InputEventMouseMotion:
		if _pointer == MOUSE:
			_move(MOUSE, event.position)
		elif _pointer == NO_POINTER and event.button_mask == 0:
			_mouse_selecting = true
			_focus_choice(_choice_at(event.position))
			return
		else:
			return
	else:
		return
	get_viewport().set_input_as_handled()
