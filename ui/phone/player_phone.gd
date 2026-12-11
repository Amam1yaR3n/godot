extends CanvasLayer

signal closed

const TouchID := preload("res://ui/touch/touch_id.gd")
const SafeArea := preload("res://ui/safe_area.gd")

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

@onready var scanner := $VehicleScan

var _pose: PhonePose
var _motion: Tween
var _lift := 0.0
var _closing := false
var _swipe_starts: Dictionary[int, Vector2] = {}
var _feedback_pointer := -2
var _pressed_targets: Dictionary[int, int] = {}


func _ready() -> void:
	set_process_input(false)
	shade.resized.connect(_layout)
	SafeArea.watch(self, _layout)
	apps.scan_requested.connect(_open_scan)
	apps.takeaway.paid.connect(_animate.bind(true))
	scanner.dismissed.connect(_leave_scan)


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


func _open_scan() -> void:
	if not visible or _closing or scanner.visible:
		return
	shade.hide()
	_clear_contacts()
	scanner.open(get_parent().get_node_or_null("SceneryChunks"))


func _leave_scan() -> void:
	scanner.close()
	shade.show()
	_layout()


func _layout() -> void:
	if not visible:
		return
	var safe := SafeArea.bounds_for(Rect2(Vector2.ZERO, shade.size), shade.get_screen_transform())
	var fit := minf(1.0, minf((safe.size.y - 12.0) / handset.size.y, (safe.size.x - 24.0) / handset.size.x))
	handset.scale = Vector2.ONE * fit
	var extent := handset.size * fit
	handset.position = Vector2(safe.end.x - extent.x - 12.0, safe.get_center().y - extent.y * 0.5).round()


func _animate(closing: bool) -> void:
	if _motion:
		_motion.kill()
	_closing = closing
	_clear_contacts()
	var target := 0.0 if closing else 1.0
	if DisplayServer.accessibility_should_reduce_animation():
		_set_lift(target)
		if closing:
			_finish_close()
		return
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
	_clear_contacts()
	get_tree().paused = false
	closed.emit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		_clear_contacts()


func _clear_contacts() -> void:
	_pressed_targets.clear()
	_swipe_starts.clear()
	_feedback_pointer = -2
	if is_instance_valid(apps):
		apps.clear_press()


func _clear_pointer(pointer: int) -> void:
	_pressed_targets.erase(pointer)
	if pointer == _feedback_pointer:
		_feedback_pointer = -2
		apps.clear_press()


func _exit_tree() -> void:
	if _pose:
		if is_instance_valid(_pose.hand):
			_pose.finish()
		_pose = null
		get_tree().paused = false


func _input(event: InputEvent) -> void:
	get_viewport().set_input_as_handled()
	if scanner.visible:
		if event.is_action_pressed(&"toggle_phone"):
			_leave_scan()
			_animate(true)
		else:
			scanner.handle_input(event)
		return
	if event.is_action_pressed(&"toggle_phone"):
		_animate(not _closing)
	elif _closing:
		return
	elif event.is_action_pressed(&"ui_cancel"):
		_clear_contacts()
		if not apps.back():
			_animate(true)
	elif shade.modulate.a < 0.5:
		return
	elif event is InputEventScreenTouch:
		_contact(TouchID.from_index(event.index), handset.make_input_local(event).position, event.pressed, event.canceled)
	elif event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		var direction := -1 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1
		if apps.estate_interactive():
			apps.estate.step(direction)
		elif apps.takeaway.visible and apps._page_interactive():
			apps.takeaway.step(direction)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_contact(-1, handset.make_input_local(event).position, event.pressed, event.canceled)
	elif event is InputEventMouseMotion:
		var point: Vector2 = handset.make_input_local(event).position
		_drag_pointer(-1, point)
		if apps.active < 0:
			apps.select(apps.app_at(point))
	elif event is InputEventScreenDrag:
		_drag_pointer(TouchID.from_index(event.index), handset.make_input_local(event).position)
	else:
		if event.is_pressed():
			_clear_contacts()
		apps.navigate(event)


func _drag_pointer(pointer: int, point: Vector2) -> void:
	if not _pressed_targets.has(pointer):
		return
	if _swipe_starts.has(pointer):
		var drag := point - _swipe_starts[pointer]
		if maxf(absf(drag.x), absf(drag.y)) >= 16.0:
			_clear_pointer(pointer)
			return
	if _pressed_targets[pointer] != _target(point):
		_clear_pointer(pointer)


func _target(point: Vector2) -> int:
	if not Rect2(Vector2.ZERO, handset.size).has_point(point):
		return OUTSIDE
	if Rect2(34, 264, 82, 27).has_point(point):
		return HOME
	return apps.app_at(point)


func _contact(pointer: int, point: Vector2, pressed: bool, canceled: bool) -> void:
	var target := _target(point)
	if not pressed and _swipe_starts.has(pointer):
		var drag := point - _swipe_starts[pointer]
		_swipe_starts.erase(pointer)
		if not canceled and maxf(absf(drag.x), absf(drag.y)) >= 16.0:
			var travel := drag.y if absf(drag.y) >= absf(drag.x) else drag.x
			if apps.estate_interactive() and apps.estate.page == apps.estate.Page.LIST:
				apps.estate.step(-1 if travel > 0 else 1)
			elif apps.takeaway.visible and apps._page_interactive() and absf(drag.y) >= absf(drag.x):
				apps.takeaway.step(-1 if drag.y > 0 else 1)
			_clear_pointer(pointer)
			return
	if canceled:
		_swipe_starts.erase(pointer)
		_clear_pointer(pointer)
	elif pressed:
		_clear_pointer(pointer)
		_pressed_targets[pointer] = target
		if (apps.estate_interactive() and apps.estate.page == apps.estate.Page.LIST and apps.estate.CARD.has_point(point)
				or apps.takeaway.visible and apps._page_interactive() and apps.takeaway.LIST.has_point(point)):
			_swipe_starts[pointer] = point
		if target >= 0:
			apps.select(target)
			apps.show_press(target, point)
			_feedback_pointer = pointer
		elif target == HOME:
			apps.press_home()
			_feedback_pointer = pointer
	elif _pressed_targets.has(pointer):
		var original := _pressed_targets[pointer]
		_clear_pointer(pointer)
		if original != target:
			return
		_clear_contacts()
		if target == OUTSIDE or (target == HOME and not apps.back()):
			_animate(true)
		elif target >= 0:
			apps.open_app(target)
