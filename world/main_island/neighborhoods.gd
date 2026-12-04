@tool
extends Node2D


func _ready() -> void:
	for block in get_children():
		for building: Node2D in block.get_children():
			if building.has_meta(&"facade_paint"):
				apply_paint(building)


static func apply_paint(building: Node2D) -> void:
	var paint: ShaderMaterial = building.get_meta(&"facade_paint")
	var facade_path: String = building.get_meta(&"host_facade", building.scene_file_path)
	var directory := facade_path.get_base_dir() + "/"
	for item in building.find_children("*", "Sprite2D", true, false):
		var sprite := item as Sprite2D
		if sprite.texture and sprite.texture.resource_path.begins_with(directory) and not sprite.material:
			sprite.material = paint
