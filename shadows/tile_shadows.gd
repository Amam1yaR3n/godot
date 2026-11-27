@tool
extends TileMapLayer

const ATLAS := preload("res://shadows/sun_shadows.png")
const FRAME := Vector2i(128, 80)
const DIRECTIONS := [Vector2i.DOWN, Vector2i.UP, Vector2i.LEFT, Vector2i.RIGHT]

var shadows: Node2D


func _ready() -> void:
	shadows = Node2D.new()
	shadows.name = "SunShadows"
	shadows.z_index = -1
	add_child(shadows)
	shadows.draw.connect(_draw_shadows)
	changed.connect(shadows.queue_redraw)


func _update_cells(_coords: Array[Vector2i], _forced_cleanup: bool) -> void:
	if is_instance_valid(shadows):
		shadows.queue_redraw()


func _draw_shadows() -> void:
	if not enabled or not tile_set or not tile_set.has_custom_data_layer_by_name("shadow_frame"):
		return
	for cell in get_used_cells():
		var data := get_cell_tile_data(cell)
		if not data:
			continue
		var frame := int(data.get_custom_data("shadow_frame")) - 1
		if frame < 0:
			continue
		var direction: Vector2i = DIRECTIONS[frame % DIRECTIONS.size()]
		var transform_flags := get_cell_alternative_tile(cell)
		if transform_flags & TileSetAtlasSource.TRANSFORM_TRANSPOSE:
			direction = Vector2i(direction.y, direction.x)
		if transform_flags & TileSetAtlasSource.TRANSFORM_FLIP_H:
			direction.x *= -1
		if transform_flags & TileSetAtlasSource.TRANSFORM_FLIP_V:
			direction.y *= -1
		@warning_ignore("integer_division")
		var source := Vector2i(DIRECTIONS.find(direction), frame / DIRECTIONS.size()) * FRAME
		var top_left := map_to_local(cell) - Vector2(FRAME) * 0.5
		shadows.draw_texture_rect_region(ATLAS, Rect2(top_left, FRAME), Rect2(source, FRAME))
