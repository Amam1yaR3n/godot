extends Label

signal settled

var total := 0
var _displayed := 0
var _change := 0
var _readout: Label
var _gain_color: Color
var _motion: Tween


func bind(readout: Label, initial: int) -> void:
	_readout = readout
	_gain_color = get_theme_color("font_color")
	total = initial
	_set_displayed(initial)


func _set_displayed(value: int) -> void:
	_displayed = value
	_readout.text = "$%d" % value


func present(value: int, accumulate := false) -> void:
	var delta := value - total
	if delta == 0:
		return
	total = value
	var continuing := visible and signi(delta) == signi(_change)
	_change = _change + delta if continuing and accumulate else delta
	text = ("+$%d" if delta > 0 else "−$%d") % absi(_change)
	add_theme_color_override("font_color", _gain_color if delta > 0 else Color("#a5c99f"))
	add_theme_color_override("font_outline_color", _readout.get_theme_color("font_outline_color"))
	if _motion:
		_motion.kill()
	show()
	self_modulate.a = 1.0
	# The street stops processing inside shops, while both balances stay live.
	_motion = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS).set_ignore_time_scale(true)
	if DisplayServer.accessibility_should_reduce_animation():
		_set_displayed(total)
		offset_transform_position.y = 0
		_motion.tween_interval(1.0)
	else:
		if not continuing:
			offset_transform_position.y = 5.0 * signi(delta)
		_motion.tween_property(self, "offset_transform_position:y", 0.0, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_motion.parallel().tween_method(_set_displayed, _displayed, total, 0.36).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_motion.tween_interval(0.65)
	_motion.tween_property(self, "self_modulate:a", 0.0, 0.20)
	_motion.tween_callback(_finish)


func _finish() -> void:
	hide()
	settled.emit()
