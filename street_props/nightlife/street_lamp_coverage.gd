extends SubViewport

# A small mask shared by every authored day shadow, including tile batches.
# Eight logical screen pixels per texel are enough for the soft lamp falloff.
const TEXEL_SIZE := 8
var _pools: Dictionary[PointLight2D, Sprite2D] = {}
var _blend := CanvasItemMaterial.new()
var _dirty := true


func _init() -> void:
	process_priority = 110 # After the follow camera and scenery streaming.
	size = Vector2i(2, 2)
	disable_3d = true
	gui_disable_input = true
	world_2d = World2D.new()
	transparent_bg = true
	render_target_update_mode = UPDATE_DISABLED
	_blend.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_blend.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED


func track(lamp: PointLight2D) -> void:
	if _pools.has(lamp):
		return
	var pool := Sprite2D.new()
	pool.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	pool.material = _blend
	pool.hide()
	add_child(pool)
	_pools[lamp] = pool
	lamp.tree_exiting.connect(_untrack.bind(lamp), CONNECT_ONE_SHOT)


func _untrack(lamp: PointLight2D) -> void:
	_pools[lamp].queue_free()
	_pools.erase(lamp)
	_dirty = true


func _process(_delta: float) -> void:
	var view := get_parent().get_viewport()
	var extent := view.get_visible_rect().size
	var mask_size := Vector2i((extent / TEXEL_SIZE).ceil()).max(Vector2i(2, 2))
	var camera := Transform2D.IDENTITY.scaled(Vector2(mask_size) / extent) * view.canvas_transform
	var any_lit := false
	for lamp: PointLight2D in _pools:
		var pool := _pools[lamp]
		var lit := lamp.enabled and lamp.is_visible_in_tree() and lamp.energy > 0.0 and lamp.texture != null
		if pool.visible != lit:
			pool.visible = lit
			_dirty = true
		if not lit:
			continue
		any_lit = true
		var pose := lamp.global_transform.translated_local(lamp.offset).scaled_local(Vector2.ONE * lamp.texture_scale)
		var tint := Color(lamp.energy, lamp.energy, lamp.energy, 1)
		if pool.transform != pose or pool.texture != lamp.texture or pool.modulate != tint:
			pool.transform = pose
			pool.texture = lamp.texture
			pool.modulate = tint
			_dirty = true
	if any_lit and (size != mask_size or canvas_transform != camera):
		size = mask_size
		canvas_transform = camera
		_dirty = true
	if _dirty:
		render_target_update_mode = UPDATE_ONCE
		_dirty = false
