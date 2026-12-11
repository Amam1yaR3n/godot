extends "res://ui/dialogue/dialogue_panel.gd"

signal ordered(product: Product)
signal slot_selected(index: int)

const PURCHASE_THEME := preload("res://buildings/food_counter/purchase_theme.tres")
const DETAIL_INK := Color("#d9cbbb")
const Wallet := preload("res://characters/polo_man/wallet.gd")
const Product := preload("res://buildings/food_counter/food_product.gd")
const Buff := preload("res://characters/polo_man/consumable_buff.gd")
const VitalsHUD := preload("res://ui/vitals_hud.gd")
const DRAG_SLOP := 5.0
const NO_POINTER := -2
const MOUSE := -1

@export var fit_to_stock := false

@onready var choices: GridContainer = $Scroll/Choices
var replacement_choices: Array[Button] = []
var leave: Button
var _prices: Dictionary[Product, Label] = {}
var stock: Array[Product] = []
var _pointer := NO_POINTER
var _origin := Vector2.ZERO
var _scroll_at_press := 0
var _dragging := false
var _mouse_selecting := false
var _pressed: Button


func configure(speaker: String, portrait: Texture2D) -> void:
	build(speaker, portrait, Rect2(17, 12, 64, 64), PURCHASE_THEME)
	leave = back_button
	scroll = $Scroll
	scroll.reparent(copy, false)
	copy.move_child(scroll, line.get_index() + 1)


func open(greetings: PackedStringArray, wallet: Wallet = null) -> void:
	if choices.get_child_count() == 0:
		var ordered_stock: Array[Product] = []
		for group in Product.Category.values():
			for product in stock:
				if product.category == group:
					ordered_stock.append(product)
		# Both cards reserve the taller footer so the native button titles share a baseline.
		for first in range(0, ordered_stock.size(), 2):
			var pair := ordered_stock.slice(first, first + 2)
			var line_count := 0
			for product in pair:
				line_count = maxi(line_count, product.stat_lines().size())
			for product in pair:
				_add_product(product, line_count)
	for product: Product in _prices:
		_prices[product].text = "$%d" % (wallet.purchase_price(product.price) if wallet else product.price)
	_mouse_selecting = false
	show()
	speak(greetings[randi_range(0, greetings.size() - 1)])
	fit()
	scroll.scroll_vertical = 0
	choices.get_child(0).grab_focus()


func fit() -> void:
	if not scroll or not is_visible_in_tree():
		return
	var safe := _safe_bounds()
	# The full 494-unit panel and its 16-unit outer margin fit two readable cards.
	choices.columns = 2 if safe.size.x >= 510 else 1
	var max_height := clampf(floorf(safe.size.y * 0.32), 70, 111)
	if fit_to_stock:
		scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
		scroll.custom_minimum_size.y = minf(max_height, choices.get_combined_minimum_size().y)
	else:
		scroll.custom_minimum_size.y = max_height
	super.fit()


func _add_product(product: Product, row_lines: int) -> void:
	var button := Button.new()
	button.text = product.item_name
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.custom_minimum_size.y = 37
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	choices.add_child(button)
	button.pressed.connect(ordered.emit.bind(product))
	button.mouse_entered.connect(_on_choice_mouse_entered.bind(button))

	var price := Label.new()
	_prices[product] = price
	price.mouse_filter = Control.MOUSE_FILTER_IGNORE
	price.theme_type_variation = &"CounterPrice"
	button.add_child(price)
	price.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	price.offset_right = -8
	price.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	price.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var details := product.stat_lines()
	if details.is_empty():
		button.icon = product.texture
		return
	_add_effect_details(button, details, row_lines)
	price.anchor_bottom = 0
	price.offset_bottom = 24
	button.draw.connect(_draw_product_icons.bind(button, product.texture, product.benefit_stats()))
	if product.buff and product.buff.duration > 0:
		var duration := Label.new()
		button.add_child(duration)
		duration.mouse_filter = Control.MOUSE_FILTER_IGNORE
		duration.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
		duration.offset_top = 22
		duration.offset_right = -8
		duration.offset_bottom = 38
		duration.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		duration.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		duration.add_theme_font_size_override("font_size", 10)
		duration.add_theme_color_override("font_color", DETAIL_INK)
		duration.text = "持续%d秒" % ceili(product.buff.duration)


func _draw_product_icons(button: Button, art: Texture2D, stats: PackedInt32Array) -> void:
	if art:
		var size := art.get_size()
		size = (size * minf(1.0, minf(24.0 / size.x, 20.0 / size.y))).round()
		button.draw_texture_rect(art, Rect2((Vector2(19, 12) - size / 2).round(), size), false)
	VitalsHUD.draw_stat_icons(button, stats, Vector2(7, 25))


func _add_effect_details(button: Button, lines: PackedStringArray, row_lines: int) -> void:
	var footer_height := 15 * row_lines + 3
	button.custom_minimum_size.y += footer_height
	for state in [&"normal", &"hover", &"pressed", &"hover_pressed"]:
		var box := button.get_theme_stylebox(state).duplicate() as StyleBox
		box.content_margin_bottom = box.get_margin(SIDE_BOTTOM) + footer_height + 13
		box.content_margin_left = 33
		box.content_margin_right = 36
		button.add_theme_stylebox_override(state, box)
	if lines[0].begins_with(Buff.PENALTY_PREFIX):
		_effect_label(button, lines[0], -footer_height, Color("#ffaca2"))
		lines = lines.slice(1)
		footer_height -= 15
	if not lines.is_empty():
		_effect_label(button, "\n".join(lines), -footer_height, DETAIL_INK)


func _effect_label(button: Button, text: String, top: int, ink: Color) -> void:
	var details := Label.new()
	button.add_child(details)
	details.mouse_filter = Control.MOUSE_FILTER_IGNORE
	details.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	details.offset_left = 7
	details.offset_right = -5
	details.offset_top = top
	details.offset_bottom = top + 15 * (text.count("\n") + 1) + 1
	details.add_theme_font_size_override("font_size", 10)
	details.add_theme_color_override("font_color", ink)
	details.add_theme_constant_override("line_spacing", 0)
	details.text = text


func _choice_at(point: Vector2) -> Button:
	if leave.get_global_rect().has_point(point):
		return leave
	if scroll.get_global_rect().has_point(point):
		for button: Button in choices.get_children():
			if button.visible and button.get_global_rect().has_point(point):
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
		_pressed.modulate = Color("#e4cbaa")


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
	if _medicine_input(event):
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey or event is InputEventJoypadButton or event is InputEventJoypadMotion or event is InputEventAction:
		_mouse_selecting = false
	if event.is_action_pressed("ui_cancel"):
		dismissed.emit()
	elif event is InputEventScreenTouch:
		_mouse_selecting = false
		if event.pressed and not event.canceled:
			_begin(TouchID.from_index(event.index), event.position)
		else:
			_end(TouchID.from_index(event.index), event.position, event.canceled)
	elif event is InputEventScreenDrag:
		_move(TouchID.from_index(event.index), event.position)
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


func _draw_slot_stats(button: Button, stats: PackedInt32Array) -> void:
	var at := Vector2(button.size.x - 7, roundf((button.size.y - VitalsHUD.ICON_SIZE) * 0.5))
	VitalsHUD.draw_stat_icons(button, stats, at, HORIZONTAL_ALIGNMENT_RIGHT)


func choose_slot(title: String, labels: PackedStringArray, stats: Array[PackedInt32Array]) -> void:
	reset_choices()
	for button: Button in choices.get_children():
		button.hide()
	for i in labels.size():
		var button := Button.new()
		button.text = "替换栏%d · %s" % [i + 1, labels[i]]
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		button.draw.connect(_draw_slot_stats.bind(button, stats[i]))
		button.custom_minimum_size.y = 37
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		choices.add_child(button)
		button.pressed.connect(slot_selected.emit.bind(i))
		replacement_choices.append(button)
	speak("用%s替换哪一栏？" % title)
	leave.text = "取消"
	scroll.scroll_vertical = 0
	replacement_choices[0].grab_focus()
	fit()


func reset_choices() -> void:
	if replacement_choices.is_empty():
		return
	for button in replacement_choices:
		choices.remove_child(button)
		button.queue_free()
	replacement_choices.clear()
	for button: Button in choices.get_children():
		button.show()
	leave.text = "离开"
