extends Label


var _motion: Tween


func show_value(value: String, emphasize := true) -> void:
	if value == text:
		return
	var had_value := not text.is_empty()
	text = value
	if had_value and emphasize:
		settle_in()


func settle_in() -> void:
	if not is_visible_in_tree() or self_modulate.a == 0:
		return
	if _motion:
		_motion.kill()
	modulate.a = 0.7
	_motion = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_motion.tween_property(self, "modulate:a", 1.0, 0.16)
