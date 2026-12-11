extends Label

const Models := preload("res://vehicles/vehicle_names.gd")
const Garages := preload("res://vehicles/garage_catalog.gd")
var motion: Tween


func present(vehicle: VehicleChassis, id: String) -> void:
	present_text("%s 已存入%s" % [Models.model_name(vehicle), Garages.properties[id].title])


func present_text(caption: String, top := 25.0) -> void:
	if visible and text == caption and motion and motion.is_running():
		return
	if motion:
		motion.kill()
	text = caption
	offset_top = top
	offset_bottom = top + 20.0
	var slide := not DisplayServer.accessibility_should_reduce_animation()
	if not visible:
		modulate.a = 0
		offset_transform_position.y = -8 if slide else 0
	show()
	motion = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	motion.tween_property(self, "modulate:a", 1.0, 0.18)
	motion.parallel().tween_property(self, "offset_transform_position:y", 0.0, 0.18)
	motion.tween_interval(2.2)
	motion.tween_property(self, "modulate:a", 0.0, 0.20)
	if slide:
		motion.parallel().tween_property(self, "offset_transform_position:y", -8.0, 0.20)
	motion.tween_callback(hide)
