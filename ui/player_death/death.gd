extends CanvasLayer
signal covered
signal finished

func play(actor: CharacterRig) -> void:
	layer = 75
	process_mode = PROCESS_MODE_ALWAYS
	var filter := ColorRect.new()
	var effect := ShaderMaterial.new()
	effect.shader = preload("res://ui/player_death/death.gdshader")
	filter.material = effect
	add_child(filter)
	filter.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var title := Label.new()
	title.text = "倒下了"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size",32)
	title.add_theme_color_override("font_color",Color("#e5ad94"))
	title.add_theme_color_override("font_outline_color",Color("#663c37"))
	title.add_theme_constant_override("outline_size", 4)
	filter.add_child(title)
	title.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	title.modulate.a = 0
	var tree := get_tree()
	tree.paused = true
	var motion := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	motion.tween_method(func(v: float): effect.set_shader_parameter("strength",v),0.0,1.0,0.5)
	motion.parallel().tween_property(actor,"rotation",-0.96,0.42).set_trans(Tween.TRANS_SINE)
	motion.parallel().tween_property(title,"modulate:a",1.0,0.34).set_delay(0.24)
	motion.tween_interval(0.78)
	motion.tween_method(func(v: float): effect.set_shader_parameter("blackout",v),0.0,1.0,0.32)
	motion.parallel().tween_property(title,"modulate:a",0.0,0.28)
	motion.tween_callback(covered.emit)
	motion.tween_interval(0.16)
	motion.tween_method(func(v: float): effect.set_shader_parameter("strength",v); effect.set_shader_parameter("blackout",v),1.0,0.0,0.43)
	motion.tween_callback(func(): tree.paused=false;finished.emit();queue_free())
