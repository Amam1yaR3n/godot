extends Node2D

signal day_batches_changed(active: bool)

var day_batches_active := false

# Godot selects up to 15 positional lights for each 2D draw. Accumulate
# bounded batches over the same full-resolution terrain color buffer.
const AppearanceBudget := preload("res://world/main_island/appearance_budget.gd")
const VenueLight := preload("res://street_props/nightlife/venue_light.gd")
const BeachTide := preload("res://world/main_island/beach_tide.gd")
const FixedShadows := preload("res://world/main_island/fixed_lamp_shadows.gd")
const RollerDoor := preload("res://buildings/auto_repair/roller_door.gd")
const FixedWall := preload("res://world/fixed_wall_caster.gd")
const StreetEvening := preload("res://street_props/nightlife/street_evening.gd")
const MAX_NIGHT_SHADOWS := 8
const KEEP_DISTANCE := 56.0
const LIGHTS_PER_PASS := 15
const FIRST_PASS_BIT := 4 # Bits 0–3 are the authored receiver and occluder masks.
const ART_LAYERS := [&"Ground", &"RoadPaint", &"FrontagePaving", &"StreetSurfaces", &"CommercialPaving"]

var driven_vehicle: VehicleChassis
var _beams := preload("res://world/main_island/headlight_casters.gd").new()
var _fixed: FixedShadows
var _shop_lamps: Dictionary[PointLight2D, bool] = {}
var _actors: Dictionary[Node2D, bool] = {}
var _activity: Dictionary[Node2D, Vector2] = {}
var _activity_at := 0
@onready var _evening := get_parent().get_node_or_null("StreetEvening") as StreetEvening
# Membership preserves the authored shadow setting across streaming and daybreak.
var _shadow_sources: Dictionary[PointLight2D, bool] = {}
var _casting: Dictionary[PointLight2D, bool] = {}
var _night_budget := false
var _shadow_limit := MAX_NIGHT_SHADOWS
var _slow_seconds := 0
var _stable_seconds := 0
var _upgrade_delay := 12
var _probe_seconds := 0
var _measure_after_ms := 0
var _resolution_downgraded := false

var _mobile_rendering := OS.has_feature("web") and "--mobile-web-budget" in OS.get_cmdline_user_args()
# Reuse the unlit ground as the camera moves inside this logical-pixel margin.
# Time-varying ground detail refreshes at least every 80 ms. Lighting still runs each frame.
const TERRAIN_MARGIN := Vector2(24.0, 24.0)
const TERRAIN_REFRESH_MS := 80
var _road_pages := preload("res://world/main_island/road_surface_cache.gd").new()
var _terrain_target: SubViewport
var _terrain_layer: CanvasLayer
var _terrain_camera := Transform2D.IDENTITY
var _terrain_refresh_at := 0
var _terrain_dirty := true
var _sampled_ground := Rect2()
var _coastal_view := false
var _tides: Array[BeachTide] = []

var _surfaces := Node2D.new()
var _passes: Array[RID] = []
var _ground_tiles: Array[RID] = []
var _ambient := ShaderMaterial.new()
var _add := ShaderMaterial.new()
var _emission := Node2D.new()
const LIGHT_CELL_SIZE := 512.0
var _light_bounds: Dictionary[PointLight2D, Rect2] = {}
var _light_cells: Dictionary[Vector2i, Dictionary] = {}
var _unindexed_lights: Dictionary[PointLight2D, bool] = {}
var _light_order: Dictionary[PointLight2D, int] = {}
var _next_light_order := 0
var _view_cells := Rect2i()
var _pass_areas: Array[Rect2] = []
var _street_lamps: Array[PointLight2D] = []
var _light_guard := Rect2()
var _light_refresh_at := 0
var _light_vehicle: VehicleChassis
var _beam_tick := -1
var _candidates_dirty := true
var _candidate_lights: Array[PointLight2D] = []
var _sources: Dictionary[PointLight2D, int] = {}


func prepare(city: Node2D) -> void:
	var terrain := CanvasLayer.new()
	terrain.name = "Terrain"
	terrain.layer = -1
	terrain.follow_viewport_enabled = true
	terrain.set_meta(&"emission_layer", _emission)
	if _mobile_rendering:
		_terrain_target = SubViewport.new()
		_terrain_target.disable_3d = true
		_terrain_target.gui_disable_input = true
		_terrain_target.world_2d = World2D.new()
		_terrain_target.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
		add_child(_terrain_target)
		_terrain_layer = terrain
		_road_pages.additional_light.shader = preload("res://world/main_island/road_page_light_add.gdshader")
		_road_pages.lit_pages = Node2D.new()
		_road_pages.lit_pages.light_mask = 1 << FIRST_PASS_BIT
		_road_pages.lit_pages.hide()
		_surfaces.add_child(_road_pages.lit_pages)
		_road_pages.target = _terrain_target
		_road_pages.source = terrain
		terrain.custom_viewport = _terrain_target
	city.add_child(terrain)
	for art in city.get_children():
		if art.name in ART_LAYERS or art is TileMapLayer or art is Polygon2D or art is Sprite2D:
			art.owner = null
			art.reparent(terrain, false)
			if art.texture_filter == CanvasItem.TEXTURE_FILTER_PARENT_NODE:
				art.texture_filter = city.texture_filter


func _ready() -> void:
	add_child(_surfaces)
	if _mobile_rendering:
		_shadow_limit = 2 if AppearanceBudget.limited else 4
		_fixed = FixedShadows.new()
		_fixed.prepare(self)
		_beams.prepare(self)
		_ambient.shader = preload("res://world/main_island/mobile_terrain_albedo.gdshader")
		_add.shader = preload("res://world/main_island/mobile_terrain_light_add.gdshader")
		_ambient.set_shader_parameter("terrain", _terrain_target.get_texture())
		_add.set_shader_parameter("terrain", _terrain_target.get_texture())
	else:
		var copy := BackBufferCopy.new()
		copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
		copy.z_index = RenderingServer.CANVAS_ITEM_Z_MIN
		add_child(copy)
		_ambient.shader = preload("res://world/main_island/terrain_albedo.gdshader")
		_add.shader = preload("res://world/main_island/terrain_light_add.gdshader")
	_create_pass(_ambient)
	add_child(_emission)
	if _terrain_layer:
		for item in _terrain_layer.find_children("*", "CanvasItem", true, false):
			_watch_ground(item)
	get_tree().node_added.connect(_register_light)
	get_tree().node_removed.connect(_remove_light)
	if _fixed:
		for item in get_parent().find_children("*", "LightOccluder2D", true, false):
			if item is LightOccluder2D and item.get_canvas() == get_canvas():
				_fixed.register(item)
				_beams.register(item)
		for item in get_parent().find_children("*", "CharacterBody2D", true, false):
			_actors[item as Node2D] = true
		for body in get_parent().find_children("*", "StaticBody2D", true, false):
			if body is RollerDoor:
				_actors[body as Node2D] = true
		for door in get_tree().get_nodes_in_group(&"storefront_doors"):
			if get_parent().is_ancestor_of(door):
				_actors[door as Node2D] = true
	for light in get_parent().find_children("*", "PointLight2D", true, false):
		_register_light(light)
	if _terrain_target and _evening:
		_evening.set_managed_lamp_coverage(true)
	RenderingServer.frame_pre_draw.connect(_update_lights)
	if _mobile_rendering and OS.has_feature("web"):
		var timer := Timer.new()
		timer.wait_time = 1.0
		timer.ignore_time_scale = true
		add_child(timer)
		get_window().focus_entered.connect(_warm_up_mobile_sampling)
		_warm_up_mobile_sampling()
		timer.timeout.connect(_check_mobile_budget)
		timer.start()


func _reset_mobile_samples() -> void:
	_slow_seconds = 0
	_stable_seconds = 0
	_probe_seconds = 0


func _warm_up_mobile_sampling() -> void:
	_reset_mobile_samples()
	# Exclude loading and the first FPS readings after a suspended tab resumes.
	_measure_after_ms = Time.get_ticks_msec() + 3000


func _check_mobile_budget() -> void:
	if not get_window().has_focus() or Time.get_ticks_msec() < _measure_after_ms:
		_reset_mobile_samples()
		return
	_adjust_shadow_budget(Engine.get_frames_per_second())


func _adjust_shadow_budget(fps: float) -> void:
	_slow_seconds = _slow_seconds + 1 if fps < 57 else 0
	_stable_seconds = _stable_seconds + 1 if fps >= 59 else 0
	if _probe_seconds > 0:
		_probe_seconds -= 1
		if _probe_seconds == 0 and _stable_seconds >= 8:
			_upgrade_delay = 12
	if _slow_seconds >= 3:
		# If the higher tier immediately struggled, wait longer before retrying it.
		if _probe_seconds > 0:
			_upgrade_delay = mini(_upgrade_delay * 2, 60)
		_reset_mobile_samples()
		if _night_budget and _shadow_limit > 2:
			_shadow_limit = 2
		else:
			_request_low_resolution()
	elif _stable_seconds >= _upgrade_delay:
		_stable_seconds = 0
		if _night_budget and _shadow_limit < 4 and not AppearanceBudget.limited:
			_shadow_limit = 4
			_probe_seconds = 8
		else:
			_upgrade_delay = 12


func _request_low_resolution() -> void:
	if _resolution_downgraded or not OS.has_feature("web"):
		return
	var window := JavaScriptBridge.get_interface("window")
	if window != null and window.keyLentoLowResolution == true:
		_resolution_downgraded = true
		return
	if window != null:
		window.keyLentoSetLowResolution(true)
		_resolution_downgraded = true


func _exit_tree() -> void:
	if _terrain_target and is_instance_valid(_evening):
		_evening.set_managed_lamp_coverage(false)
	if not _road_pages.pages.is_empty():
		_road_pages.reset()
	if RenderingServer.frame_pre_draw.is_connected(_update_lights):
		RenderingServer.frame_pre_draw.disconnect(_update_lights)
	get_tree().node_added.disconnect(_register_light)
	get_tree().node_removed.disconnect(_remove_light)
	for light in _sources.keys():
		_remove_light(light)
	if _fixed:
		for caster in _beams.entries.keys():
			_beams.unregister(caster)
		for wall in _fixed.walls.keys():
			_fixed.unregister(wall)
		for wall in _fixed.moving_walls.keys():
			_fixed.unregister(wall)
	for tile in _ground_tiles:
		RenderingServer.free_rid(tile)
	_ground_tiles.clear()
	for item in _passes:
		RenderingServer.free_rid(item)
	_passes.clear()


func _invalidate_ground(item: CanvasItem, removed := false, added := false) -> void:
	if _road_pages.changed(item, _sampled_ground, removed, added):
		_terrain_dirty = true


func _watch_ground(item: CanvasItem) -> void:
	var invalidate := _invalidate_ground.bind(item)
	if not item.draw.is_connected(invalidate):
		item.draw.connect(invalidate)
		item.visibility_changed.connect(invalidate)
		item.item_rect_changed.connect(invalidate)
		if item is TileMapLayer:
			item.changed.connect(invalidate)
		if item is BeachTide:
			_tides.append(item)


func _register_light(node: Node) -> void:
	if _fixed:
		if node is LightOccluder2D and get_parent().is_ancestor_of(node) and node.get_canvas() == get_canvas():
			_fixed.register(node)
			_beams.register(node)
		elif node is CharacterBody2D or node is StorefrontDoor or node is RollerDoor:
			if get_parent().is_ancestor_of(node):
				_actors[node as Node2D] = true
	if _terrain_layer and node is CanvasItem and _terrain_layer.is_ancestor_of(node):
		_watch_ground(node)
		_invalidate_ground(node, false, true)
	var light := node as PointLight2D
	if light and not _sources.has(light) and get_parent().is_ancestor_of(light):
		_sources[light] = 0
		_light_refresh_at = 0
		_light_order[light] = _next_light_order
		_next_light_order += 1
		if light is VenueLight:
			var refresh := _refresh_light_bounds.bind(light)
			light.set_notify_transform(true)
			light.coverage_changed.connect(refresh)
			light.item_rect_changed.connect(refresh)
			_refresh_light_bounds(light)
		else:
			_unindexed_lights[light] = true
			_candidates_dirty = true
		if light.shadow_enabled:
			if _fixed and light.shadow_item_cull_mask & 4:
				light.shadow_item_cull_mask |= FixedShadows.ORIGINAL_WALL | FixedShadows.MOVING_WALL
				if light is VenueLight:
					var parent := light.get_parent()
					while parent and parent != get_parent():
						if parent.scene_file_path.begins_with("res://buildings/"):
							_shop_lamps[light] = true
							break
						parent = parent.get_parent()
			_shadow_sources[light] = true
			if _night_budget:
				light.shadow_enabled = false


func _remove_light(node: Node) -> void:
	if _fixed:
		if node is LightOccluder2D:
			_beams.unregister(node)
			_fixed.unregister(node)
		elif node is CharacterBody2D or node is StorefrontDoor or node is RollerDoor:
			_actors.erase(node)
			_activity.erase(node)
	if _terrain_layer and node is CanvasItem and node.draw.is_connected(_invalidate_ground.bind(node)):
		node.draw.disconnect(_invalidate_ground.bind(node))
		node.visibility_changed.disconnect(_invalidate_ground.bind(node))
		node.item_rect_changed.disconnect(_invalidate_ground.bind(node))
		if node is TileMapLayer:
			node.changed.disconnect(_invalidate_ground.bind(node))
		if node is BeachTide:
			_tides.erase(node)
		_invalidate_ground(node, true)
	var light := node as PointLight2D
	if light and _sources.has(light):
		if _fixed:
			_beams.release(light)
			_fixed.release(light)
			light.shadow_item_cull_mask &= ~(FixedShadows.ORIGINAL_WALL | FixedShadows.MOVING_WALL)
			_shop_lamps.erase(light)
		_set_pass(light, _sources[light], 0)
		_sources.erase(light)
		_light_order.erase(light)
		if _light_bounds.has(light):
			_unindex_light(light, _cells_for(_light_bounds[light]))
			_light_bounds.erase(light)
			var refresh := _refresh_light_bounds.bind(light)
			(light as VenueLight).coverage_changed.disconnect(refresh)
			light.item_rect_changed.disconnect(refresh)
		elif _unindexed_lights.erase(light):
			_candidates_dirty = true
		_candidate_lights.erase(light)
		_street_lamps.erase(light)
		_light_refresh_at = 0
		_casting.erase(light)
		if _shadow_sources.erase(light):
			light.shadow_enabled = true


func _cells_for(bounds: Rect2) -> Rect2i:
	if not bounds.has_area():
		return Rect2i()
	var first := Vector2i((bounds.position / LIGHT_CELL_SIZE).floor())
	return Rect2i(first, Vector2i((bounds.end / LIGHT_CELL_SIZE).ceil()) - first)


func _unindex_light(light: PointLight2D, cells: Rect2i) -> void:
	for y in range(cells.position.y, cells.end.y):
		for x in range(cells.position.x, cells.end.x):
			var key := Vector2i(x, y)
			var bucket := _light_cells[key]
			bucket.erase(light)
			if bucket.is_empty():
				_light_cells.erase(key)
	if cells.intersects(_view_cells):
		_candidates_dirty = true


func _refresh_light_bounds(light: PointLight2D) -> void:
	var bounds := VenueLight.world_bounds(light) if light.texture else Rect2()
	var old: Rect2 = _light_bounds.get(light, Rect2())
	_light_bounds[light] = bounds
	var previous := _cells_for(old)
	var cells := _cells_for(bounds)
	if cells == previous:
		return
	_unindex_light(light, previous)
	for y in range(cells.position.y, cells.end.y):
		for x in range(cells.position.x, cells.end.x):
			var key := Vector2i(x, y)
			if not _light_cells.has(key):
				_light_cells[key] = {}
			_light_cells[key][light] = true
	if cells.intersects(_view_cells):
		_candidates_dirty = true


func _lights_in_view(view: Rect2) -> Array[PointLight2D]:
	var cells := _cells_for(view)
	if not _candidates_dirty and cells == _view_cells:
		return _candidate_lights
	_view_cells = cells
	_candidates_dirty = false
	var nearby := _unindexed_lights.duplicate()
	for y in range(cells.position.y, cells.end.y):
		for x in range(cells.position.x, cells.end.x):
			var key := Vector2i(x, y)
			if _light_cells.has(key):
				nearby.merge(_light_cells[key])
	for light in _candidate_lights:
		if not nearby.has(light) and _sources[light] != 0:
			_set_pass(light, _sources[light], 0)
			_sources[light] = 0
	_candidate_lights.assign(nearby.keys())
	# Maintain the draw and shadow tie order when a lamp straddles several cells.
	_candidate_lights.sort_custom(func(a: PointLight2D, b: PointLight2D) -> bool:
		return _light_order[a] < _light_order[b])
	return _candidate_lights


func _visible_area(light: PointLight2D, view: Rect2) -> Rect2:
	if not light.enabled or not light.is_visible_in_tree() or not light.texture:
		return Rect2()
	if light.get_canvas() != get_canvas() or light.range_layer_min > 0 or light.range_layer_max < 0:
		return Rect2()
	if _light_bounds.has(light):
		return view.intersection(_light_bounds[light])
	return view.intersection(VenueLight.world_bounds(light))


func _update_activity(view: Rect2) -> void:
	var now := Time.get_ticks_msec()
	if now < _activity_at:
		return
	_activity_at = now + 80
	_activity.clear()
	for actor in _actors:
		var moving := false
		if actor is CharacterBody2D:
			moving = actor.velocity.length_squared() > 1.0
		elif actor is StorefrontDoor:
			moving = actor.is_physics_processing()
		elif actor is RollerDoor:
			moving = actor.opening > 0.0 and actor.opening < 1.0
		if moving and actor.is_visible_in_tree() and view.has_point(actor.global_position):
			_activity[actor] = actor.global_position


func _shadow_score(light: PointLight2D, focus: Vector2, area: Rect2) -> float:
	if driven_vehicle and (light == driven_vehicle.left_headlight or light == driven_vehicle.right_headlight):
		return -10000.0
	var distance := light.global_position.distance_to(focus)
	for actor in _activity:
		# A traffic car is always next to its own lights, even on an empty road.
		if actor != light.get_parent() and area.has_point(_activity[actor]):
			distance -= 500.0
			break
	# An incumbent keeps its slot until a challenger is materially better.
	return distance - KEEP_DISTANCE if _casting.has(light) else distance


func _assign_shadows(scores: Dictionary[PointLight2D, float]) -> void:
	# Ranking is only needed when visible shadow casters compete for a slot.
	if not _fixed and scores.size() <= _shadow_limit and scores.size() == _casting.size() and _casting.has_all(scores.keys()):
		return
	var ranked := scores.keys()
	if ranked.size() > _shadow_limit:
		ranked.sort_custom(func(a: PointLight2D, b: PointLight2D) -> bool:
			if scores[a] == scores[b]:
				return a.get_instance_id() < b.get_instance_id()
			return scores[a] < scores[b])
	var next: Dictionary[PointLight2D, bool] = {}
	for i in mini(_shadow_limit, ranked.size()):
		next[ranked[i]] = true
	if _fixed:
		# Idle shop lights can retain their fixed silhouettes when the adaptive
		# budget reserves both dynamic slots for a car's headlights.
		var cached: Dictionary[PointLight2D, bool] = {}
		for light in ranked:
			if _shop_lamps.has(light) and (next.has(light) or (not AppearanceBudget.limited and _shadow_limit > 0 and next.size() < FixedShadows.SLOTS)):
				cached[light] = next.has(light)
				next[light] = true
		_fixed.update(cached)
	for light in _casting:
		if not next.has(light):
			light.shadow_enabled = false
	for light in next:
		if not _casting.has(light):
			light.shadow_enabled = true
	_casting = next


func _sync_terrain(viewport: Viewport, areas: Array[Rect2]) -> void:
	var logical := viewport.get_visible_rect().size
	if logical.x <= 0.0 or logical.y <= 0.0:
		return
	var camera := viewport.canvas_transform
	var now := Time.get_ticks_msec()
	var was_cached := _road_pages.showing
	if driven_vehicle:
		var inverse := camera.affine_inverse()
		var cache_view := inverse * Rect2(-TERRAIN_MARGIN * 2, logical + TERRAIN_MARGIN * 4)
		var visible := inverse * Rect2(Vector2.ZERO, logical).grow(1.0)
		if _road_pages.update(cache_view, visible, _tides, now, TERRAIN_REFRESH_MS):
			_terrain_dirty = true
	elif not _road_pages.pages.is_empty():
		_road_pages.reset()
	# Illuminate completed pages directly in world space.
	var direct := _road_pages.showing
	if _road_pages.lit_pages.visible != direct:
		_road_pages.lit_pages.visible = direct
		RenderingServer.canvas_item_set_visible(_passes[0], not direct)
		_terrain_dirty = true
	if direct:
		_road_pages.update_light_passes(areas)
		return
	if was_cached != _road_pages.showing:
		_terrain_dirty = true
	var padded := logical + 2.0 * TERRAIN_MARGIN
	var density := (viewport.get_texture().get_size() / logical).min(Vector2(2.0, 2.0))
	var resolution := Vector2i((padded * density).ceil()).max(Vector2i(2, 2))
	var offset := _terrain_camera.origin - camera.origin
	var recenter := not camera.x.is_equal_approx(_terrain_camera.x) \
			or not camera.y.is_equal_approx(_terrain_camera.y) or _terrain_target.size != resolution \
			or absf(offset.x) >= TERRAIN_MARGIN.x or absf(offset.y) >= TERRAIN_MARGIN.y
	if _terrain_dirty or recenter:
		var world_view := camera.affine_inverse() * Rect2(-TERRAIN_MARGIN, padded)
		_coastal_view = false
		for tide in _tides:
			if tide.is_visible_in_tree() and tide.intersects_view(world_view):
				_coastal_view = true
				break
	# Reusing a fractional texel offset indefinitely changes which side of a
	# pixel-art edge is sampled. Reanchor at the original movement cadence.
	var texel_offset := offset * Vector2(resolution) / padded
	var fractional := not texel_offset.is_equal_approx(texel_offset.round())
	if _terrain_dirty or recenter or ((_coastal_view or fractional) and now >= _terrain_refresh_at):
		_terrain_dirty = false
		_terrain_camera = camera
		_sampled_ground = camera.affine_inverse() * Rect2(-TERRAIN_MARGIN, padded)
		offset = Vector2.ZERO
		_terrain_refresh_at = now + TERRAIN_REFRESH_MS
		_terrain_target.size = resolution
		_terrain_target.canvas_transform = camera.translated(TERRAIN_MARGIN).scaled(Vector2(resolution) / padded)
		_terrain_target.render_target_update_mode = SubViewport.UPDATE_ONCE
	var uv := Vector4(logical.x / padded.x, logical.y / padded.y,
			(TERRAIN_MARGIN.x + offset.x) / padded.x, (TERRAIN_MARGIN.y + offset.y) / padded.y)
	_ambient.set_shader_parameter("ground_uv", uv)
	_add.set_shader_parameter("ground_uv", uv)


func _update_lights() -> void:
	if not is_visible_in_tree():
		return
	var viewport := get_viewport()
	var view := get_global_transform_with_canvas().affine_inverse() * viewport.get_visible_rect()
	var night := _evening != null and maxf(_evening.beacon_strength, _evening.service_strength) > 0.001
	if night != _night_budget:
		_night_budget = night
		_light_refresh_at = 0
		_casting.clear()
		if _fixed and not night:
			_fixed.update({})
		for light in _shadow_sources:
			light.shadow_enabled = not night
	var headlights_only := _fixed and night and _shadow_limit == 2 and driven_vehicle \
			and driven_vehicle.left_headlight and driven_vehicle.right_headlight \
			and driven_vehicle.left_headlight.enabled and driven_vehicle.right_headlight.enabled \
			and driven_vehicle.left_headlight.is_visible_in_tree() and driven_vehicle.right_headlight.is_visible_in_tree()
	# With both shadow slots reserved, reuse the light list across small camera
	# movements. Only membership is cached. Native lights still move every frame.
	var now := Time.get_ticks_msec()
	var cacheable := headlights_only or (AppearanceBudget.limited and not driven_vehicle)
	var refresh := not cacheable or driven_vehicle != _light_vehicle \
			or now >= _light_refresh_at or not _light_guard.encloses(view) \
			or (AppearanceBudget.limited and AppearanceBudget.background_slot() and now + 36 >= _light_refresh_at)
	if refresh:
		_light_guard = view.grow(48.0) if cacheable else view
		_light_refresh_at = now + (100 if headlights_only else 80) if cacheable else 0
		_light_vehicle = driven_vehicle
		_select_passes(_light_guard, night, headlights_only)
	if _terrain_target:
		if _evening and _evening.sun_strength < 1.0:
			_evening._lamp_coverage.draw_lamps(viewport, _street_lamps)
		_sync_terrain(viewport, _pass_areas)
	if _fixed and (refresh or _beam_tick != Engine.get_physics_frames() or not _beams.dirty.is_empty()):
		_beam_tick = Engine.get_physics_frames()
		_beams.update(driven_vehicle)
	# Batches for a cached road are drawn on its pages above.
	if _road_pages.showing:
		for batch in range(1, _passes.size()):
			RenderingServer.canvas_item_set_visible(_passes[batch], false)
		return
	# The ambient pass also draws batch zero with native Godot lighting.
	_cover(_passes[0], view.grow(1))
	for batch in range(1, _pass_areas.size()):
		if batch == _passes.size():
			_create_pass(_add)
		_cover(_passes[batch], _pass_areas[batch])
	for batch in range(1, _passes.size()):
		RenderingServer.canvas_item_set_visible(_passes[batch], batch < _pass_areas.size())



func _select_passes(view: Rect2, night: bool, headlights_only: bool) -> void:
	var focus := view.get_center()
	if night and driven_vehicle:
		var forward := driven_vehicle.left_headlight.global_transform.x.normalized()
		if driven_vehicle.velocity.length_squared() > 400:
			forward = driven_vehicle.velocity.normalized()
		focus = driven_vehicle.global_position + forward * 80.0
	if _fixed and night and not headlights_only:
		_update_activity(view)
	var scores: Dictionary[PointLight2D, float] = {}
	var visible_sources := 0
	var draw_coverage := _terrain_target and _evening and _evening.sun_strength < 1.0
	_street_lamps.clear()
	var facade_light := false
	_pass_areas.clear()
	for light in _lights_in_view(view):
		var previous_mask := _sources[light]
		# Most registered storefront lights are off during the day. A light
		# just switched off still needs its previous render pass removed.
		if not light.enabled and previous_mask == 0:
			continue
		var lit := _visible_area(light, view)
		if draw_coverage and lit.has_area() and light.is_in_group(&"street_lamps"):
			_street_lamps.append(light)
		if lit.has_area() and (light.range_item_cull_mask & 5):
			facade_light = true
		var mask := 0
		if night and lit.has_area() and _shadow_sources.has(light):
			if not headlights_only or light == driven_vehicle.left_headlight or light == driven_vehicle.right_headlight:
				scores[light] = _shadow_score(light, focus, lit)
		if lit.has_area() and (light.range_item_cull_mask & 1) and light.range_z_min <= 0 and light.range_z_max >= 0:
			# Additional passes must also cover lights in motion until the next scan.
			if headlights_only or AppearanceBudget.limited:
				lit = lit.grow(48.0).intersection(view)
			var batch := floori(float(visible_sources) / LIGHTS_PER_PASS)
			mask = 1 << (FIRST_PASS_BIT + batch)
			if _pass_areas.size() == batch:
				_pass_areas.append(lit)
			else:
				_pass_areas[batch] = _pass_areas[batch].merge(lit)
			visible_sources += 1
		if previous_mask != mask:
			_set_pass(light, previous_mask, mask)
			_sources[light] = mask
	var unlit_day := _mobile_rendering and not facade_light and not night and (_evening == null or _evening.sun_strength == 1.0)
	if unlit_day != day_batches_active:
		day_batches_active = unlit_day
		day_batches_changed.emit(unlit_day)
	if night:
		_assign_shadows(scores)


# Light masks change in frame_pre_draw. Keep a persistent unit quad per pass
# so its coverage reaches the renderer in the same frame as the new masks.
# A Control resize queues its draw commands for a later frame.
func _create_pass(material: ShaderMaterial) -> void:
	var item := RenderingServer.canvas_item_create()
	# These bounds already follow the interpolated camera for this render.
	RenderingServer.canvas_item_set_interpolated(item, false)
	RenderingServer.canvas_item_set_parent(item, _surfaces.get_canvas_item())
	RenderingServer.canvas_item_set_draw_index(item, _passes.size())
	RenderingServer.canvas_item_set_material(item, material.get_rid())
	RenderingServer.canvas_item_set_light_mask(item, 1 << (FIRST_PASS_BIT + _passes.size()))
	if _mobile_rendering and material == _ambient:
		# Separate culling bounds let the native canvas light list reject street
		# lamps that illuminate only the opposite side of the ground pass.
		for y in 3:
			for x in 4:
				var tile := RenderingServer.canvas_item_create()
				RenderingServer.canvas_item_set_parent(tile, item)
				RenderingServer.canvas_item_set_material(tile, material.get_rid())
				RenderingServer.canvas_item_set_light_mask(tile, 1 << FIRST_PASS_BIT)
				RenderingServer.canvas_item_add_rect(tile, Rect2(x / 4.0, y / 3.0, 0.25, 1.0 / 3.0), Color.WHITE)
				_ground_tiles.append(tile)
	else:
		RenderingServer.canvas_item_add_rect(item, Rect2(0, 0, 1, 1), Color.WHITE)
	_passes.append(item)


func _cover(item: RID, area: Rect2) -> void:
	var transform := Transform2D(Vector2(area.size.x, 0), Vector2(0, area.size.y), area.position)
	RenderingServer.canvas_item_set_transform(item, transform)


func _set_pass(light: PointLight2D, old: int, mask: int) -> void:
	light.range_item_cull_mask = (light.range_item_cull_mask & ~old) | mask
	light.shadow_item_cull_mask &= ~old
	if light.shadow_item_cull_mask & 1:
		light.shadow_item_cull_mask |= mask
