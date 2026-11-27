extends PointLight2D

@export_range(0.0, 4.0, 0.05) var peak_energy := 1.0
@export var emission: Sprite2D
@export var day_shadow: Sprite2D


func set_strength(strength: float) -> void:
	enabled = strength > 0.001
	energy = peak_energy * strength
	if emission:
		emission.visible = enabled
		emission.self_modulate.a = strength
