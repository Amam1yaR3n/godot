extends CanvasLayer

const Wallet := preload("res://characters/polo_man/wallet.gd")
const ServiceButtons := preload("res://ui/touch/service_buttons.gd")
const Estate := preload("res://ui/phone/estate_app.gd")
const ICONS := preload("res://ui/phone/app_icons.png")
const Dialogue := preload("res://ui/dialogue/dialogue_panel.gd")
const CLERK := preload("res://characters/bank_clerk/front.png")
const PLUM := Color("#583981")
const PURPLE := Color("#8555ae")
const INK := Color("#302438")
const PAPER := Color("#faf5fa")
const GREEN := Color("#267149")

var wallet: Wallet
var teller := false
var _amount_page := false
var _depositing := false
var _digits := ""
var _prompt := ""
var _shade := ColorRect.new()
var _card: Control
var _teller_panel: Dialogue
var _balance: Label
var _actions: HBoxContainer
var _controls := ServiceButtons.new()
var _message: Label
var _entry: LineEdit
var _confirm: Button
var _touch_hud: CanvasItem
var _paused_here := false
var _feedback: Tween


func open(host: Node, account: Wallet, at_teller: bool, hud: CanvasItem) -> void:
	if host.get_tree().paused:
		queue_free()
		return
	wallet = account
	teller = at_teller
	if hud and hud.visible:
		_touch_hud = hud
		hud.hide()
	host.add_child(self)


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	layer = 40
	add_child(_shade)
	_shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_shade.color = Color(0.06, 0.05, 0.09, 0.22 if teller else 0.60)
	_shade.add_child(_controls)
	if teller:
		_teller_panel = Dialogue.new()
		_shade.add_child(_teller_panel)
		_teller_panel.build("银行柜员", CLERK, Rect2(17, 12, 64, 64))
		_teller_panel.set_process_input(false)
		_teller_panel.dismissed.connect(_back)
		_balance = Label.new()
		_balance.add_theme_color_override("font_color", Dialogue.PRICE_INK)
		_balance.add_theme_font_size_override("font_size", 11)
		_teller_panel.copy.add_child(_balance)
		_teller_panel.copy.move_child(_balance, 0)
		_message = _teller_panel.line
		_actions = HBoxContainer.new()
		_teller_panel.replies.add_child(_actions)
	else:
		_card = Control.new()
		_shade.add_child(_card)
		_card.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		_card.size = Vector2(340, 223)
	get_tree().paused = true
	_paused_here = true
	_render()


func _box(color: Color, radius := 0) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.set_corner_radius_all(radius)
	return style


func _panel(rect: Rect2, color: Color, radius := 0) -> void:
	var panel := Panel.new()
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_theme_stylebox_override("panel", _box(color, radius))
	_place(panel, rect)


func _place(control: Control, rect: Rect2) -> void:
	_card.add_child(control)
	control.position = rect.position
	control.size = rect.size


func _label(caption: String, rect: Rect2, font_size: int, color: Color, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var label := Label.new()
	label.text = caption
	label.horizontal_alignment = align
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", color)
	_place(label, rect)
	return label


func _button(caption: String, rect: Rect2, action: Callable, dark := false) -> Button:
	var button := Button.new()
	button.text = caption
	button.add_theme_font_size_override("font_size", 12)
	var base := INK if dark else PAPER
	var ink := PAPER if dark else PLUM
	for state in ["normal", "hover", "pressed", "disabled"]:
		var style := _box(base if state in ["normal", "disabled"] else base.lerp(PURPLE, 0.26), 3)
		button.add_theme_stylebox_override(state, style)
	for state in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
		button.add_theme_color_override(state, ink)
	button.add_theme_color_override("font_disabled_color", Color("#97899b"))
	button.pressed.connect(action)
	_place(button, rect)
	_controls.buttons.append(button)
	return button


func _render(receipt := "") -> void:
	_clear_feedback()
	_controls.buttons.clear()
	_entry = null
	_confirm = null
	set_process(_amount_page and OS.has_feature("mobile"))
	if teller:
		_render_teller(receipt)
		return
	for child in _card.get_children():
		_card.remove_child(child)
		child.queue_free()
	_panel(Rect2(0, 0, 340, 223), Color("#25252a"), 9)
	_panel(Rect2(5, 5, 330, 213), Color("#434147"), 6)
	_panel(Rect2(11, 11, 318, 201), PLUM, 2)
	_panel(Rect2(12, 12, 316, 38), PAPER)
	var mark := AtlasTexture.new()
	mark.atlas = ICONS
	var cell := ICONS.get_height()
	mark.region = Rect2(4 * cell, 0, cell, cell)
	var logo := TextureRect.new()
	logo.texture = mark
	logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_place(logo, Rect2(20, 19, 24, 24))
	_label("我的账户", Rect2(113, 17, 114, 24), 16, PLUM, HORIZONTAL_ALIGNMENT_CENTER)
	_label("账户余额", Rect2(161, 13, 157, 15), 9, PLUM, HORIZONTAL_ALIGNMENT_RIGHT)
	_balance = _label(Estate.money(wallet.bank_balance), Rect2(217, 27, 101, 19), 8 if wallet.bank_balance > 9999999999 else 13, GREEN, HORIZONTAL_ALIGNMENT_RIGHT)
	_panel(Rect2(12, 184, 316, 27), PAPER)
	_message = _label("请选择业务", Rect2(20, 55, 300, 26), 14, PAPER, HORIZONTAL_ALIGNMENT_CENTER)
	_position_card(0)
	var back := _button("返回" if _amount_page else "结束", Rect2(91, 186, 158, 23), _back, true)
	if not _amount_page:
		if not receipt.is_empty():
			_message.text = receipt
			_emphasize(true)
		var first := _button("存款", Rect2(91, 90, 158, 31), _select.bind(true))
		_button("取款", Rect2(91, 132, 158, 31), _select.bind(false))
		(back if not receipt.is_empty() else first).grab_focus()
		return
	_prepare_entry()
	_place(_entry, Rect2(70, 90, 200, 31))
	_confirm = _button("确认" + _verb(), Rect2(91, 134, 158, 29), _submit)
	_start_edit()


func _render_teller(receipt: String) -> void:
	for child in _actions.get_children():
		_actions.remove_child(child)
		child.queue_free()
	_balance.text = "存款  " + Estate.money(wallet.bank_balance)
	var back := _teller_panel.back_button
	back.text = "返回" if _amount_page else "结束"
	_controls.buttons.append(back)
	if _amount_page:
		_prepare_entry()
		_entry.custom_minimum_size = Vector2(90, 25)
		_entry.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_actions.add_child(_entry)
		_confirm = _teller_button("确认" + _verb(), _submit)
		_start_edit()
	else:
		_teller_panel.speak("您好，想办理什么业务？" if receipt.is_empty() else receipt)
		var deposit := _teller_button("我要存款", _select.bind(true))
		_teller_button("我要取款", _select.bind(false))
		(back if not receipt.is_empty() else deposit).grab_focus()
	_position_card(0)
	# Touch can arrive in the same frame that the teller opens or changes page.
	_teller_panel.propagate_notification(Container.NOTIFICATION_SORT_CHILDREN)


func _teller_button(caption: String, action: Callable) -> Button:
	var button := _teller_panel.reply(_actions, caption, action)
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_controls.buttons.append(button)
	return button


func _verb() -> String:
	return "存入" if _depositing else "取出"


func _prepare_entry() -> void:
	_prompt = ("您想%s多少？" if teller else "请输入%s金额") % _verb()
	if _depositing:
		_prompt += "   现金 " + Estate.money(wallet.balance)
	if teller:
		_teller_panel.speak(_prompt)
	else:
		_message.text = _prompt
	_entry = LineEdit.new()
	_entry.placeholder_text = "金额"
	_entry.alignment = HORIZONTAL_ALIGNMENT_CENTER
	_entry.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_NUMBER
	_entry.add_theme_font_size_override("font_size", 13)
	_entry.text_changed.connect(_edited)
	_entry.text_submitted.connect(func(_value: String): _submit())


func _start_edit() -> void:
	_confirm.disabled = true
	_entry.grab_focus()
	_entry.edit()


func _process(_delta: float) -> void:
	var keyboard := DisplayServer.virtual_keyboard_get_height()
	var scale_y := _shade.get_screen_transform().get_scale().y
	var covered := maxf(0, keyboard) / scale_y
	if not teller or not is_equal_approx(_teller_panel.keyboard_occlusion, covered):
		_position_card(covered)


func _position_card(covered: float) -> void:
	if teller:
		_teller_panel.keyboard_occlusion = covered
		_teller_panel.fit()
		return
	var height := 223.0
	var available := maxf(0, _shade.size.y - covered)
	var scale_to_fit := minf(1, maxf(0.1, available - 4) / height)
	_card.scale = Vector2.ONE * scale_to_fit
	var width := 340.0
	_card.position.x = roundf((_shade.size.x - width * scale_to_fit) / 2)
	var top := (available - height * scale_to_fit) * 0.5
	_card.position.y = maxf(2, roundf(top))


func _select(depositing: bool) -> void:
	_depositing = depositing
	_amount_page = true
	_digits = ""
	_render()


func _edited(value: String) -> void:
	var valid := value.length() <= 19
	for i in value.length():
		var digit := value.unicode_at(i)
		if digit < 48 or digit > 57:
			valid = false
			break
	if not valid or (value.length() == 19 and value > str(Wallet.MAX_AMOUNT)):
		var caret := _entry.caret_column
		_entry.text = _digits
		_entry.caret_column = mini(caret, _digits.length())
		return
	_clear_feedback()
	_message.text = _prompt
	_digits = value
	_confirm.disabled = _digits.to_int() <= 0


func _submit() -> void:
	if not _amount_page or _confirm.disabled:
		return
	var amount := _digits.to_int()
	var problem := wallet.transfer(amount, _depositing)
	if not problem.is_empty():
		_message.text = problem
		if not teller:
			_emphasize(false)
		_entry.grab_focus()
		return
	_amount_page = false
	_render(("已存入 " if _depositing else "已取出 ") + Estate.money(amount))


func _emphasize(success: bool) -> void:
	_clear_feedback()
	var ink := Color("#adf2ba") if success else Color("#ffd394")
	_message.add_theme_color_override("font_color", ink)
	if success:
		_balance.add_theme_color_override("font_color", GREEN.darkened(0.35))
	_feedback = create_tween().set_ignore_time_scale(true)
	_feedback.tween_interval(0.4)
	if not DisplayServer.accessibility_should_reduce_animation():
		_feedback.tween_method(func(weight: float):
			_message.add_theme_color_override("font_color", ink.lerp(PAPER, weight))
			if success:
				_balance.add_theme_color_override("font_color", GREEN.darkened(0.35).lerp(GREEN, weight)),
				0.0, 1.0, 0.18)
	_feedback.tween_callback(_clear_feedback)


func _clear_feedback() -> void:
	if _feedback:
		_feedback.kill()
		_feedback = null
		_message.add_theme_color_override("font_color", PAPER)
		_balance.add_theme_color_override("font_color", GREEN)


func _back() -> void:
	if _amount_page:
		_amount_page = false
		_render()
	elif not is_queued_for_deletion():
		queue_free()


func _exit_tree() -> void:
	if _paused_here:
		get_tree().paused = false
	if is_instance_valid(_touch_hud):
		_touch_hud.show()


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		_back()
	elif event is InputEventScreenTouch and event.pressed and _entry and _entry.get_global_rect().has_point(event.position):
		_entry.grab_focus()
		_entry.edit()
	elif event is InputEventScreenTouch or event is InputEventScreenDrag:
		_controls.handle_touch(event)
	else:
		return
	get_viewport().set_input_as_handled()
