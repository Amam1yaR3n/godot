extends CanvasLayer

const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const ServiceButtons := preload("res://ui/touch/service_buttons.gd")

var arsenal: Arsenal
@onready var _buttons := ServiceButtons.new()
var _choices: Dictionary[Texture2D, Button] = {}
var _buy_ammo: Callable
var _touch_hud: Control
var _touch_visible := false
var _touch_input := false


func open(host: Node, inventory: Arsenal, touch: Control, buy_ammo := Callable()) -> void:
	if host.get_tree().paused:
		queue_free()
		return
	arsenal = inventory
	_buy_ammo = buy_ammo
	if touch:
		_touch_hud = touch
		_touch_visible = touch.visible
		_touch_input = touch.is_processing_input()
		touch._reset()
		touch.set_process_input(false)
		touch.hide()
	name = "WeaponCaseMenu"
	process_mode = PROCESS_MODE_ALWAYS
	layer = 40
	host.add_child(self)
	get_tree().paused = true


func _ready() -> void:
	var shade := ColorRect.new()
	shade.color = Color(0, 0, 0, 0.6)
	add_child(shade)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	shade.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var panel := PanelContainer.new()
	var frame := StyleBoxFlat.new()
	frame.bg_color = Color("#292929")
	frame.set_content_margin_all(10)
	panel.add_theme_stylebox_override("panel", frame)
	center.add_child(panel)
	var rows := VBoxContainer.new()
	panel.add_child(rows)
	_heading(rows, "武器箱")
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 8)
	rows.add_child(columns)
	_column(columns, "短武器", Arsenal.SHORT_GUNS)
	_column(columns, "长武器", Arsenal.LONG_GUNS)
	if _buy_ammo.is_valid():
		_button(rows, "购买弹药", _open_ammo)
	var close := _button(rows, "关闭", queue_free)
	close.grab_focus()
	shade.add_child(_buttons)
	_refresh()


func _heading(parent: Container, caption: String) -> void:
	var label := Label.new()
	label.text = caption
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	parent.add_child(label)


func _column(parent: Container, caption: String, guns: Array) -> void:
	var list := VBoxContainer.new()
	list.custom_minimum_size.x = 120
	parent.add_child(list)
	_heading(list, caption)
	for gun: Texture2D in guns:
		if arsenal.owned.has(gun):
			var choice := _button(list, "", _choose.bind(gun))
			choice.toggle_mode = true
			_choices[gun] = choice
	if list.get_child_count() == 1:
		_heading(list, "空")


func _button(parent: Container, caption: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = caption
	button.custom_minimum_size.y = 28
	button.add_theme_font_size_override("font_size", 13)
	parent.add_child(button)
	button.pressed.connect(action)
	_buttons.buttons.append(button)
	return button


func _choose(gun: Texture2D) -> void:
	arsenal.carry(gun)
	_refresh()


func _refresh() -> void:
	for gun in _choices:
		var selected := arsenal.can_equip(gun)
		var button := _choices[gun]
		button.set_pressed_no_signal(selected)
		var title := "加特林" if gun == Arsenal.GATLING else str(Arsenal.GUNS[gun].name)
		button.text = title + (" ✓" if selected else "")


func _open_ammo() -> void:
	tree_exited.connect(_buy_ammo, CONNECT_ONE_SHOT)
	queue_free()


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		queue_free()
	elif event is InputEventScreenTouch or event is InputEventScreenDrag:
		_buttons.handle_touch(event)
	else:
		return
	get_viewport().set_input_as_handled()


func _exit_tree() -> void:
	get_tree().paused = false
	if is_instance_valid(_touch_hud):
		_touch_hud.visible = _touch_visible
		_touch_hud.set_process_input(_touch_input)
