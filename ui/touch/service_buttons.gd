extends BoxContainer

var buttons: Array[Button] = []
var _finger := -1
var _pressed_button: Button


# Touch-to-mouse emulation is off. Capture only a finger that began on a service button.
func handle_touch(event: InputEvent) -> bool:
	if event is InputEventScreenDrag:
		if event.index != _finger:
			return false
		if _pressed_button and not _pressed_button.get_global_rect().has_point(event.position):
			_pressed_button = null
		return true
	if event is not InputEventScreenTouch:
		return false
	if event.pressed:
		if _finger >= 0 or not is_visible_in_tree():
			return false
		for button: Button in buttons:
			if button.is_visible_in_tree() and button.get_global_rect().has_point(event.position):
				_finger = event.index
				_pressed_button = button
				return true
	elif event.index == _finger:
		var button := _pressed_button
		_cancel_press()
		if not event.canceled and button and button.is_visible_in_tree() and not button.disabled and button.get_global_rect().has_point(event.position):
			button.pressed.emit()
		return true
	return false


func _cancel_press() -> void:
	_finger = -1
	_pressed_button = null


func _notification(what: int) -> void:
	if what in [NOTIFICATION_VISIBILITY_CHANGED, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT]:
		_cancel_press()
