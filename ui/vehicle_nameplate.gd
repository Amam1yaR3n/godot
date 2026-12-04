extends CenterContainer

const VehicleNames := preload("res://vehicles/vehicle_names.gd")

var _fade: Tween


func present(vehicle: VehicleChassis, above_weapon := false) -> void:
	dismiss()
	offset_bottom = -50.0 if above_weapon else -12.0
	offset_top = offset_bottom - get_combined_minimum_size().y
	var key := vehicle.scene_file_path.get_file().get_basename()
	var identity: Array = VehicleNames.MODELS.get(key, ["海岛车厂", key.capitalize(), "载具"])
	$Panel/Lines/Brand.text = identity[0]
	$Panel/Lines/Model.text = "%s · %s" % [identity[1], identity[2]]
	modulate.a = 1.0
	show()
	_fade = create_tween()
	_fade.tween_interval(1.8)
	_fade.tween_property(self, "modulate:a", 0.0, 0.65).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_fade.tween_callback(hide)


func dismiss() -> void:
	if _fade:
		_fade.kill()
		_fade = null
	hide()
