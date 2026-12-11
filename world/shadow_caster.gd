extends LightOccluder2D

signal geometry_changed


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSFORM_CHANGED:
		geometry_changed.emit()
