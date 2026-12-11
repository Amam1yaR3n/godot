extends PointLight2D

signal coverage_changed

@export_range(0.0, 4.0, 0.05) var peak_energy := 1.0
@export var emission: Sprite2D
@export var day_shadow: Sprite2D


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSFORM_CHANGED:
		coverage_changed.emit()


func set_strength(strength: float) -> void:
	enabled = strength > 0.001
	energy = peak_energy * strength
	if emission:
		emission.visible = enabled
		emission.self_modulate.a = strength


static func world_bounds(light: PointLight2D) -> Rect2:
	var extent := light.texture.get_size() * light.texture_scale
	return light.global_transform * Rect2(light.offset - extent * 0.5, extent)
