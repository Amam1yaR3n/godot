extends SceneTree
## Export the enabled, transformed collision geometry, including modular hedge runs.

func _initialize() -> void:
	call_deferred("export_shapes")

func export_shapes() -> void:
	var scenery := load("res://world/main_island/StreetScenery.tscn").instantiate() as Node2D
	# Check the saved artwork before any @tool script can reconstruct missing
	# cells. A collision-only survey would accept a row with just its first leaf.
	var runs := 0
	for block in scenery.get_children():
		for hedge in block.get_children():
			if hedge.scene_file_path.ends_with("/GardenGate.tscn") and hedge.get_node("Art").frame != int(hedge.open):
				push_error("Saved gate pose disagrees with entrance at %s" % block.name)
				scenery.free()
				quit(1)
				return
			if not "run_modules" in hedge:
				continue
			if not packed_hedge_matches(hedge):
				push_error("Incomplete packed hedge at %s/%s" % [block.name, hedge.name])
				scenery.free()
				quit(1)
				return
			if hedge.run_modules > 1:
				runs += 1
	print("Checked saved boundary art in %d scenery blocks, including %d multi-piece rows." % [scenery.get_child_count(), runs])
	root.add_child(scenery)
	await physics_frame
	var records := []
	for block in scenery.get_children():
		for body in block.get_children():
			var family := String(body.scene_file_path.get_file().get_basename())
			var court_edge := body.has_meta("court_edge")
			if not (body.has_meta("yard") or court_edge):
				continue
			var lot: Variant = [body.get_meta("yard").x, body.get_meta("yard").y] if body.has_meta("yard") else null
			var footprint := []
			for child in body.get_children():
				var polygon := PackedVector2Array()
				if child is CollisionPolygon2D and not child.disabled:
					polygon = child.polygon
				elif child is CollisionShape2D and not child.disabled:
					var rect: Rect2 = child.shape.get_rect()
					polygon = PackedVector2Array([rect.position, Vector2(rect.end.x, rect.position.y),
						rect.end, Vector2(rect.position.x, rect.end.y)])
				if not polygon.is_empty():
					var vertices := []
					for point in child.global_transform * polygon:
						vertices.append([point.x, point.y])
					footprint.append(vertices)
			var frame := int(body.get("piece")) if "piece" in body else -1
			if "half_span" in body and body.half_span:
				frame = 10
			var length := int(body.get("run_modules")) if "run_modules" in body else 1
			var links := int(body.get("connected_ends")) if "connected_ends" in body else 0
			records.append([lot, str(block.name), family, footprint, [body.position.x,body.position.y], frame,length,links])
	var output := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	output.store_string(JSON.stringify(records))
	output.close()
	quit()


func packed_hedge_matches(hedge: Node2D) -> bool:
	var piece: int = hedge.get("piece")
	var length: int = hedge.get("run_modules")
	var ends: int = hedge.get("connected_ends")
	var vertical := piece == 1
	var step := Vector2i.DOWN if vertical else Vector2i.RIGHT
	var first := piece + 6 if length > 1 and not (ends & 1) else piece
	for name in ["Art", "Shade"]:
		var sprite := hedge.get_node(name) as Sprite2D
		var layer := hedge.get_node("Run" + name) as TileMapLayer
		# Both the original packed rows and editor-resaved batched shadows are valid.
		var head_in_layer: bool = name == "Shade" and not vertical and length > 1 and layer.get_cell_source_id(Vector2i.ZERO) == 0
		if (head_in_layer and sprite.visible) or sprite.frame != first or layer.get_used_cells().size() != length - 1 + int(head_in_layer):
			return false
		if "half_span" in hedge and hedge.half_span:
			var height := sprite.texture.get_height() / 2
			if not sprite.region_enabled or sprite.region_rect != Rect2(8,0,16,height) or sprite.offset.x != -8:
				return false
		if length == 1:
			continue
		if not layer.tile_set or not layer.tile_set.has_source(0):
			return false
		var atlas := layer.tile_set.get_source(0) as TileSetAtlasSource
		if atlas.texture != sprite.texture or layer.y_sort_enabled != vertical:
			return false
		var center := sprite.offset + Vector2(atlas.texture_region_size) * 0.5
		if layer.position + layer.map_to_local(Vector2i.ZERO) != center:
			return false
		for i in range(0 if head_in_layer else 1, length):
			var frame := piece + 8 if i == length - 1 and not (ends & 2) else piece
			if i == 0:
				frame = first
			var uv := Vector2i(frame, 0)
			if not atlas.has_tile(uv) or layer.get_cell_source_id(step*i) != 0 or layer.get_cell_atlas_coords(step*i) != uv:
				return false
			if layer.position + layer.map_to_local(step*i) != center + Vector2(step*i*Vector2i(32,20)):
				return false
	return true
