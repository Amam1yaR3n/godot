extends SubViewport

# A small mask shared by every authored day shadow, including tile batches.
# Eight logical screen pixels per texel are enough for the soft lamp falloff.
const TEXEL_SIZE := 8
const ADDITIVE_MASK := preload("res://street_props/nightlife/lamp_coverage_add.tres")
const VenueLight := preload("res://street_props/nightlife/venue_light.gd")

class Pool:
	var item: RID
	var texture: Texture2D
	var texture_size := Vector2.ZERO
	var pose: Transform2D
	var energy := -1.0

var managed := false
var _lamps: Dictionary[PointLight2D, bool] = {}
var _pools: Array[Pool] = []
var _used := 0
var _dirty := true


func _init() -> void:
	process_priority = 110 # After the follow camera and scenery streaming.
	size = Vector2i(2, 2)
	disable_3d = true
	gui_disable_input = true
	world_2d = World2D.new()
	transparent_bg = true
	render_target_update_mode = UPDATE_DISABLED


func track(lamp: PointLight2D) -> void:
	if _lamps.has(lamp):
		return
	_lamps[lamp] = true
	lamp.tree_exiting.connect(func(): _lamps.erase(lamp), CONNECT_ONE_SHOT)


func _process(_delta: float) -> void:
	var view := get_parent().get_viewport()
	var area := view.canvas_transform.affine_inverse() * view.get_visible_rect()
	var visible_lamps: Array[PointLight2D] = []
	for lamp in _lamps:
		if lamp.enabled and lamp.is_visible_in_tree() and lamp.texture and area.intersects(
				VenueLight.world_bounds(lamp), true):
			visible_lamps.append(lamp)
	draw_lamps(view, visible_lamps)


# Only lamps that can contribute to this viewport need a mask sprite.
func draw_lamps(view: Viewport, visible_lamps: Array[PointLight2D]) -> void:
	var count := 0
	for lamp in visible_lamps:
		if lamp.energy <= 0.0:
			continue
		if count == _pools.size():
			var new_pool := Pool.new()
			new_pool.item = RenderingServer.canvas_item_create()
			# The same slot can represent a different street lamp next frame.
			RenderingServer.canvas_item_set_interpolated(new_pool.item, false)
			RenderingServer.canvas_item_set_parent(new_pool.item, world_2d.canvas)
			RenderingServer.canvas_item_set_material(new_pool.item, ADDITIVE_MASK.get_rid())
			RenderingServer.canvas_item_set_default_texture_filter(new_pool.item, RenderingServer.CANVAS_ITEM_TEXTURE_FILTER_LINEAR)
			_pools.append(new_pool)
		var pool := _pools[count]
		if count >= _used:
			RenderingServer.canvas_item_set_visible(pool.item, true)
			_dirty = true
		count += 1
		var pose := lamp.global_transform.translated_local(lamp.offset).scaled_local(Vector2.ONE * lamp.texture_scale)
		if pool.pose != pose:
			pool.pose = pose
			RenderingServer.canvas_item_set_transform(pool.item, pose)
			_dirty = true
		if pool.energy != lamp.energy:
			pool.energy = lamp.energy
			RenderingServer.canvas_item_set_modulate(pool.item, Color(pool.energy, pool.energy, pool.energy, 1))
			_dirty = true
		var extent := lamp.texture.get_size()
		if pool.texture != lamp.texture or pool.texture_size != extent:
			pool.texture = lamp.texture
			pool.texture_size = extent
			RenderingServer.canvas_item_clear(pool.item)
			RenderingServer.canvas_item_add_texture_rect(pool.item, Rect2(-extent * 0.5, extent), pool.texture.get_rid())
			_dirty = true
	for i in range(count, _used):
		var pool := _pools[i]
		RenderingServer.canvas_item_set_visible(pool.item, false)
		RenderingServer.canvas_item_clear(pool.item)
		pool.texture = null
		_dirty = true
	_used = count
	if count:
		var extent := view.get_visible_rect().size
		if extent.x <= 0 or extent.y <= 0:
			return
		var mask_size := Vector2i((extent / TEXEL_SIZE).ceil()).max(Vector2i(2, 2))
		var camera := Transform2D.IDENTITY.scaled(Vector2(mask_size) / extent) * view.canvas_transform
		if size != mask_size or canvas_transform != camera:
			size = mask_size
			canvas_transform = camera
			_dirty = true
	if _dirty:
		render_target_update_mode = UPDATE_ONCE
		_dirty = false


func _exit_tree() -> void:
	for pool in _pools:
		RenderingServer.free_rid(pool.item)
	_pools.clear()
	_used = 0
	_dirty = true
