extends RefCounted

const FixedWall := preload("res://world/fixed_wall_caster.gd")
# Original walls remain available to headlights and any uncached light.
const ORIGINAL_WALL := 1 << 29
const MOVING_WALL := 1 << 28
const FIRST_SLOT := 24
const SLOTS := 4
var walls: Dictionary[FixedWall, Rect2] = {}
var moving_walls: Dictionary[LightOccluder2D, bool] = {}
var dirty_walls: Dictionary[FixedWall, bool] = {}
var slots: Array[LightOccluder2D] = []
var lamps: Array[PointLight2D] = []
var poses: Array[Transform2D] = []
var extents: Array[float] = []
var dirty: Array[bool] = []


func prepare(parent: Node2D) -> void:
	for i in SLOTS:
		var proxy := LightOccluder2D.new()
		proxy.sdf_collision = false
		proxy.occluder_light_mask = 1 << (FIRST_SLOT + i)
		proxy.occluder = OccluderPolygon2D.new()
		proxy.occluder.closed = false
		proxy.hide()
		parent.add_child(proxy)
		slots.append(proxy)
		lamps.append(null)
		poses.append(Transform2D.IDENTITY)
		extents.append(0.0)
		dirty.append(true)


func register(caster: LightOccluder2D) -> void:
	if caster is FixedWall:
		track(caster)
	elif caster.occluder_light_mask == 4:
		# Doors keep their native, changing polygon. The extra bit separates
		# caster selection from the original mask 4 used by receiving facades.
		moving_walls[caster] = true
		caster.occluder_light_mask = MOVING_WALL


func unregister(caster: LightOccluder2D) -> void:
	if caster is FixedWall:
		remove_wall(caster)
	elif moving_walls.erase(caster):
		caster.occluder_light_mask = 4


func track(wall: FixedWall) -> void:
	if walls.has(wall):
		return
	walls[wall] = Rect2()
	wall.occluder_light_mask = ORIGINAL_WALL
	wall.set_notify_transform(true)
	var changed := _changed.bind(wall)
	wall.geometry_changed.connect(changed)
	wall.visibility_changed.connect(changed)
	wall.occluder.changed.connect(changed)
	_changed(wall)


func _changed(wall: FixedWall) -> void:
	dirty_walls[wall] = true


func remove_wall(wall: FixedWall) -> void:
	if not walls.has(wall):
		return
	_invalidate(walls[wall])
	walls.erase(wall)
	dirty_walls.erase(wall)
	var changed := _changed.bind(wall)
	wall.geometry_changed.disconnect(changed)
	wall.visibility_changed.disconnect(changed)
	wall.occluder.changed.disconnect(changed)
	wall.set_notify_transform(false)
	wall.occluder_light_mask = 4


func _invalidate(bounds: Rect2) -> void:
	for i in lamps.size():
		if lamps[i] and bounds.intersects(_area(i), true):
			dirty[i] = true


func _area(i: int) -> Rect2:
	var r := extents[i]
	return poses[i] * Rect2(-r, -r, 2*r, 2*r)


func release(lamp: PointLight2D) -> void:
	var i := lamps.find(lamp)
	if i >= 0:
		lamps[i] = null
		slots[i].hide()
		lamp.shadow_item_cull_mask &= ~(1 << (FIRST_SLOT + i))
		lamp.shadow_item_cull_mask |= ORIGINAL_WALL | MOVING_WALL


# Values distinguish a live slot (doors included) from a static-only slot.
func update(selected: Dictionary[PointLight2D, bool]) -> void:
	for lamp in lamps:
		if lamp and not selected.has(lamp):
			release(lamp)
	for wall in dirty_walls:
		_invalidate(walls[wall])
		var bounds := Rect2()
		if wall.is_visible_in_tree():
			var points := wall.global_transform * wall.occluder.polygon
			if points.size() >= 3:
				bounds = Rect2(points[0], Vector2.ZERO)
				for point in points:
					bounds = bounds.expand(point)
		walls[wall] = bounds
		_invalidate(bounds)
	dirty_walls.clear()
	for lamp in selected:
		var i := lamps.find(lamp)
		if i < 0:
			i = lamps.find(null)
			if i < 0:
				continue
			lamps[i] = lamp
			dirty[i] = true
		# Native point shadow frustum in the light's own coordinates.
		var extent := lamp.texture.get_size().length() * lamp.texture_scale * 1.1
		if poses[i] != lamp.global_transform or extents[i] != extent:
			poses[i] = lamp.global_transform
			extents[i] = extent
			dirty[i] = true
		if dirty[i]:
			_rebuild(i)
			dirty[i] = false
		var mask := (lamp.shadow_item_cull_mask & ~(ORIGINAL_WALL | MOVING_WALL)) | (1 << (FIRST_SLOT + i))
		if selected[lamp]:
			mask |= MOVING_WALL
		if lamp.shadow_item_cull_mask != mask:
			lamp.shadow_item_cull_mask = mask


func _rebuild(i: int) -> void:
	var area := _area(i)
	var inverse := poses[i].affine_inverse()
	var path := PackedVector2Array()
	var outer_radius := extents[i] * 3.0
	for wall in walls:
		if not walls[wall].has_area() or not area.intersects(walls[wall], true):
			continue
		var points := (inverse * wall.global_transform) * wall.occluder.polygon
		append_contour(path, points, outer_radius)
	var proxy := slots[i]
	proxy.global_transform = poses[i]
	proxy.visible = path.size() >= 3
	if proxy.visible:
		proxy.occluder.polygon = path


# Join closed contours behind their own silhouettes. Radial links have zero
# angular width. The arc between them lies beyond all four shadow frusta.
static func append_contour(path: PackedVector2Array, points: PackedVector2Array, outer_radius: float) -> void:
	var start := 0
	for j in range(1, points.size()):
		if points[j].length_squared() > points[start].length_squared():
			start = j
	var anchor := points[start]
	var angle := anchor.angle()
	if not path.is_empty():
		var last_angle := path[-1].angle()
		var turn := angle_difference(last_angle, angle)
		var steps := maxi(1, ceili(absf(turn) / (PI * 0.5)))
		for step in range(1, steps + 1):
			path.append(Vector2.from_angle(last_angle + turn * step / steps) * outer_radius)
	for j in points.size():
		path.append(points[(start + j) % points.size()])
	path.append(anchor)
	path.append(Vector2.from_angle(angle) * outer_radius)
