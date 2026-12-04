extends CanvasLayer

signal closed

const PhonePose := preload("res://characters/polo_man/phone_pose.gd")
const PhoneApps := preload("res://ui/phone/phone_apps.gd")
const OUTSIDE := -2
const HOME := -3
const DRAW_TIME := 0.42
const STOW_TIME := 0.34

@onready var shade: ColorRect = $Shade
@onready var handset: TextureRect = $Shade/Handset
@onready var clock: Label = $Shade/Handset/Clock

@onready var apps: PhoneApps = $Shade/Handset/Apps

var _pose: PhonePose
var _motion: Tween
var _lift := 0.0
var _closing := false
var _estate_touches: Dictionary[int, Vector2] = {}
var _pressed_targets: Dictionary[int, int] = {}


func _ready() -> void:
	set_process_input(false)
	shade.resized.connect(_layout)


func open(hour: float, rig: CharacterRig, facing: CharacterRig.Facing, riding: bool) -> void:
	if visible or get_tree().paused:
		return
	var minutes := floori(hour * 60.0) % 1440
	clock.text = "%02d:%02d" % [floori(minutes / 60.0), minutes % 60]
	get_tree().paused = true
	apps.reset()
	_pose = PhonePose.new(rig, facing, riding)
	_set_lift(0.0)
	show()
	_layout()
	set_process_input(true)
	_animate(false)


func _layout() -> void:
	if not visible:
		return
	var safe := Rect2(Vector2.ZERO, shade.size)
	if OS.has_feature("mobile"):
		var display_area := Rect2(DisplayServer.get_display_safe_area())
		var usable := safe.intersection(shade.get_screen_transform().affine_inverse() * display_area)
		if usable.has_area():
			safe = usable
	var fit := minf(1.0, minf((safe.size.y - 12.0) / handset.size.y, (safe.size.x - 24.0) / handset.size.x))
	handset.scale = Vector2.ONE * fit
	var extent := handset.size * fit
	handset.position = Vector2(safe.end.x - extent.x - 12.0, safe.get_center().y - extent.y * 0.5).round()


func _animate(closing: bool) -> void:
	if _motion:
		_motion.kill()
	_closing = closing
	_pressed_targets.clear()
	_estate_touches.clear()
	var target := 0.0 if closing else 1.0
	var duration := absf(target - _lift) * (STOW_TIME if closing else DRAW_TIME)
	_motion = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_motion.tween_method(_set_lift, _lift, target, duration)
	if closing:
		_motion.tween_callback(_finish_close)


func _set_lift(value: float) -> void:
	_lift = value
	_pose.set_lift(value)
	shade.modulate.a = smoothstep(0.60, 1.0, value)


func _finish_close() -> void:
	apps.reset()
	_pose.finish()
	_pose = null
	hide()
	set_process_input(false)
	_pressed_targets.clear()
	get_tree().paused = false
	closed.emit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		_pressed_targets.clear()
		_estate_touches.clear()


func _exit_tree() -> void:
	if _pose:
		if is_instance_valid(_pose.hand):
			_pose.finish()
		_pose = null
		get_tree().paused = false


func _input(event: InputEvent) -> void:
	get_viewport().set_input_as_handled()
	if event.is_action_pressed(&"toggle_phone"):
		_animate(not _closing)
	elif _closing:
		return
	elif event.is_action_pressed(&"ui_cancel"):
		if not apps.back():
			_animate(true)
	elif event is InputEventScreenTouch:
		_contact(event.index, handset.make_input_local(event).position, event.pressed, event.canceled)
	elif event is InputEventMouseButton and event.pressed and apps.estate.visible and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		apps.estate.step(-1 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_contact(-1, handset.make_input_local(event).position, event.pressed, event.canceled)

	elif event is InputEventMouseMotion:
		apps.select(apps.app_at(handset.make_input_local(event).position))
	elif event is InputEventScreenDrag:
		if _pressed_targets.get(event.index, -1) != _target(handset.make_input_local(event).position):
			_pressed_targets.erase(event.index)
	else:
		apps.navigate(event)


func _target(point: Vector2) -> int:
	if not Rect2(Vector2.ZERO, handset.size).has_point(point):
		return OUTSIDE
	if Rect2(34, 264, 82, 27).has_point(point):
		return HOME
	return apps.app_at(point)


func _contact(pointer: int, point: Vector2, pressed: bool, canceled: bool) -> void:
	var target := _target(point)
	if not pressed and _estate_touches.has(pointer):
		var drag := point - _estate_touches[pointer]
		_estate_touches.erase(pointer)
		if not canceled and apps.estate.visible and apps.estate.page == apps.estate.Page.LIST and maxf(absf(drag.x), absf(drag.y)) >= 16.0:
			var travel := drag.y if absf(drag.y) >= absf(drag.x) else drag.x
			apps.estate.step(-1 if travel > 0 else 1)
			_pressed_targets.erase(pointer)
			return
	if canceled:
		_pressed_targets.erase(pointer)
	elif pressed:
		_pressed_targets[pointer] = target
		if apps.estate.visible and apps.estate.page == apps.estate.Page.LIST and apps.estate.CARD.has_point(point):
			_estate_touches[pointer] = point
		if target >= 0:
			apps.select(target)
	elif _pressed_targets.has(pointer):
		var original := _pressed_targets[pointer]
		_pressed_targets.erase(pointer)
		if original != target:
			return
		if target == OUTSIDE or (target == HOME and not apps.back()):
			_animate(true)
		elif target >= 0:
			apps.open_app(target)
