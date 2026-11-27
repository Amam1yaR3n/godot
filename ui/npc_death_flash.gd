extends ColorRect

var _fade: Tween


func flash() -> void:
	if _fade:
		_fade.kill()
	color.a = 0.14
	show()
	_fade = create_tween()
	_fade.tween_property(self, "color:a", 0.0, 0.18).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_fade.tween_callback(hide)
