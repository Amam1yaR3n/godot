extends Node2D

const Places := preload("res://ui/minimap/map_places.gd")
const ATLAS := preload("res://ui/minimap/place_icons.png")
const COMPACT_ATLAS := preload("res://ui/minimap/compact_blips.png")
enum Style { DOTS, COMPACT_BADGES, DETAIL_BADGES }

const TILE := 22
const VEHICLE_SYMBOLS := preload("res://ui/minimap/vehicle_symbols.png")
const REGISTERED_CAR := Rect2(44, 0, 22, 18)
const UNREGISTERED_CAR := Rect2(66, 0, 22, 18)

var overview_badges: Dictionary[Vector3, bool] = {}
var occupied_garages: Dictionary[Vector3, bool] = {}
var closed_shops: Dictionary[Vector3, bool] = {}
var _places: Places
var _bounds_origin: Vector2
var _scale := 0.0
var _style := Style.DOTS
var _destination := Vector3.INF
var _centers := PackedVector2Array()
var _locations := PackedVector3Array()
var _layout_dirty := true
var _window := Rect2()


func invalidate_layout() -> void:
	_layout_dirty = true
	queue_redraw()


# The parent clips to the radar. Keep a margin so travelling one pixel does
# not rebuild the draw list; offscreen shops never enter the WebGL batch.
func set_compact_window(view: Rect2) -> void:
	if _window.encloses(view):
		return
	_window = view.grow(24.0)
	queue_redraw()


func project(places: Places, bounds_origin: Vector2, scale_factor: float, style: Style, destination := Vector3.INF) -> void:
	if places == _places and bounds_origin == _bounds_origin and is_equal_approx(scale_factor, _scale) and style == _style and destination == _destination:
		return
	_places = places
	_bounds_origin = bounds_origin
	_scale = scale_factor
	_style = style
	_destination = destination
	invalidate_layout()


# Keep the global label layout stable while the radar pans its visible window.
func _draw() -> void:
	if not _places or _places.locations.is_empty():
		return
	if _style == Style.DOTS:
		_draw_clusters()
		return
	var compact := _style == Style.COMPACT_BADGES
	var diameter := 8 if compact else 12
	if _layout_dirty:
		_layout_badges(diameter)
		_layout_dirty = false
	var atlas := COMPACT_ATLAS if compact else ATLAS
	# Include the full badge at each edge, including the garage's car overlay.
	var visible_centers := _window.grow(diameter)
	for i in _centers.size():
		if not compact or visible_centers.has_point(_centers[i]):
			draw_badge(self, _centers[i], _locations[i], diameter, atlas)


# Match the displayed badge, including offsets used to separate nearby entrances.
func detail_badge_at(point: Vector2) -> Vector3:
	if _style != Style.DETAIL_BADGES:
		return Vector3.INF
	for i in range(_centers.size() - 1, -1, -1):
		if Rect2(_centers[i] - Vector2(6, 6), Vector2(12, 12)).has_point(point):
			return _locations[i]
	return Vector3.INF


func _layout_badges(diameter: int) -> void:
	_centers.clear()
	_locations.clear()
	var pending := PackedInt32Array()
	var occupied: Dictionary[Vector2i, Vector2] = {}
	var gap := diameter + 0.5
	if _destination.is_finite():
		var reserved := (Vector2(_destination.x, _destination.y) - _bounds_origin) * _scale
		occupied[Vector2i((reserved / gap).floor())] = reserved
	for location in _places.locations:
		if location == _destination or _places.hidden_contacts.has(location):
			continue
		_locations.append(location)
		var anchor := (Vector2(location.x, location.y) - _bounds_origin) * _scale
		_centers.append(anchor)
		if _available(anchor, gap, occupied):
			occupied[Vector2i((anchor / gap).floor())] = anchor
		else:
			pending.append(_centers.size() - 1)
	# Reserve the natural positions first so one displaced icon cannot push
	# an entire row of shops away from its street.
	for index in pending:
		var center := _nearest_free(_centers[index], gap, occupied)
		_centers[index] = center
		occupied[Vector2i((center / gap).floor())] = center


func draw_badge(canvas: CanvasItem, center: Vector2, location: Vector3, diameter: float, atlas: Texture2D) -> void:
	var extent := Vector2.ONE * diameter
	if occupied_garages.has(location):
		# Keep the garage roof visible above the vehicle marker.
		canvas.draw_texture_rect_region(ATLAS, Rect2(center - extent * 0.5, extent), tile_region(int(location.z)))
		canvas.draw_texture_rect_region(VEHICLE_SYMBOLS,
				Rect2(center + extent * Vector2(-0.35, 0.0), extent * Vector2(0.9, 0.74)),
				REGISTERED_CAR if occupied_garages[location] else UNREGISTERED_CAR)
	else:
		canvas.draw_texture_rect_region(atlas, Rect2(center - extent * 0.5, extent), tile_region(int(location.z)), shop_tint(location))


static func tile_region(tile: int) -> Rect2i:
	var columns := ATLAS.get_width() / TILE
	return Rect2i(Vector2i(tile % columns, tile / columns) * TILE, Vector2i(TILE, TILE))



# Each dot sits on an actual entrance and stands for the buildings near it.
func _draw_clusters() -> void:
	const SEPARATION := 48.0
	var shown := PackedVector2Array()
	for place in _places.locations:
		if place == _destination or overview_badges.has(place) or _places.hidden_contacts.has(place):
			continue
		var anchor := (Vector2(place.x, place.y) - _bounds_origin) * _scale
		var covered := false
		for center in shown:
			if anchor.distance_squared_to(center) < SEPARATION * SEPARATION:
				covered = true
				break
		if not covered:
			shown.append(anchor)
			draw_circle(anchor, 2.4, Color("#384348"))
			draw_circle(anchor, 1.7, shop_tint(place))

	for place in overview_badges:
		if place != _destination:
			var anchor := (Vector2(place.x, place.y) - _bounds_origin) * _scale
			draw_badge(self, anchor, place, 12, ATLAS)


func _available(point: Vector2, gap: float, occupied: Dictionary[Vector2i, Vector2]) -> bool:
	var cell := Vector2i((point / gap).floor())
	for y in range(-1, 2):
		for x in range(-1, 2):
			var neighbor := cell + Vector2i(x, y)
			if occupied.has(neighbor):
				var delta := (point - occupied[neighbor]).abs()
				if maxf(delta.x, delta.y) < gap:
					return false
	return true


func _nearest_free(anchor: Vector2, gap: float, occupied: Dictionary[Vector2i, Vector2]) -> Vector2:
	var radius := 1
	var step := ceilf(gap * 0.5)
	while true:
		var best := anchor
		var distance := INF
		for y in range(-radius, radius + 1):
			for x in range(-radius, radius + 1):
				if maxi(absi(x), absi(y)) != radius:
					continue
				var offset := Vector2(x, y) * step
				var candidate := anchor + offset
				if offset.length_squared() < distance and _available(candidate, gap, occupied):
					best = candidate
					distance = offset.length_squared()
		if best != anchor:
			return best
		radius += 1
	return anchor


func shop_tint(location: Vector3) -> Color:
	return Color(0.45, 0.45, 0.45) if closed_shops.has(location) else Color.WHITE
