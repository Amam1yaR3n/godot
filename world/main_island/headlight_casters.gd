extends RefCounted

const Fixed := preload("res://world/main_island/fixed_lamp_shadows.gd")
const Tracked := preload("res://world/shadow_caster.gd")
const Venue := preload("res://street_props/nightlife/venue_light.gd")
const LEFT := 1 << 22
const RIGHT := 1 << 23
const BEAMS := LEFT | RIGHT
const SOURCE_BITS := 8 | Fixed.ORIGINAL_WALL | Fixed.MOVING_WALL
const CELL := 256.0
const INDEX_BUDGET := 64
# Facades sample shadows at the pavement below the artwork (48 units of
# illuminated height). This also covers the foot sample of a pedestrian.
const RECEIVER_MARGIN := 64.0

class Entry:
	var area: Rect2
	var cells: Rect2i
	var pose: Transform2D
	var shape: OccluderPolygon2D
	var local_bounds: Rect2
	var outline := PackedVector2Array()
	var changed: Callable
	var shape_changed: Callable

class Batch:
	var proxy := LightOccluder2D.new()
	var lamp: PointLight2D
	var origin := Vector2.INF
	var radius := 0.0
	var members: Dictionary[LightOccluder2D, Entry] = {}
	var combined := false
	var dirty := true

	func _init(parent: Node2D, mask: int) -> void:
		proxy.sdf_collision = false
		proxy.occluder_light_mask = mask
		proxy.occluder = OccluderPolygon2D.new()
		proxy.occluder.closed = false
		proxy.hide()
		parent.add_child(proxy)

var batches: Dictionary[int, Batch] = {}
var entries: Dictionary[LightOccluder2D, Entry] = {}
var buckets := {}
var dirty: Dictionary[LightOccluder2D, bool] = {}
var mobile: Dictionary[LightOccluder2D, bool] = {}
var tagged: Dictionary[LightOccluder2D, int] = {}
var lights: Dictionary[PointLight2D, int] = {}
var _guard: Dictionary[PointLight2D, Rect2] = {}
var _rebuild := false


func prepare(parent: Node2D) -> void:
	batches[LEFT] = Batch.new(parent, LEFT)
	batches[RIGHT] = Batch.new(parent, RIGHT)


func register(caster: LightOccluder2D) -> void:
	if entries.has(caster):
		return
	# A broken fence may duplicate a currently tagged section.
	if not (caster.occluder_light_mask & SOURCE_BITS):
		return
	caster.occluder_light_mask &= ~BEAMS
	entries[caster] = Entry.new()
	var changed := func(): _mark(caster, false)
	entries[caster].changed = changed
	entries[caster].shape_changed = func(): _mark(caster, true)
	caster.visibility_changed.connect(changed)
	if caster is Tracked:
		caster.set_notify_transform(true)
		caster.geometry_changed.connect(changed)
	else:
		mobile[caster] = true
	_mark(caster, true)


func _mark(caster: LightOccluder2D, geometry: bool) -> void:
	dirty[caster] = geometry or dirty.get(caster, false)


func _cells(area: Rect2) -> Rect2i:
	var start := Vector2i((area.position / CELL).floor())
	return Rect2i(start, Vector2i((area.end / CELL).floor()) + Vector2i.ONE - start)


func _unindex(caster: LightOccluder2D, cells: Rect2i) -> void:
	for y in range(cells.position.y, cells.end.y):
		for x in range(cells.position.x, cells.end.x):
			var key := Vector2i(x, y)
			var bucket: Dictionary = buckets[key]
			bucket.erase(caster)
			if bucket.is_empty():
				buckets.erase(key)


func unregister(caster: LightOccluder2D) -> void:
	if not entries.has(caster):
		return
	var e := entries[caster]
	_unindex(caster, e.cells)
	var changed := e.changed
	if e.shape:
		e.shape.changed.disconnect(e.shape_changed)
	caster.visibility_changed.disconnect(changed)
	if caster is Tracked:
		caster.geometry_changed.disconnect(changed)
	entries.erase(caster)
	dirty.erase(caster)
	mobile.erase(caster)
	tagged.erase(caster)
	for batch: Batch in batches.values():
		if batch.members.erase(caster):
			batch.dirty = true
	caster.occluder_light_mask &= ~BEAMS


func _refresh(caster: LightOccluder2D, geometry: bool) -> void:
	var e := entries[caster]
	e.pose = caster.global_transform
	if caster.occluder != e.shape:
		if e.shape:
			e.shape.changed.disconnect(e.shape_changed)
		e.shape = caster.occluder
		if e.shape:
			e.shape.changed.connect(e.shape_changed)
		geometry = true
	if geometry:
		e.local_bounds = Rect2()
		e.outline = PackedVector2Array()
		if e.shape:
			var points := e.shape.polygon
			if points.size() >= 2:
				e.local_bounds = Rect2(points[0], Vector2.ZERO)
				for p in points:
					e.local_bounds = e.local_bounds.expand(p)
			# One-sided and open outlines retain their native winding and endpoints.
			if not batches.is_empty() and points.size() >= 3 and e.shape.closed and e.shape.cull_mode == OccluderPolygon2D.CULL_DISABLED:
				e.outline = points
	if tagged.has(caster):
		for batch: Batch in batches.values():
			if batch.members.has(caster):
				batch.dirty = true
	e.area = e.pose * e.local_bounds
	var cells := _cells(e.area) if caster.is_visible_in_tree() and e.shape else Rect2i()
	if cells == e.cells:
		return
	_unindex(caster, e.cells)
	e.cells = cells
	for y in range(cells.position.y, cells.end.y):
		for x in range(cells.position.x, cells.end.x):
			var key := Vector2i(x, y)
			if not buckets.has(key):
				buckets[key] = {}
			buckets[key][caster] = true


func release(lamp: PointLight2D) -> void:
	if lights.has(lamp):
		for batch: Batch in batches.values():
			if batch.lamp == lamp:
				batch.proxy.hide()
				batch.lamp = null
				batch.members.clear()
				batch.combined = false
				batch.dirty = true
		lamp.shadow_item_cull_mask = (lamp.shadow_item_cull_mask & ~BEAMS) | lights[lamp]
		lights.erase(lamp)
		_guard.erase(lamp)
		_rebuild = true


func update(car: VehicleChassis) -> void:
	var beams: Dictionary[PointLight2D, int] = {}
	if car:
		for lamp: PointLight2D in [car.left_headlight, car.right_headlight]:
			if lamp and lamp.enabled and lamp.shadow_enabled and lamp.is_visible_in_tree() and lamp.texture:
				beams[lamp] = LEFT if lamp == car.left_headlight else RIGHT
	for lamp in lights.keys():
		if not beams.has(lamp):
			release(lamp)
	if dirty.size() > INDEX_BUDGET:
		# Streamed blocks can add hundreds of walls at once. Keep the native
		# shadows valid until the index has caught up, including on boarding.
		for lamp in lights.keys():
			release(lamp)
		var indexed: Array[LightOccluder2D] = []
		for caster in dirty:
			_refresh(caster, dirty[caster])
			indexed.append(caster)
			if indexed.size() == INDEX_BUDGET:
				break
		for caster in indexed:
			dirty.erase(caster)
		return
	if beams.is_empty() and tagged.is_empty():
		return
	# The guard only admits extra potential casters. Native lights still rasterize
	# the actual shadow every frame, including moving cars and opening doors.
	for lamp in beams:
		var area := Venue.world_bounds(lamp).expand(lamp.global_position).grow(RECEIVER_MARGIN)
		if not _guard.has(lamp) or not _guard[lamp].encloses(area):
			_guard[lamp] = area.grow(32.0)
			_rebuild = true
		if not lights.has(lamp):
			lights[lamp] = lamp.shadow_item_cull_mask & SOURCE_BITS
			if batches.has(beams[lamp]):
				batches[beams[lamp]].lamp = lamp
			lamp.shadow_item_cull_mask = (lamp.shadow_item_cull_mask & ~SOURCE_BITS) | beams[lamp]
	for caster in dirty:
		_refresh(caster, dirty[caster])
		if not _rebuild:
			_tag(caster, beams)
	dirty.clear()
	for caster in mobile:
		var e := entries[caster]
		if e.pose != caster.global_transform or e.shape != caster.occluder:
			_refresh(caster, false)
			if not _rebuild:
				_tag(caster, beams)
	if _rebuild:
		_rebuild_tags(beams)
	for lamp in beams:
		if batches.has(beams[lamp]):
			_update_batch(lamp, beams[lamp])


func _rebuild_tags(beams: Dictionary[PointLight2D, int]) -> void:
	_rebuild = false
	var nearby := {}
	for lamp in beams:
		var cells := _cells(_guard[lamp])
		for y in range(cells.position.y, cells.end.y):
			for x in range(cells.position.x, cells.end.x):
				var key := Vector2i(x, y)
				if buckets.has(key):
					nearby.merge(buckets[key])
	for caster in tagged.keys():
		if not nearby.has(caster):
			_set_tag(caster, 0)
	for caster: LightOccluder2D in nearby:
		_tag(caster, beams)


func _tag(caster: LightOccluder2D, beams: Dictionary[PointLight2D, int]) -> void:
	var e := entries[caster]
	var mask := 0
	if e.cells.has_area():
		for lamp in beams:
			# A car's own hull sits just behind its lamps. During interpolation
			# a physics pose can be ahead of the rendered light by a whole tick.
			# Leave the hull in all other lights' masks, including other cars.
			if caster.get_parent() == lamp.get_parent():
				continue
			if caster.occluder_light_mask & lights[lamp] and e.area.intersects(_guard[lamp], true):
				mask |= beams[lamp]
	_set_tag(caster, mask)


func _set_tag(caster: LightOccluder2D, mask: int) -> void:
	var entry := entries[caster]
	var individual := mask
	for side: int in batches:
		var batch := batches[side]
		if (mask & side) and not entry.outline.is_empty():
			if not batch.members.has(caster):
				batch.members[caster] = entry
				batch.dirty = true
			if batch.combined:
				individual &= ~side
		elif batch.members.erase(caster):
			batch.dirty = true
	if (caster.occluder_light_mask & BEAMS) != individual:
		caster.occluder_light_mask = (caster.occluder_light_mask & ~BEAMS) | individual
	if mask:
		tagged[caster] = mask
	else:
		tagged.erase(caster)


func _update_batch(lamp: PointLight2D, side: int) -> void:
	var batch := batches[side]
	# For one or two walls the native shapes can move without uploading a new
	# polygon. Group denser streets, where each avoided caster saves four draws.
	var combine := batch.members.size() >= 3
	if combine != batch.combined:
		batch.combined = combine
		for caster in batch.members:
			if combine:
				caster.occluder_light_mask &= ~side
			else:
				caster.occluder_light_mask |= side
		batch.proxy.visible = combine
		batch.dirty = true
	if not combine:
		return
	var origin := lamp.global_position
	var radius := lamp.texture.get_size().length() * lamp.texture_scale * maxf(
			lamp.global_transform.x.length(), lamp.global_transform.y.length()) * 3.0
	if not batch.dirty and batch.origin == origin and batch.radius == radius:
		return
	batch.dirty = false
	batch.origin = origin
	batch.radius = radius
	var path := PackedVector2Array()
	for caster in batch.members:
		var entry := batch.members[caster]
		var pose := entry.pose
		pose.origin -= origin
		Fixed.append_contour(path, pose * entry.outline, radius)
	batch.proxy.global_transform = Transform2D(0.0, origin)
	batch.proxy.occluder.polygon = path
