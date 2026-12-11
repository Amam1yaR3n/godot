extends SceneTree
## Called by build_chunks.py after project resources are imported.

const Windows := preload("res://buildings/lighting/window_lighting.gd")
const Venue := preload("res://street_props/nightlife/venue_light.gd")
var coverage := {}
var windows := Windows.new()


func _initialize() -> void:
	call_deferred("_measure")


func _measure() -> void:
	var args := OS.get_cmdline_user_args()
	var output := FileAccess.open(args[0], FileAccess.WRITE)
	if not output:
		quit(1)
		return
	for layout: String in args.slice(1):
		var scene: Node2D = load("res://world/main_island/%s.tscn" % layout).instantiate()
		root.add_child(scene)
		# Cable endpoints and other linked props finish their geometry deferred.
		await process_frame
		for child: Node2D in scene.get_children():
			if child.get_class() == "Node2D" and child.scene_file_path.is_empty():
				for item: Node2D in child.get_children():
					_record(layout + "/" + str(scene.get_path_to(item)), item)
			else:
				_record(layout + "/" + str(child.name), child)
		scene.free()
	output.store_string(JSON.stringify(coverage))
	output.close()
	windows.free()
	quit()


func _record(key: String, item: Node2D) -> void:
	if item.has_meta(&"road_point"):
		return
	# Add the same window and sign lights that the live building installer creates.
	for child in [item] + item.find_children("*", "Node2D", true, false):
		if child.scene_file_path.begins_with("res://buildings/"):
			windows.install(child)
	var bounds := Rect2(item.global_position, Vector2.ZERO)
	for child: Node2D in [item] + item.find_children("*", "Node2D", true, false):
		var rect := _local_bounds(child)
		if rect.has_area():
			bounds = bounds.merge(child.global_transform * rect)
		if child is PointLight2D and child.texture:
			bounds = bounds.merge(Venue.world_bounds(child))
		if child is StorefrontDoor:
			bounds = bounds.merge(Rect2(child.global_position, Vector2.ZERO).grow(child.reach))
	# Margin for breakable props in their knocked-over pose and edge sampling.
	bounds = bounds.grow(32)
	coverage[key] = [floori(bounds.position.x), floori(bounds.position.y),
			ceili(bounds.end.x), ceili(bounds.end.y)]


func _local_bounds(node: Node2D) -> Rect2:
	if node is Sprite2D and node.texture:
		return node.get_rect()
	if node is AnimatedSprite2D and node.sprite_frames:
		var size := Vector2.ZERO
		for animation in node.sprite_frames.get_animation_names():
			for i in node.sprite_frames.get_frame_count(animation):
				var frame: Texture2D = node.sprite_frames.get_frame_texture(animation, i)
				if frame:
					size = size.max(frame.get_size())
		return Rect2(node.offset - (size * 0.5 if node.centered else Vector2.ZERO), size)
	if node is CollisionShape2D and node.shape:
		return node.shape.get_rect()
	if node is CollisionPolygon2D or node is Polygon2D or node is LightOccluder2D or node is Line2D:
		var points := PackedVector2Array()
		if node is LightOccluder2D:
			if node.occluder:
				points = node.occluder.polygon
		elif node is Line2D:
			points = node.points
		else:
			points = node.polygon
		if not points.is_empty():
			var rect := Rect2(points[0], Vector2.ZERO)
			for point in points:
				rect = rect.expand(point)
			if node is Polygon2D:
				rect.position += node.offset
			return rect.grow(node.width if node is Line2D else 1.0)
	if node is TileMapLayer and node.tile_set:
		var rect := Rect2()
		for cell in node.get_used_cells():
			var atlas := node.tile_set.get_source(node.get_cell_source_id(cell)) as TileSetAtlasSource
			if atlas:
				var size := Vector2(atlas.get_tile_texture_region(node.get_cell_atlas_coords(cell)).size)
				var data: TileData = node.get_cell_tile_data(cell)
				var center: Vector2 = node.map_to_local(cell) - Vector2(data.texture_origin)
				if data.transpose != bool(node.get_cell_alternative_tile(cell) & TileSetAtlasSource.TRANSFORM_TRANSPOSE):
					size = Vector2(size.y, size.x)
				var tile := Rect2(center - size * 0.5, size)
				rect = rect.merge(tile) if rect.has_area() else tile
		return rect
	return Rect2()
