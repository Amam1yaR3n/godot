@tool
extends StaticBody2D

const PORTS := ["EW", "NS", "NE", "ES", "SW", "WN", "E", "S", "W", "N"]

@export_enum("East-West", "North-South", "North-East", "East-South", "South-West", "West-North", "East end link", "South end link", "West end link", "North end link") var piece := 0:
	set(value):
		piece = value
		if is_node_ready():
			_apply()

# Adjacent modules share a continuous collider. The individual leaves still
# sort at their own depth when a long hedge runs north to south.
@export_range(1, 128) var run_modules := 1:
	set(value):
		run_modules = maxi(1, value)
		if is_node_ready():
			_apply()

# Linked ends meet neighboring modules, usually elbows. Unlinked ends use caps.
@export_flags("Start", "End") var connected_ends := 0:
	set(value):
		connected_ends = value
		if is_node_ready():
			_apply()

# A surveyed 48px gate sometimes leaves a half-bay in a horizontal course.
@export var half_span := false:
	set(value):
		half_span = value
		if is_node_ready():
			_apply()

@export var foot_half_size := Vector2i(7, 5):
	set(value):
		foot_half_size = value
		if is_node_ready():
			_apply()

static var run_tilesets: Dictionary[Texture2D, TileSet] = {}

@export var knee_high := false:
	set(value):
		knee_high = value
		if is_node_ready():
			_apply()


func _ready() -> void:
	_apply()


func _art_height() -> int:
	return 8 if knee_high else 15


func _apply() -> void:
	var ports: String = PORTS[piece]
	var half := half_span and piece == 0 and run_modules == 1
	for sprite: Sprite2D in [$Art, $Shade]:
		var cell_height := sprite.texture.get_height() / 2
		sprite.region_enabled = half
		sprite.hframes = 1 if half else 10
		sprite.vframes = 1 if half else 2
		if half:
			sprite.region_rect = Rect2(8, cell_height if knee_high else 0, 16, cell_height)
		sprite.frame = 0 if half else piece + (10 if knee_high else 0)
		sprite.offset.x = -8 if half else -16
	$Art.offset.y = -10 - _art_height()
	$Shade.visible = not (run_modules > 1 and piece == 0)
	_apply_footprint(ports, foot_half_size.x, foot_half_size.y)
	for foot: CollisionPolygon2D in [$Across, $Along]:
		var caster := foot.get_node_or_null("LightBarrier") as LightOccluder2D
		if caster:
			caster.occluder.polygon = foot.polygon


func _apply_footprint(ports: String, half_width: int, half_depth: int) -> void:
	# Two strips preserve the traversable inside corner at an elbow.
	var reach := 8 if half_span and piece == 0 and run_modules == 1 else 16
	var west := -reach if ports.contains("W") else -half_width
	var east := reach if ports.contains("E") else half_width
	var north := -10 if ports.contains("N") else -half_depth
	var south := 10 if ports.contains("S") else half_depth
	$Across.polygon = PackedVector2Array([Vector2(west,-half_depth), Vector2(east,-half_depth), Vector2(east,half_depth), Vector2(west,half_depth)])
	$Along.polygon = PackedVector2Array([Vector2(-half_width,north), Vector2(half_width,north), Vector2(half_width,south), Vector2(-half_width,south)])
	$Across.disabled = not (ports.contains("E") or ports.contains("W"))
	$Along.disabled = not (ports.contains("N") or ports.contains("S"))

	$Across.visible = not $Across.disabled
	$Along.visible = not $Along.disabled
	y_sort_enabled = run_modules > 1 and piece == 1
	if run_modules <= 1 or piece > 1:
		$RunArt.clear()
		$RunShade.clear()
		return
	var vertical := piece == 1
	var last := run_modules - 1
	var step := Vector2(0, 20) if vertical else Vector2(32, 0)
	var low := Vector2(-half_width, -half_depth)
	var high := step * last - low
	var half_step := step * 0.5
	if connected_ends & 1:
		low = low.min(-half_step)
	if connected_ends & 2:
		high = high.max(step * last + half_step)
	var rectangle := PackedVector2Array([low, Vector2(high.x, low.y), high, Vector2(low.x, high.y)])
	if vertical:
		$Along.polygon = rectangle
	else:
		$Across.polygon = rectangle
	var row := 10 if knee_high else 0
	_paint_run($Art, $RunArt, vertical, row, last)
	_paint_run($Shade, $RunShade, vertical, row, last, not vertical)


# A long run belongs to the packed scene even when the editor reloads an instance.
# TileMapLayer sorts vertical cells by their feet and uses one shared native atlas.
func _paint_run(sprite: Sprite2D, layer: TileMapLayer, vertical: bool, row: int, last: int, include_head := false) -> void:
	var texture := sprite.texture
	var cell_size := Vector2i(texture.get_size()) / Vector2i(sprite.hframes, sprite.vframes)
	if not run_tilesets.has(texture) and layer.tile_set and layer.tile_set.has_source(0):
		var packed := layer.tile_set.get_source(0) as TileSetAtlasSource
		if not texture is AtlasTexture and packed and packed.texture == texture and packed.texture_region_size == cell_size:
			run_tilesets[texture] = layer.tile_set
	if not run_tilesets.has(texture):
		var atlas := TileSetAtlasSource.new()
		atlas.texture_region_size = cell_size
		if texture is AtlasTexture:
			# TileMap submits source UVs directly. Resolve the imported sheet
			# inside the shared texture, keeping all authored tile coordinates.
			atlas.texture = texture.atlas
			atlas.margins = Vector2i(texture.region.position)
			atlas.use_texture_padding = false
		else:
			atlas.texture = texture
		var tiles := TileSet.new()
		tiles.tile_size = Vector2i(32, 20)
		tiles.add_source(atlas, 0)
		for y in range(sprite.vframes):
			for x in range(sprite.hframes):
				atlas.create_tile(Vector2i(x, y))
		run_tilesets[texture] = tiles
	if layer.tile_set != run_tilesets[texture]:
		layer.tile_set = run_tilesets[texture]
	var center_offset := sprite.offset + Vector2(cell_size) * 0.5
	layer.position = center_offset - Vector2(16, 10)
	layer.y_sort_enabled = vertical
	layer.y_sort_origin = -roundi(center_offset.y)
	var direction := Vector2i.DOWN if vertical else Vector2i.RIGHT
	# Keep the serialized cells when opening a shipped block. When resizing or
	# rotating a hedge in the inspector, remove cells outside its new extent.
	var start := 0 if include_head else 1
	var bounds := Rect2i(direction * start, direction * (last - start) + Vector2i.ONE)
	if not bounds.encloses(layer.get_used_rect()):
		layer.clear()
	for i in range(start, last + 1):
		var frame := piece
		if i == 0 and not (connected_ends & 1):
			frame = 6
		elif i == last and not (connected_ends & 2):
			frame = 9 if vertical else 8
		layer.set_cell(direction * i, 0, Vector2i(frame, row / 10))
	sprite.frame = row + (piece if connected_ends & 1 else (7 if vertical else 6))
