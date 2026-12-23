extends RefCounted

# One 512² RGBA color target per 256 world units. The native road markings
# retain two samples per world pixel even as the driving camera changes zoom.
const BeachTide := preload("res://world/main_island/beach_tide.gd")
const CELL := 256
const DENSITY := 2
const LIMIT := 24
const FILLS_PER_FRAME := 2

class Page:
	var view: RID
	var lit_item: RID
	var extra_passes: Array[RID] = []
	var active_passes := 0
	var submitted := -1
	var tidal := false

var additional_light := ShaderMaterial.new()
var lit_pages: Node2D
var target: SubViewport
var source: CanvasLayer
var pages: Dictionary[Vector2i, Page] = {}
var spare: Array[Page] = []
var showing := false
var _settled_region := Rect2i()
var _has_tidal_page := false
var _pass_cells: Array[Rect2i] = []
var _passes_dirty := true
var next_tide_update := 0
var known_bounds: Dictionary[CanvasItem, Rect2] = {}


func _page() -> Page:
	if not spare.is_empty():
		return spare.pop_back()
	var page := Page.new()
	# These render targets only rasterize an existing canvas. They need no
	# SceneTree, physics space, navigation map or input processing of their own.
	page.view = RenderingServer.viewport_create()
	RenderingServer.viewport_set_size(page.view, CELL * DENSITY, CELL * DENSITY)
	RenderingServer.viewport_set_disable_3d(page.view, true)
	RenderingServer.viewport_set_parent_viewport(page.view, target.get_viewport_rid())
	RenderingServer.viewport_set_default_canvas_item_texture_filter(page.view, RenderingServer.CANVAS_ITEM_TEXTURE_FILTER_NEAREST)
	RenderingServer.viewport_set_update_mode(page.view, RenderingServer.VIEWPORT_UPDATE_DISABLED)
	RenderingServer.viewport_attach_canvas(page.view, source.get_canvas())
	RenderingServer.viewport_set_active(page.view, true)
	page.lit_item = RenderingServer.canvas_item_create()
	# A reused page jumps between unrelated world cells in frame_pre_draw.
	# Interpolating that jump draws the new road texture over intervening cells.
	RenderingServer.canvas_item_set_interpolated(page.lit_item, false)
	RenderingServer.canvas_item_set_parent(page.lit_item, lit_pages.get_canvas_item())
	RenderingServer.canvas_item_set_light_mask(page.lit_item, lit_pages.light_mask)
	RenderingServer.canvas_item_set_default_texture_filter(page.lit_item, RenderingServer.CANVAS_ITEM_TEXTURE_FILTER_NEAREST)
	RenderingServer.canvas_item_add_texture_rect(page.lit_item, Rect2(0, 0, CELL, CELL), RenderingServer.viewport_get_texture(page.view))
	return page


func update_light_passes(areas: Array[Rect2]) -> void:
	var coverage: Array[Rect2i] = []
	for i in range(1, areas.size()):
		var start := Vector2i((areas[i].position / CELL).floor())
		var end := Vector2i((areas[i].end / CELL).ceil())
		coverage.append(Rect2i(start, end - start))
	if not _passes_dirty and coverage == _pass_cells:
		return
	_passes_dirty = false
	_pass_cells = coverage
	for key in pages:
		var page := pages[key]
		var mask := 0
		for i in range(1, areas.size()):
			if not coverage[i - 1].has_point(key):
				continue
			mask |= 1 << i
			while page.extra_passes.size() < i:
				var pass_index := page.extra_passes.size() + 1
				var item := RenderingServer.canvas_item_create()
				RenderingServer.canvas_item_set_parent(item, page.lit_item)
				RenderingServer.canvas_item_set_light_mask(item, lit_pages.light_mask << pass_index)
				RenderingServer.canvas_item_set_material(item, additional_light.get_rid())
				RenderingServer.canvas_item_set_default_texture_filter(item, RenderingServer.CANVAS_ITEM_TEXTURE_FILTER_NEAREST)
				RenderingServer.canvas_item_add_texture_rect(item, Rect2(0, 0, CELL, CELL), RenderingServer.viewport_get_texture(page.view))
				RenderingServer.canvas_item_set_visible(item, false)
				page.extra_passes.append(item)
		if mask != page.active_passes:
			for i in page.extra_passes.size():
				RenderingServer.canvas_item_set_visible(page.extra_passes[i], bool(mask & (2 << i)))
			page.active_passes = mask


func reset() -> void:
	_settled_region = Rect2i()
	_has_tidal_page = false
	showing = false
	_passes_dirty = true
	_pass_cells.clear()
	for p in pages.values():
		spare.append(p)
	pages.clear()
	for p in spare:
		RenderingServer.viewport_remove_canvas(p.view, source.get_canvas())
		for item in p.extra_passes:
			RenderingServer.free_rid(item)
		RenderingServer.free_rid(p.lit_item)
		RenderingServer.free_rid(p.view)
	spare.clear()
	known_bounds.clear()


func _cells(area: Rect2) -> Rect2i:
	var start := Vector2i((area.position / CELL).floor())
	var end := Vector2i((area.end / CELL).ceil())
	return Rect2i(start, end - start)


func update(area: Rect2, visible: Rect2, tides: Array[BeachTide], now: int, tide_interval: int) -> bool:
	var region := _cells(area)
	var required := Rect2i()
	# A prefetch strip can exceed the memory budget while the entire screen fits.
	if region.get_area() > LIMIT:
		required = _cells(visible)
		region = required
	if region == _settled_region and (not _has_tidal_page or now < next_tide_update):
		return false
	if region.get_area() > LIMIT:
		reset()
		return false
	if not required.has_area():
		required = _cells(visible)
	for key in pages.keys():
		if not region.has_point(key):
			var old := pages[key]
			RenderingServer.canvas_item_set_visible(old.lit_item, false)
			spare.append(old)
			pages.erase(key)
	var frame := Engine.get_frames_drawn()
	var fills := 0
	var complete := true
	var visible_ready := true
	var refresh_tide := now >= next_tide_update
	var tidal_draw := false
	var tidal := false
	for y in range(region.position.y, region.end.y):
		for x in range(region.position.x, region.end.x):
			var key := Vector2i(x, y)
			if not pages.has(key):
				if fills == FILLS_PER_FRAME:
					complete = false
					visible_ready = visible_ready and not required.has_point(key)
					continue
				var page := _page()
				_passes_dirty = true
				page.submitted = -1
				var pose := Transform2D(0.0, Vector2(key * CELL))
				RenderingServer.canvas_item_set_transform(page.lit_item, pose)
				RenderingServer.canvas_item_set_visible(page.lit_item, true)
				pages[key] = page
			var page := pages[key]
			if page.submitted < 0 and fills < FILLS_PER_FRAME:
				page.tidal = false
				for tide in tides:
					if tide.is_visible_in_tree() and tide.intersects_view(Rect2(Vector2(key * CELL), Vector2.ONE * CELL)):
						page.tidal = true
						break
				var origin := Vector2(key * CELL)
				var camera := Transform2D.IDENTITY.translated(-origin).scaled(Vector2.ONE * DENSITY)
				RenderingServer.viewport_set_canvas_transform(page.view, source.get_canvas(), camera)
				RenderingServer.viewport_set_update_mode(page.view, RenderingServer.VIEWPORT_UPDATE_ONCE)
				page.submitted = frame
				fills += 1
			elif page.submitted >= 0 and page.tidal and refresh_tide:
				RenderingServer.viewport_set_update_mode(page.view, RenderingServer.VIEWPORT_UPDATE_ONCE)
				tidal_draw = true
			tidal = tidal or page.tidal
			if page.submitted < 0 or page.submitted == frame:
				complete = false
				visible_ready = visible_ready and not required.has_point(key)
	showing = visible_ready
	_settled_region = region if complete else Rect2i()
	_has_tidal_page = tidal
	if tidal_draw:
		next_tide_update = now + tide_interval
	return visible_ready and tidal_draw


func _invalidate(area: Rect2) -> void:
	for cell in pages:
		if not area.has_area() or area.intersects(Rect2(Vector2(cell * CELL), Vector2.ONE * CELL), true):
			pages[cell].submitted = -1
			_settled_region = Rect2i()


func changed(item: CanvasItem, sampled: Rect2, removed := false, added := false) -> bool:
	var bounds := Rect2()
	if item is Sprite2D:
		bounds = item.get_rect()
	elif item is Polygon2D or item is Line2D:
		var points: PackedVector2Array = item.polygon if item is Polygon2D else item.points
		if not points.is_empty():
			bounds = Rect2(points[0], Vector2.ZERO)
			for pt in points:
				bounds = bounds.expand(pt)
			if item is Line2D:
				bounds = bounds.grow(item.width * 2.0)
			else:
				bounds.position += item.offset
	elif item is TileMapLayer and item.tile_set:
		var used: Rect2i = item.get_used_rect()
		if used.has_area():
			var begin: Vector2 = item.map_to_local(used.position)
			var finish: Vector2 = item.map_to_local(used.end)
			bounds = Rect2(begin, finish - begin).abs().grow(128)
	if bounds.has_area() and item is Node2D:
		bounds = item.global_transform * bounds
	var affects_view := not bounds.has_area() or sampled.intersects(bounds, true)
	if known_bounds.has(item):
		var old := known_bounds[item]
		affects_view = affects_view or not old.has_area() or sampled.intersects(old, true)
		if old != bounds:
			_invalidate(old)
	elif not added and not removed:
		# A pre-existing item can move before its previous bounds were recorded.
		_invalidate(Rect2())
		affects_view = true
	_invalidate(bounds)
	if removed:
		known_bounds.erase(item)
	else:
		known_bounds[item] = bounds
	return affects_view
