extends Sprite2D

## Keep the player or occupied vehicle legible when the follow camera goes under the roof.
func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_2d()
	if camera == null:
		return
	var at := to_local(camera.global_position)
	var covered := Rect2(-54, -55, 108, 66).has_point(at)
	self_modulate.a = move_toward(self_modulate.a, 0.32 if covered else 1.0, delta * 4.5)
