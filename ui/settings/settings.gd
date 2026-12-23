extends ColorRect

signal opened

const TouchID := preload("res://ui/touch/touch_id.gd")
const InteractionPanel := preload("res://ui/interaction/interaction.gd")
const CONTROLS := [
	["移动 / 驾驶", "move_up", "move_left", "move_down", "move_right"],
	["奔跑 / 车辆加速", "sprint"],
	["互动 / 上下车", "interact_vehicle"],
	["操作车辆设备", "operate_vehicle"],
	["使用药品", "medicine_slot_1", "medicine_slot_2"],
	["丢弃物品", "discard_item"],
	["打开手机", "toggle_phone"],
	["打开地图", "toggle_map"],
	["查看车辆", "左键"],
	["瞄准", "按住右键"],
	["开火", "右键 + 左键"],
	["投掷手榴弹", "按住 / 松开右键"],
	["近战", "melee_attack"],
]
const WEAPONS := [
	["短武器", "equip_short_gun"], ["长武器", "equip_long_gun"],
	["手榴弹", "equip_grenade"], ["黏性炸弹", "equip_sticky"],
	["换弹", "reload_revolver"], ["子弹时间", "toggle_bullet_time"],
	["放置 / 引爆黏弹", "左键"],
]

@onready var gear: Button = $"../Minimap/SettingsButton"
@onready var gift: Button = $"../Minimap/InteractionButton"
@onready var interaction: InteractionPanel = %Interaction
@onready var volume: HSlider = %Volume
var save_path := "user://audio_settings.cfg"
var _finger := -1
var _touch_target: Control
var _dirty := false
var _low_resolution := false
var _standard_scale_mode: Window.ContentScaleMode


func _ready() -> void:
	interaction.notice_changed.connect(func(message: String):
		%InteractionNotice.text = message
		%InteractionNotice.visible = not message.is_empty()
	)
	gear.pressed.connect(_open.bind(gear))
	gift.pressed.connect(_open.bind(gift))
	var map := gear.get_parent()
	map.toggled.connect(func():
		gear.visible = not map.expanded
		gift.visible = not map.expanded
	)
	%Close.pressed.connect(_back)
	%Bindings.pressed.connect(_show_keys)
	%Bindings.visible = not (OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios")
		or "--touch-controls" in OS.get_cmdline_user_args())
	var config := ConfigFile.new()
	if config.load(save_path) == OK:
		var saved = config.get_value("audio", "effects", 100)
		if typeof(saved) in [TYPE_INT, TYPE_FLOAT]:
			volume.set_value_no_signal(clampf(saved, 0, 100))
	_standard_scale_mode = get_window().content_scale_mode
	if OS.has_feature("web"):
		%Resolution.visible = "--mobile-web-budget" in OS.get_cmdline_user_args()
		_low_resolution = JavaScriptBridge.get_interface("window").keyLentoLowResolution == true
	elif OS.has_feature("mobile"):
		%Resolution.show()
		_low_resolution = config.get_value("video", "low_resolution", false) == true
	_apply_resolution()
	%Resolution.pressed.connect(_toggle_resolution)
	_apply_volume(volume.value)
	volume.value_changed.connect(_change_volume)
	$SaveDelay.timeout.connect(_save)


func _apply_resolution() -> void:
	%Resolution.text = "渲染分辨率：低" if _low_resolution else "渲染分辨率：标准"
	if OS.has_feature("mobile") and not OS.has_feature("web"):
		get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT if _low_resolution else _standard_scale_mode


func _toggle_resolution() -> void:
	_low_resolution = not _low_resolution
	_apply_resolution()
	if OS.has_feature("web"):
		JavaScriptBridge.get_interface("window").keyLentoSetLowResolution(_low_resolution)
	else:
		_dirty = true
		_save()


func _apply_volume(value: float) -> void:
	AudioServer.set_bus_mute(0, value == 0)
	AudioServer.set_bus_volume_linear(0, value / 100.0)
	%Percent.text = "%d%%" % roundi(value)


func _change_volume(value: float) -> void:
	_apply_volume(value)
	_dirty = true
	$SaveDelay.start()
	if value > 0 and not $Preview.playing:
		$Preview.play()


func _save() -> void:
	if _dirty:
		var config := ConfigFile.new()
		if OS.has_feature("mobile") and not OS.has_feature("web"):
			config.set_value("video", "low_resolution", _low_resolution)
		config.set_value("audio", "effects", roundi(volume.value))
		if config.save(save_path) == OK:
			_dirty = false
		else:
			push_warning("无法保存音效音量")


func _open(entry: Button) -> void:
	entry.set_pressed_no_signal(false)
	if get_tree().paused or not entry.is_visible_in_tree():
		return
	opened.emit()
	get_tree().paused = true
	show()
	var social := entry == gift
	if OS.has_feature("web") and not social:
		_low_resolution = JavaScriptBridge.get_interface("window").keyLentoLowResolution == true
		_apply_resolution()
	%Title.text = "互动" if social else "设置"
	%Close.accessibility_name = "关闭互动" if social else "关闭设置"
	%Audio.visible = not social
	interaction.visible = social
	if social:
		for button: Button in [interaction.bmw, interaction.gatling, interaction.sign_in, interaction.profile]:
			if not button.disabled:
				button.grab_focus()
				break
	else:
		volume.grab_focus()


func _show_keys() -> void:
	if %Keys.get_child_count() == 0:
		_add_bindings(CONTROLS)
		_add_bindings(WEAPONS)
	%Title.text = "操作按键"
	%Close.text = "返回"
	%Close.accessibility_name = "返回设置"
	%Audio.hide()
	%Keys.show()
	%Close.grab_focus()


func _add_bindings(entries: Array) -> void:
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 1)
	%Keys.add_child(grid)
	for row: Array in entries:
		var keys := PackedStringArray()
		for action: String in row.slice(1):
			if not InputMap.has_action(action):
				keys.append(action)
				continue
			for event in InputMap.action_get_events(action):
				if event is InputEventKey:
					var code: Key = DisplayServer.keyboard_get_keycode_from_physical(event.physical_keycode) if event.physical_keycode else event.keycode
					keys.append(OS.get_keycode_string(code))
				elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_MIDDLE:
					keys.append("中键")
		var caption := Label.new()
		caption.text = row[0]
		grid.add_child(caption)
		var binding := Label.new()
		binding.text = " / ".join(keys)
		binding.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		binding.modulate = Color(0.78, 0.78, 0.78)
		grid.add_child(binding)


func _back() -> void:
	if _touch_target is Button:
		_touch_target.toggle_mode = false
	_touch_target = null
	_finger = -1
	if %Keys.visible:
		%Keys.hide()
		%Audio.show()
		%Title.text = "设置"
		%Close.text = "×"
		%Close.accessibility_name = "关闭设置"
		%Bindings.grab_focus()
	else:
		_save()
		$Preview.stop()
		hide()
		get_viewport().gui_release_focus()
		get_tree().paused = false


func _input(event: InputEvent) -> void:
	if not visible:
		if (event is InputEventScreenTouch or event is InputEventScreenDrag) and _entry_touch(event):
			get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("ui_cancel"):
		_back()
	elif event is InputEventScreenTouch or event is InputEventScreenDrag:
		# The game disables mouse emulation for its multi-touch driving controls.
		_forward_touch(event)
	else:
		return
	get_viewport().set_input_as_handled()


func _entry_touch(event: InputEvent) -> bool:
	var finger := TouchID.from_index(event.index)
	if _finger < 0 and event is InputEventScreenTouch and event.pressed and not event.canceled and not get_tree().paused:
		for entry: Button in [gear, gift]:
			if entry.is_visible_in_tree() and entry.get_global_rect().has_point(event.position):
				_touch_target = entry
				_finger = finger
				break
	if finger != _finger or not _touch_target:
		return false
	var entry := _touch_target as Button
	var over := entry.is_visible_in_tree() and not get_tree().paused and entry.get_global_rect().has_point(event.position)
	if event is InputEventScreenTouch and (not event.pressed or event.canceled):
		_finger = -1
		_touch_target = null
		entry.set_pressed_no_signal(false)
		if over and not event.canceled:
			_open(entry)
	else:
		entry.set_pressed_no_signal(over)
	return true


func _forward_touch(event: InputEvent) -> void:
	var finger := TouchID.from_index(event.index)
	if event is InputEventScreenTouch and event.pressed and not event.canceled and _finger < 0:
		for control: Control in [volume, %Close, %Resolution, %Bindings, interaction.profile, interaction.watch, interaction.bmw, interaction.gatling, interaction.sign_in]:
			if control is Button and control.disabled:
				continue
			if control.is_visible_in_tree() and control.get_global_rect().has_point(event.position):
				_finger = finger
				_touch_target = control
				if control is Button:
					control.toggle_mode = true
				control.grab_focus()
				break
	if finger != _finger or not _touch_target:
		return
	var released: bool = event is InputEventScreenTouch and (not event.pressed or event.canceled)
	var button := _touch_target as Button
	if button:
		button.set_pressed_no_signal(not released and button.get_global_rect().has_point(event.position))
	if _touch_target == volume and not (event is InputEventScreenTouch and event.canceled):
		var x: float = volume.make_input_local(event).position.x
		var margin := volume.get_theme_icon("grabber").get_width() * 0.5
		volume.ratio = clampf(inverse_lerp(margin, volume.size.x - margin, x), 0.0, 1.0)
	if released:
		_finger = -1
		_touch_target = null
		if button:
			button.toggle_mode = false
			if not button.disabled and not event.canceled and button.get_global_rect().has_point(event.position):
				button.pressed.emit()


func _exit_tree() -> void:
	_save()
	if visible:
		get_tree().paused = false
