extends Sprite2D

var _parts: Array[Sprite2D] = []


func _ready() -> void:
	var ancestor := get_parent()
	while ancestor:
		var lighting := ancestor.get_node_or_null(^"TerrainLighting")
		if lighting and lighting.has_signal(&"day_batches_changed"):
			for part_name: String in get_meta(&"day_parts"):
				_parts.append(get_parent().get_node(NodePath(part_name)))
			lighting.day_batches_changed.connect(_set_batched)
			_set_batched(lighting.day_batches_active)
			break
		ancestor = ancestor.get_parent()


func _set_batched(active: bool) -> void:
	visible = active
	for part in _parts:
		part.visible = not active
