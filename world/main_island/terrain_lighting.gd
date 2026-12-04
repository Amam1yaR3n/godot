extends Node2D

# Godot selects up to 15 positional lights for each 2D draw. Accumulate
# bounded batches over the same full-resolution terrain color buffer.
const VenueLight := preload("res://street_props/nightlife/venue_light.gd")
const StreetEvening := preload("res://street_props/nightlife/street_evening.gd")
const MAX_NIGHT_SHADOWS := 8
const KEEP_DISTANCE := 56.0
const LIGHTS_PER_PASS := 15
const FIRST_PASS_BIT := 4 # Bits 0–3 are the authored receiver and occluder masks.
const ART_LAYERS := [&"Ground", &"RoadPaint", &"FrontagePaving", &"StreetSurfaces", &"CommercialPaving"]

var driven_vehicle: VehicleChassis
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

var _surfaces := Node2D.new()
var _passes: Array[RID] = []
var _ambient := ShaderMaterial.new()
var _add := ShaderMaterial.new()
var _emission := Node2D.new()
var _sources: Dictionary[PointLight2D, int] = {}


func prepare(city: Node2D) -> void:
	var terrain := CanvasLayer.new()
	terrain.name = "Terrain"
	terrain.layer = -1
	terrain.follow_viewport_enabled = true
	terrain.set_meta(&"emission_layer", _emission)
	city.add_child(terrain)
	for art in city.get_children():
		if art.name in ART_LAYERS or art is TileMapLayer or art is Polygon2D or art is Sprite2D:
			art.owner = null
			art.reparent(terrain, false)
			if art.texture_filter == CanvasItem.TEXTURE_FILTER_PARENT_NODE:
				art.texture_filter = city.texture_filter


func _ready() -> void:
	var copy := BackBufferCopy.new()
	copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	copy.z_index = RenderingServer.CANVAS_ITEM_Z_MIN
	add_child(copy)
	add_child(_surfaces)
	_ambient.shader = preload("res://world/main_island/terrain_albedo.gdshader")
	_add.shader = preload("res://world/main_island/terrain_light_add.gdshader")
	_create_pass(_ambient)
	add_child(_emission)
	get_tree().node_added.connect(_register_light)
	get_tree().node_removed.connect(_remove_light)
	for light in get_parent().find_children("*", "PointLight2D", true, false):
		_register_light(light)
	RenderingServer.frame_pre_draw.connect(_update_lights)
	if OS.has_feature("web") and "--mobile-web-budget" in OS.get_cmdline_user_args():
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
	var fps := Engine.get_frames_per_second()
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
		if _night_budget and _shadow_limit == MAX_NIGHT_SHADOWS:
			_shadow_limit = 4
		else:
			JavaScriptBridge.get_interface("window").keyLentoStepResolution(1)
	elif _stable_seconds >= _upgrade_delay:
		_stable_seconds = 0
		var raised: bool = JavaScriptBridge.get_interface("window").keyLentoStepResolution(-1)
		if not raised and _shadow_limit < MAX_NIGHT_SHADOWS and _night_budget:
			_shadow_limit = MAX_NIGHT_SHADOWS
			raised = true
		if raised:
			_probe_seconds = 8
		else:
			_upgrade_delay = 12


func _exit_tree() -> void:
	if RenderingServer.frame_pre_draw.is_connected(_update_lights):
		RenderingServer.frame_pre_draw.disconnect(_update_lights)
	get_tree().node_added.disconnect(_register_light)
	get_tree().node_removed.disconnect(_remove_light)
	for light in _sources.keys():
		_remove_light(light)
	for item in _passes:
		RenderingServer.free_rid(item)
	_passes.clear()


func _register_light(node: Node) -> void:
	var light := node as PointLight2D
	if light and not _sources.has(light) and get_parent().is_ancestor_of(light):
		_sources[light] = 0
		if light.shadow_enabled:
			_shadow_sources[light] = true
			if _night_budget:
				light.shadow_enabled = false


func _remove_light(node: Node) -> void:
	var light := node as PointLight2D
	if light and _sources.has(light):
		_set_pass(light, _sources[light], 0)
		_sources.erase(light)
		_casting.erase(light)
		if _shadow_sources.erase(light):
			light.shadow_enabled = true


func _visible_area(light: PointLight2D, view: Rect2) -> Rect2:
	if not light.enabled or not light.is_visible_in_tree() or not light.texture:
		return Rect2()
	if light.get_canvas() != get_canvas() or light.range_layer_min > 0 or light.range_layer_max < 0:
		return Rect2()
	return view.intersection(VenueLight.world_bounds(light))


func _shadow_score(light: PointLight2D, focus: Vector2) -> float:
	if driven_vehicle and (light == driven_vehicle.left_headlight or light == driven_vehicle.right_headlight):
		return -10000.0
	var distance := light.global_position.distance_to(focus)
	# An incumbent keeps its slot until a challenger is materially better.
	return distance - KEEP_DISTANCE if _casting.has(light) else distance


func _assign_shadows(scores: Dictionary[PointLight2D, float]) -> void:
	# Ranking is only needed when visible shadow casters compete for a slot.
	if scores.size() <= _shadow_limit and scores.size() == _casting.size() and _casting.has_all(scores.keys()):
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
	for light in _casting:
		if not next.has(light):
			light.shadow_enabled = false
	for light in next:
		if not _casting.has(light):
			light.shadow_enabled = true
	_casting = next


func _update_lights() -> void:
	var viewport := get_viewport()
	var view := get_global_transform_with_canvas().affine_inverse() * viewport.get_visible_rect()
	_cover(_passes[0], view.grow(1))
	var night := _evening != null and maxf(_evening.beacon_strength, _evening.service_strength) > 0.001
	if night != _night_budget:
		_night_budget = night
		_casting.clear()
		for light in _shadow_sources:
			light.shadow_enabled = not night
	var focus := view.get_center()
	if night and driven_vehicle:
		var forward := driven_vehicle.left_headlight.global_transform.x.normalized()
		if driven_vehicle.velocity.length_squared() > 400:
			forward = driven_vehicle.velocity.normalized()
		focus = driven_vehicle.global_position + forward * 80.0
	var scores: Dictionary[PointLight2D, float] = {}
	var visible_sources := 0
	var areas: Array[Rect2] = []
	for light in _sources:
		var lit := _visible_area(light, view)
		var mask := 0
		if night and lit.has_area() and _shadow_sources.has(light):
			scores[light] = _shadow_score(light, focus)
		if lit.has_area() and (light.range_item_cull_mask & 1) and light.range_z_min <= 0 and light.range_z_max >= 0:
			var batch := floori(float(visible_sources) / LIGHTS_PER_PASS)
			mask = 1 << (FIRST_PASS_BIT + batch)
			if areas.size() == batch:
				areas.append(lit)
			else:
				areas[batch] = areas[batch].merge(lit)
			visible_sources += 1
		if _sources[light] != mask:
			_set_pass(light, _sources[light], mask)
			_sources[light] = mask
	if night:
		_assign_shadows(scores)
	# The ambient pass also draws batch zero with native Godot lighting.
	for batch in range(1, areas.size()):
		if batch == _passes.size():
			_create_pass(_add)
		_cover(_passes[batch], areas[batch])
	for batch in range(1, _passes.size()):
		RenderingServer.canvas_item_set_visible(_passes[batch], batch < areas.size())


# Light masks change in frame_pre_draw. Keep a persistent unit quad per pass
# so its coverage reaches the renderer in the same frame as the new masks.
# A Control resize queues its draw commands for a later frame.
func _create_pass(material: ShaderMaterial) -> void:
	var item := RenderingServer.canvas_item_create()
	RenderingServer.canvas_item_set_parent(item, _surfaces.get_canvas_item())
	RenderingServer.canvas_item_set_draw_index(item, _passes.size())
	RenderingServer.canvas_item_set_material(item, material.get_rid())
	RenderingServer.canvas_item_set_light_mask(item, 1 << (FIRST_PASS_BIT + _passes.size()))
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
