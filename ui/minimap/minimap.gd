extends Control

signal toggled

enum Zone { SEARCH, PURSUIT, PATROL }
const ZONE_COLORS := [Color("#2777d3"), Color("#d14442"), Color("#842f41")]

const Registry := preload("res://vehicles/vehicle_registry.gd")
const MapPlaces := preload("res://ui/minimap/map_places.gd")
const PlaceMarkers := preload("res://ui/minimap/place_markers.gd")
const PlaceLegend := preload("res://ui/minimap/place_legend.gd")
const DETAIL_ZOOM := 3.0
const MAX_ZOOM := 8.0
# Reuse marker geometry between these zoom levels during a pinch.
const MARKER_LEVELS := [1.0, 1.5, 2.0, DETAIL_ZOOM, 4.0, 6.0, MAX_ZOOM]
const TAP_SLOP := 4.0
const OCEAN := Color("#508f99")
const FRAME := Color("#161616")
const INNER_RIM := Color("#a6a6a6")

@export var chart: Texture2D
@export var places: MapPlaces
@export_range(1.0, 200.0, 1.0) var world_units_per_hud_pixel := 80.0

@onready var legend: PlaceLegend = $Legend
@onready var surface: Control = $MapSurface
@onready var _compact_material: ShaderMaterial = surface.material
@onready var north: Node2D = $North
@onready var markers: PlaceMarkers = $MapSurface/MarkerClip/Places
@onready var destination_marker: Node2D = $MapSurface/MarkerClip/Destination
@onready var player_dot: Node2D = $MapSurface/MarkerClip/Player
@onready var frame_rate: Label = $FrameRate
@onready var _frame_rate_unit := "FPS" if OS.has_feature("web") else "帧/秒"
@onready var _game_version: String = ProjectSettings.get_setting("application/config/version")

@onready var personal_markers: Node2D = $MapSurface/MarkerClip/PersonalVehicles
var _personal_positions := PackedVector2Array()
var _unregistered_positions := PackedVector2Array()
var _garage_indices: Dictionary[String, int] = {}
var _personal_scale := 1.0
var expanded := false
var _zoom := 1.0
var _focus_uv := Vector2(0.5, 0.5)
var _fingers: Dictionary[int, Vector2] = {}
var _touch_start := Vector2.ZERO
var _can_tap := false
var _mouse_drag := false
var safe_inset := Vector2.ZERO
var _compact_offsets: Rect2
var _world_bounds: Rect2
var _texels_per_hud_pixel: float
var _chart_center: Vector2
var _heading := Vector2.DOWN
var _zone_center: Vector2
var _zone_radius := 0.0
var _zone_kind := Zone.SEARCH
var _zone_tween: Tween
var _zone_reveal := 1.0:
	set(value):
		_zone_reveal = value
		surface.queue_redraw()
var _pin_tween: Tween
var _player_ping: Tween
var _ping_progress := 1.0
var _edge_pan := Vector2.ZERO


func _ready() -> void:
	_update_frame_rate()


func _update_frame_rate() -> void:
	frame_rate.text = "%d %s  %s" % [roundi(Engine.get_frames_per_second()), _frame_rate_unit, _game_version]


func set_police_zone(center: Vector2, radius: float, kind: Zone, new_zone := false) -> void:
	if radius > 0.0 and (_zone_radius <= 0.0 or kind != _zone_kind or new_zone):
		if _zone_tween:
			_zone_tween.kill()
		_zone_reveal = 0.15
		_zone_tween = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		_zone_tween.tween_property(self, "_zone_reveal", 1.0, 0.5)
	elif radius <= 0.0 and _zone_tween:
		_zone_tween.kill()
		_zone_tween = null
		_zone_reveal = 1.0
	if center != _zone_center or radius != _zone_radius or kind != _zone_kind:
		_zone_center = center
		_zone_radius = radius
		_zone_kind = kind
		surface.queue_redraw()


func set_world_bounds(bounds: Rect2) -> void:
	_world_bounds = bounds
	_compact_material.set_shader_parameter("chart", chart)
	_texels_per_hud_pixel = chart.get_width() * world_units_per_hud_pixel / bounds.size.x
	surface.queue_redraw()


func track(world_position: Vector2, heading := Vector2.DOWN) -> void:
	if heading != _heading:
		_heading = heading
		player_dot.queue_redraw()
	var center := (world_position - _world_bounds.position) / world_units_per_hud_pixel
	if center != _chart_center:
		_chart_center = center
		surface.queue_redraw()


func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_map"):
		toggle()
		get_viewport().set_input_as_handled()


func _overview_size() -> Vector2:
	var fit := (size - Vector2(4, 4)) / chart.get_size()
	return chart.get_size() * minf(fit.x, fit.y) * _zoom


func _overview_rect() -> Rect2:
	var extent := _overview_size()
	var half_travel := ((extent - size + Vector2(4, 4)) * 0.5).max(Vector2.ZERO)
	var offset := ((Vector2(0.5, 0.5) - _focus_uv) * extent).clamp(-half_travel + _edge_pan.min(Vector2.ZERO), half_travel + _edge_pan.max(Vector2.ZERO))
	return Rect2((size - extent) * 0.5 + offset, extent)


# Keep the same chart point under the pointer (or the midpoint of a pinch).
func _navigate(previous: Vector2, current: Vector2, factor: float) -> void:
	var old := _overview_rect()
	var anchor := (previous - old.position) / old.size
	_zoom = clampf(_zoom * factor, 1.0, MAX_ZOOM)
	_focus_uv = anchor + (size * 0.5 - current) / _overview_size()
	surface.queue_redraw()


func _center_beside_legend(world_position: Vector2, minimum_zoom: float) -> void:
	_zoom = maxf(_zoom, minimum_zoom)
	var uv := (world_position - _world_bounds.position) / _world_bounds.size
	var extent := _overview_size()
	_focus_uv = uv - Vector2(legend.panel_right() * 0.5, 0) / extent
	# Near the chart edge allow just enough ocean past the border to keep the
	# target beside the menu. The next drag starts from this exact projection.
	var offset := (Vector2(0.5, 0.5) - _focus_uv) * extent
	var travel := ((extent - size + Vector2(4, 4)) * 0.5).max(Vector2.ZERO)
	_edge_pan = offset - offset.clamp(-travel, travel)
	surface.queue_redraw()


func _locate_place(world_position: Vector2) -> void:
	_center_beside_legend(world_position, 6.0)


func _locate_player() -> void:
	_center_beside_legend(_world_bounds.position + _chart_center * world_units_per_hud_pixel, DETAIL_ZOOM)
	if _player_ping:
		_player_ping.kill()
	_set_ping(0.0)
	_player_ping = create_tween()
	_player_ping.tween_method(_set_ping, 0.0, 1.0, 0.36).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _set_ping(progress: float) -> void:
	_ping_progress = progress
	player_dot.queue_redraw()


func _input(event: InputEvent) -> void:
	if not expanded:
		return
	var local := make_input_local(event)
	if local is InputEventKey:
		if legend.visible and local.pressed and legend.step_key(local.keycode, local.echo):
			get_viewport().set_input_as_handled()
		return
	if not (local is InputEventMouse or local is InputEventScreenTouch or local is InputEventScreenDrag or local is InputEventGesture):
		return
	var point: Vector2 = local.position - legend.position
	if local is InputEventScreenTouch:
		var on_legend := legend.visible and not _fingers.has(local.index)
		if on_legend and legend.pointer(local.index, point, local.pressed, local.canceled):
			_can_tap = false
		else:
			_touch_contact(local)
	elif local is InputEventScreenDrag:
		if not legend.dragging(local.index, point):
			_touch_motion(local)
	elif local is InputEventGesture:
		if legend.visible and legend.over_panel(point):
			if local is InputEventPanGesture and not is_zero_approx(local.delta.y):
				legend.scroll_stores(point, 1 if local.delta.y > 0 else -1)
		else:
			if local is InputEventMagnifyGesture:
				_navigate(local.position, local.position, local.factor)
			elif local is InputEventPanGesture:
				_navigate(local.position, local.position - local.delta * 16.0, 1.0)
	elif local is InputEventMouseButton:
		match local.button_index:
			MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN:
				if local.pressed and legend.visible and legend.over_panel(point):
					legend.scroll_stores(point, -1 if local.button_index == MOUSE_BUTTON_WHEEL_UP else 1)
				elif local.pressed:
					var steps: float = local.factor if local.factor > 0 else 1.0
					var direction := 1 if local.button_index == MOUSE_BUTTON_WHEEL_UP else -1
					_navigate(local.position, local.position, pow(1.4, steps * direction))
			MOUSE_BUTTON_LEFT:
				if not legend.visible or not legend.pointer(-1, point, local.pressed):
					_mouse_drag = local.pressed
	elif local is InputEventMouseMotion:
		if not legend.dragging(-1, point):
			if _mouse_drag and local.button_mask & MOUSE_BUTTON_MASK_LEFT:
				_navigate(local.position - local.relative, local.position, 1.0)
			elif legend.visible:
				legend.hover(point)
	else:
		return
	get_viewport().set_input_as_handled()


func _touch_contact(event: InputEventScreenTouch) -> void:
	if event.pressed and not event.canceled:
		_can_tap = _fingers.is_empty()
		_touch_start = event.position
		_fingers[event.index] = event.position
	elif _fingers.has(event.index):
		_fingers.erase(event.index)
		if _can_tap and _fingers.is_empty() and not event.canceled and _touch_start.distance_to(event.position) <= TAP_SLOP:
			toggle()
		_can_tap = false


func _touch_motion(event: InputEventScreenDrag) -> void:
	if not _fingers.has(event.index):
		return
	var previous := _fingers[event.index]
	_fingers[event.index] = event.position
	if _fingers.size() == 1:
		if _can_tap:
			if _touch_start.distance_to(event.position) <= TAP_SLOP:
				return
			_can_tap = false
			previous = _touch_start
		_navigate(previous, event.position, 1.0)
	elif _fingers.size() == 2:
		for finger in _fingers:
			if finger != event.index:
				var other := _fingers[finger]
				var before := previous.distance_to(other)
				var after := event.position.distance_to(other)
				if minf(before, after) >= 2.0:
					_navigate((previous + other) * 0.5, (event.position + other) * 0.5, after / before)


func _clear_gesture() -> void:
	if is_instance_valid(legend):
		legend.cancel_pointer()
	_fingers.clear()
	_can_tap = false
	_mouse_drag = false


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_WINDOW_FOCUS_OUT]:
		_clear_gesture()


func toggle(opening_touch: InputEventScreenTouch = null) -> void:
	if not _world_bounds.has_area():
		return
	if get_tree().paused and not expanded:
		return

	_clear_gesture()
	expanded = not expanded
	_edge_pan = Vector2.ZERO
	if _player_ping:
		_player_ping.kill()
		_set_ping(1.0)
	frame_rate.visible = not expanded
	north.visible = not expanded
	surface.material = null if expanded else _compact_material
	player_dot.queue_redraw()
	if expanded:
		_zoom = 1.0
		_focus_uv = Vector2(0.5, 0.5)
		_compact_offsets = Rect2(offset_left, offset_top, size.x, size.y)
		set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		legend.open(places, safe_inset + Vector2(8, 8))
		if opening_touch:
			_fingers[opening_touch.index] = make_input_local(opening_touch).position
	else:
		legend.close()
		set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
		offset_left = _compact_offsets.position.x
		offset_top = _compact_offsets.position.y
		offset_right = _compact_offsets.end.x
		offset_bottom = _compact_offsets.end.y
	z_index = 1 if expanded else 0
	get_tree().paused = expanded
	toggled.emit()
	destination_marker.queue_redraw()
	surface.queue_redraw()


func _exit_tree() -> void:
	if expanded:
		get_tree().paused = false
		expanded = false


func _draw_map() -> void:
	if not chart or not _world_bounds.has_area():
		return
	var outer := Rect2(Vector2.ZERO, size)
	var inner := outer.grow(-2)

	var center := outer.get_center().floor()
	var map_origin := center - _chart_center
	var pixels_per_unit := 1.0 / world_units_per_hud_pixel
	var chart_rect := Rect2(map_origin, chart.get_size() / _texels_per_hud_pixel)
	if expanded:
		chart_rect = _overview_rect()
		var chart_scale := chart_rect.size.x / chart.get_width()
		map_origin = chart_rect.position
		center = map_origin + _chart_center * _texels_per_hud_pixel * chart_scale
		pixels_per_unit *= _texels_per_hud_pixel * chart_scale

	var zone := (_zone_center - _world_bounds.position) * pixels_per_unit + map_origin
	var radius := _zone_radius * pixels_per_unit * _zone_reveal
	var ink: Color = ZONE_COLORS[_zone_kind]
	if expanded:
		surface.draw_rect(outer, FRAME)
		surface.draw_rect(outer.grow(-1), INNER_RIM)
		surface.draw_rect(inner, OCEAN)
		var visible_chart := inner.intersection(chart_rect)
		if visible_chart.has_area():
			var texels := chart.get_size() / chart_rect.size
			var source := Rect2((visible_chart.position - map_origin) * texels, visible_chart.size * texels)
			surface.draw_texture_rect_region(chart, visible_chart, source)
		if radius > 0:
			surface.draw_circle(zone, radius, Color(ink, 0.26))
			surface.draw_arc(zone, radius, 0, TAU, 64, ink, 1.0, true)
			surface.draw_rect(outer.grow(-0.5), FRAME, false, 1.0)
			surface.draw_rect(outer.grow(-1.5), INNER_RIM, false, 1.0)
	else:
		var origin := -map_origin / chart_rect.size
		var span := size / chart_rect.size
		_compact_material.set_shader_parameter("chart_uv", Vector4(origin.x, origin.y, span.x, span.y))
		_compact_material.set_shader_parameter("extent", size)
		_compact_material.set_shader_parameter("zone_center", zone)
		_compact_material.set_shader_parameter("zone_radius", radius)
		_compact_material.set_shader_parameter("zone_color", ink)
		surface.draw_rect(outer, Color.WHITE)
	if expanded and legend.selected_place >= 0:
		var index := legend.selected_place
		var location := places.locations[index]
		var anchor := map_origin + (Vector2(location.x, location.y) - _world_bounds.position) * pixels_per_unit
		if inner.grow(-10).has_point(anchor):
			_draw_located_place(anchor, places.place_names[index], inner)
	markers.position = map_origin - inner.position
	var displayed := places
	var marker_scale := 1.0
	var style := PlaceMarkers.Style.COMPACT_BADGES
	if expanded:
		if legend.filtered_places:
			displayed = legend.filtered_places
		style = PlaceMarkers.Style.DOTS if displayed == places and _zoom < DETAIL_ZOOM else PlaceMarkers.Style.DETAIL_BADGES
		var level := 1.0
		for stop: float in MARKER_LEVELS:
			if stop > _zoom:
				break
			level = stop
		marker_scale = _zoom / level
	markers.scale = Vector2.ONE * marker_scale
	var destination := Vector3.INF
	destination_marker.visible = legend.destination >= 0 and places != null and legend.destination < places.locations.size()
	if destination_marker.visible:
		destination = places.locations[legend.destination]
		var projected := map_origin + (Vector2(destination.x, destination.y) - _world_bounds.position) * pixels_per_unit
		# Intersect the ray with the inset map edge to preserve the bearing off-screen.
		var half_size := inner.size * 0.5 - Vector2.ONE * _destination_radius()
		var offset := projected - inner.get_center()
		var divisor := maxf(absf(offset.x) / half_size.x, absf(offset.y) / half_size.y)
		destination_marker.position = inner.size * 0.5 + offset / maxf(1.0, divisor)
	markers.project(displayed, _world_bounds.position, pixels_per_unit / marker_scale, style, destination)
	player_dot.position = center - inner.position
	personal_markers.position = map_origin - inner.position
	_personal_scale = pixels_per_unit
	if not _personal_positions.is_empty() or not _unregistered_positions.is_empty():
		personal_markers.queue_redraw()


func setup_garages(registry: Registry) -> void:
	# The map and phone must also list garages outside the loaded scenery cells.
	places = places.duplicate()
	var garage_tile := places.icon_labels.find("车库")
	for id: String in registry.Garages.LISTINGS:
		var item: Dictionary = registry.Garages.LISTINGS[id]
		var door: Vector2 = item.door
		_garage_indices[id] = places.locations.size()
		places.locations.append(Vector3(door.x, door.y, garage_tile))
		places.place_names.append(item.title)
		places.place_areas.append(item.area)
	legend.set_places(places)
	_sync_garages(registry)
	registry.garages_changed.connect(_sync_garages.bind(registry))


func _sync_garages(registry: Registry) -> void:
	markers.occupied_garages.clear()
	for id: String in _garage_indices:
		var item: Dictionary = registry.Garages.LISTINGS[id]
		var status := "待售"
		if registry.parked.has(id):
			markers.occupied_garages[places.locations[_garage_indices[id]]] = registry.owns(registry.parked[id])
			status = "已存车"
		elif registry.deeds.has(id):
			status = "空车位"
		places.place_areas[_garage_indices[id]] = item.area + " · " + status
	markers.queue_redraw()
	destination_marker.queue_redraw()
	legend.queue_redraw()


func show_garage(id: String, destination: bool) -> void:
	var index := _garage_indices[id]
	if destination:
		legend.destination = index
		legend.destination_changed.emit()
	else:
		toggle()
		legend.locate_index(index)


func set_personal_vehicles(positions: PackedVector2Array, unregistered := PackedVector2Array()) -> void:
	_personal_positions = positions
	_unregistered_positions = unregistered
	personal_markers.queue_redraw()


func _draw_personal_vehicles() -> void:
	if not _world_bounds.has_area():
		return
	_draw_vehicle_locations(_unregistered_positions, PlaceMarkers.UNREGISTERED_CAR)
	_draw_vehicle_locations(_personal_positions, PlaceMarkers.REGISTERED_CAR)


func _draw_vehicle_locations(positions: PackedVector2Array, symbol: Rect2) -> void:
	var clip_size := size - Vector2(4, 4)
	var clip_center := clip_size * 0.5
	var half_size := clip_center - Vector2(8, 8)
	for world_point in positions:
		var point := (world_point - _world_bounds.position) * _personal_scale
		var local := point + personal_markers.position
		if expanded:
			if not Rect2(Vector2.ZERO, clip_size).grow(8).has_point(local):
				continue
		else:
			var delta := local - clip_center
			var divisor := maxf(absf(delta.x) / half_size.x, absf(delta.y) / half_size.y)
			point = clip_center + delta / maxf(1, divisor) - personal_markers.position
		# Keep the player's arrow legible when both markers share a parking spot.
		if (point + personal_markers.position).distance_squared_to(player_dot.position) < 64:
			point.y -= 9
		personal_markers.draw_texture_rect_region(PlaceMarkers.VEHICLE_SYMBOLS,
				Rect2(point - Vector2(5.5, 4.5), Vector2(11, 9)), symbol)


func _on_destination_changed() -> void:
	if _pin_tween:
		_pin_tween.kill()
	destination_marker.scale = Vector2.ONE
	if legend.destination >= 0:
		destination_marker.scale = Vector2.ONE * 1.35
		_pin_tween = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_pin_tween.tween_property(destination_marker, "scale", Vector2.ONE, 0.20)
	destination_marker.queue_redraw()
	surface.queue_redraw()


func _destination_radius() -> float:
	return 11.0 if expanded else 8.0


func _draw_destination() -> void:
	if not places or legend.destination < 0 or legend.destination >= places.locations.size():
		return
	var radius := _destination_radius()
	var diameter := 12.0 if expanded else 9.0
	var location := places.locations[legend.destination]
	destination_marker.draw_circle(Vector2.ZERO, radius, Color("#22363b"))
	destination_marker.draw_arc(Vector2.ZERO, radius - 1.5, 0, TAU, 32, PlaceLegend.DESTINATION_COLOR, 2)
	var atlas := PlaceMarkers.ATLAS if expanded else PlaceMarkers.COMPACT_ATLAS
	markers.draw_badge(destination_marker, Vector2.ZERO, location, diameter, atlas)


func _draw_located_place(anchor: Vector2, title: String, bounds: Rect2) -> void:
	var font := get_theme_default_font()
	if legend.selected_place != legend.destination:
		surface.draw_circle(anchor, 11, Color("#24383c"))
		surface.draw_arc(anchor, 10, 0, TAU, 32, PlaceLegend.LIGHT, 2.0)
	var width := ceilf(font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x) + 12
	var x := clampf(anchor.x - width / 2, bounds.position.x, bounds.end.x - width)
	var y := anchor.y - 32 if anchor.y >= bounds.position.y + 32 else anchor.y + 13
	surface.draw_rect(Rect2(x, y, width, 18), PlaceLegend.BG)
	surface.draw_string(font, Vector2(x + 6, y + 13), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, PlaceLegend.LIGHT)


func _draw_player() -> void:
	if expanded and _ping_progress < 1.0:
		var radius := lerpf(6, 17, _ping_progress)
		player_dot.draw_arc(Vector2.ZERO, radius, 0, TAU, 40, Color("#183e76", 1.0 - _ping_progress), 3, true)
		player_dot.draw_arc(Vector2.ZERO, radius, 0, TAU, 40, Color("#a5d9ff", 1.0 - _ping_progress), 1, true)
	if expanded:
		PlaceLegend.draw_player_dot(player_dot, Vector2.ZERO, 4.5)
	else:
		player_dot.draw_circle(Vector2.ZERO, 3.6, Color("#141318"))
		player_dot.draw_circle(Vector2.ZERO, 3.35, Color("#25232a"))
		player_dot.draw_set_transform(Vector2.ZERO, _heading.angle() + PI / 2)
		player_dot.draw_colored_polygon(PackedVector2Array([
			Vector2(0, -2.65), Vector2(2.25, 1.9), Vector2(0, 1.0), Vector2(-2.25, 1.9)
		]), Color("#fbf8f7"))


func _draw_north() -> void:
	north.draw_circle(Vector2.ZERO, 2.95, Color("#232228"), true, -1, true)
	north.draw_polyline(PackedVector2Array([
		Vector2(-1.05, 1.5), Vector2(-1.05, -1.4), Vector2(1.05, 1.4), Vector2(1.05, -1.5)
	]), Color.WHITE, 0.65, true)

func set_shop_closed(door: Vector2, closed: bool) -> void:
	if not places:
		return
	var closest := Vector3.INF
	var best := 100.0
	for location in places.locations:
		var distance := door.distance_squared_to(Vector2(location.x, location.y))
		if distance < best:
			closest = location
			best = distance
	if closest.is_finite():
		if closed:
			markers.closed_shops[closest] = true
		else:
			markers.closed_shops.erase(closest)
		markers.queue_redraw()
		destination_marker.queue_redraw()
