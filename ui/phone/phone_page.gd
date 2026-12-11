extends Control
## A short wash over just the changed region of a manually drawn phone page.
## The content and its hit targets are in their final positions throughout.

var _wash: ColorRect
var _reveal: Tween


func press_rect(_action: int, _point: Vector2) -> Rect2:
	return Rect2()


func reveal_area(area: Rect2, tint: Color) -> void:
	if not is_visible_in_tree() or DisplayServer.accessibility_should_reduce_animation():
		return
	if not _wash:
		_wash = ColorRect.new()
		_wash.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(_wash)
		visibility_changed.connect(_clear_reveal)
	var opacity := 0.52
	if _reveal and _reveal.is_running():
		if _wash.get_rect() == area:
			opacity = minf(opacity, _wash.color.a)
		_reveal.kill()
	_wash.position = area.position
	_wash.size = area.size
	_wash.color = Color(tint, opacity)
	_wash.show()
	_reveal = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_reveal.tween_property(_wash, "color:a", 0.0, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_reveal.tween_callback(_wash.hide)


func _clear_reveal() -> void:
	if not is_visible_in_tree():
		if _reveal:
			_reveal.kill()
		_wash.hide()
