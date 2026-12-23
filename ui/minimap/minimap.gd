extends Control

signal toggled
signal ride_confirmed(point: Vector2)

const TouchID := preload("res://ui/touch/touch_id.gd")

var ride_picker := false
var _booking_from_map := false
var passenger_lock := false
var land_waypoint := false
var _picked_place := -1
var ride_pin := Vector2.INF
var taxi_location := Vector2.INF
var delivery_order_active := false:
	set(value):
		delivery_order_active = value
		if expanded and not ride_picker:
			get_tree().paused = not value
var courier: Node2D
@onready var courier_marker: Node2D = $MapSurface/MarkerClip/Courier
var land_test: Callable
var _picker_message := ""
var _mouse_origin := Vector2.INF
var _picker_controls := Node2D.new()
var _picker_press := -1
var _picker_finger := -2

enum Zone { SEARCH, PURSUIT, PATROL }
enum MapButton { BACK, DESTINATION, ZOOM_IN, ZOOM_OUT, CLEAR_DESTINATION }
const MANUAL_DESTINATION_LABEL := "手动设置目的地"
const TOUCH_BUTTON := preload("res://ui/touch/hud_button.tres")
const ZONE_COLORS := [Color("#2777d3"), Color("#d14442"), Color("#842f41")]

const Registry := preload("res://vehicles/vehicle_registry.gd")
const MapPlaces := preload("res://ui/minimap/map_places.gd")
const PlaceMarkers := preload("res://ui/minimap/place_markers.gd")
const PlaceLegend := preload("res://ui/minimap/place_legend.gd")
const PHONE_ICONS := preload("res://ui/phone/app_icons.png")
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
@onready var marker_clip: Control = $MapSurface/MarkerClip
@onready var _compact_material: ShaderMaterial = surface.material
@onready var north: Node2D = $MapSurface/North
@onready var markers: PlaceMarkers = $MapSurface/MarkerClip/PlaceClip/Places
@onready var destination_marker: Node2D = $MapSurface/MarkerClip/Destination
@onready var player_dot: Node2D = $MapSurface/MarkerClip/Player
@onready var patrol_countdown: Label = $PatrolCountdown
@onready var frame_rate: Label = $FrameRate

@onready var personal_markers: Node2D = $MapSurface/MarkerClip/PersonalVehicles
var _personal_positions := PackedVector2Array()
var _unregistered_positions := PackedVector2Array()
var _intel_trucks := PackedVector2Array()
var _intel_luxury := PackedVector2Array()
var _garage_indices: Dictionary[String, int] = {}
var _personal_scale := 1.0
var bank_labels: Dictionary[Vector2, String] = {}
@onready var bank_notes: Node2D = $MapSurface/MarkerClip/BankEstimates
var tracked_vehicle: Node2D
var vehicle_waypoint := Vector2.INF
var expanded := false
var _zoom := 1.0:
	set(value):
		if (_zoom == 1.0) != (value == 1.0) or (_zoom == MAX_ZOOM) != (value == MAX_ZOOM):
			_picker_controls.queue_redraw()
		_zoom = value
var _focus_uv := Vector2(0.5, 0.5)
var _fingers: Dictionary[int, Vector2] = {}
var _touch_start := Vector2.ZERO
var _can_tap := false
var _mouse_drag := false
var safe_inset := Vector2.ZERO
var touch_area := Rect2():
	set(value):
		if touch_area != value:
			touch_area = value
			_picker_controls.queue_redraw()
var _compact_offsets: Rect2
var _world_bounds: Rect2
var _texels_per_hud_pixel: float
var _chart_center: Vector2
var _heading := Vector2.DOWN
var _zone_center: Vector2
var _zone_radius := 0.0
var _zone_kind := Zone.SEARCH
var _patrol_seconds := 0
var _zone_tween: Tween
var _zone_reveal := 1.0:
	set(value):
		_zone_reveal = value
		surface.queue_redraw()
var _pin_tween: Tween
var _player_ping: Tween
var _ping_progress := 1.0
var _locate_tween: Tween
var _edge_pan := Vector2.ZERO


func _ready() -> void:
	set_process(false)
	_update_frame_rate()
	_fit_marker_clip()
	add_child(_picker_controls)
	_picker_controls.draw.connect(_draw_picker_controls)
	_picker_controls.hide()


func _update_frame_rate() -> void:
	frame_rate.text = "%d FPS" % Engine.get_frames_per_second()


func _fit_marker_clip() -> void:
	# Compact tracked markers straddle the rim. PlaceClip still masks the chart badges.
	surface.clip_contents = expanded
	marker_clip.clip_contents = expanded
	# Follow the thin compact radar rim or the two-pixel overview frame.
	var inset := Vector2.ONE * (2.0 if expanded else 0.5)
	marker_clip.set_begin(inset)
	marker_clip.set_end(-inset)


func set_patrol_seconds(seconds: int) -> void:
	if seconds == _patrol_seconds:
		return
	_patrol_seconds = seconds
	patrol_countdown.visible = seconds > 0
	if seconds > 0:
		patrol_countdown.text = "%d:%02d" % [floori(seconds / 60.0), seconds % 60]


func set_police_zone(center: Vector2, radius: float, kind: Zone, new_zone := false) -> void:
	if _patrol_seconds > 0 and (kind != Zone.PATROL or radius <= 0.0):
		set_patrol_seconds(0)
	if radius > 0.0 and (_zone_radius <= 0.0 or kind != _zone_kind or new_zone):
		if _zone_tween:
			_zone_tween.kill()
		if DisplayServer.accessibility_should_reduce_animation():
			_zone_reveal = 1.0
		else:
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
	if is_instance_valid(tracked_vehicle) and vehicle_waypoint != tracked_vehicle.global_position:
		vehicle_waypoint = tracked_vehicle.global_position
		destination_marker.queue_redraw()
		surface.queue_redraw()
	legend.player_world_position = world_position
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
	_stop_locating()
	var old := _overview_rect()
	var anchor := (previous - old.position) / old.size
	_zoom = clampf(_zoom * factor, 1.0, MAX_ZOOM)
	if _zoom == 1.0:
		_edge_pan = Vector2.ZERO
	_focus_uv = anchor + (size * 0.5 - current) / _overview_size()
	surface.queue_redraw()


func _map_view_center() -> Vector2:
	var left := legend.panel_right() if legend.visible and not ride_picker else 0.0
	return Vector2((size.x + left) * 0.5, size.y * 0.5)


func _centered_projection(world_position: Vector2, extent: Vector2) -> Rect2:
	var point := (world_position - _world_bounds.position) * (extent.x / _world_bounds.size.x)
	return Rect2(_map_view_center() - point, extent)


func _center_beside_legend(world_position: Vector2, minimum_zoom: float) -> void:
	_stop_locating()
	var start := _overview_rect()
	var target_zoom := maxf(_zoom, minimum_zoom)
	var extent := start.size * (target_zoom / _zoom)
	var target := _centered_projection(world_position, extent)
	if DisplayServer.accessibility_should_reduce_animation() or start.is_equal_approx(target):
		_set_projection(target, target_zoom)
		return
	var start_zoom := _zoom
	_locate_tween = create_tween().set_ignore_time_scale(true)
	_locate_tween.tween_method(func(weight: float):
		_set_projection(Rect2(start.position.lerp(target.position, weight), start.size.lerp(target.size, weight)),
				lerpf(start_zoom, target_zoom, weight)), 0.0, 1.0, 0.22).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


func _set_projection(rect: Rect2, zoom_level: float) -> void:
	_zoom = zoom_level
	_focus_uv = (size * 0.5 - rect.position) / rect.size
	# Allow the ocean beyond the map edge when a legend row locates a coastal address.
	var offset := rect.get_center() - size * 0.5
	var travel := ((rect.size - size + Vector2(4, 4)) * 0.5).max(Vector2.ZERO)
	_edge_pan = offset - offset.clamp(-travel, travel)
	surface.queue_redraw()


func _stop_locating() -> void:
	if _locate_tween:
		_locate_tween.kill()
		_locate_tween = null


func _locate_place(world_position: Vector2) -> void:
	_center_beside_legend(world_position, 6.0)


func _locate_player() -> void:
	_center_beside_legend(_world_bounds.position + _chart_center * world_units_per_hud_pixel, DETAIL_ZOOM)
	if _player_ping:
		_player_ping.kill()
	if DisplayServer.accessibility_should_reduce_animation():
		_set_ping(1.0)
		return
	_set_ping(0.0)
	_player_ping = create_tween()
	_player_ping.tween_method(_set_ping, 0.0, 1.0, 0.36).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _set_ping(progress: float) -> void:
	_ping_progress = progress
	player_dot.queue_redraw()


func _input(event: InputEvent) -> void:
	if not expanded:
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("toggle_map"):
		get_viewport().set_input_as_handled()
		toggle()
		return
	var local := make_input_local(event)
	if _picker_input(local):
		get_viewport().set_input_as_handled()
		return
	if local is InputEventKey:
		var used: bool = legend.visible and local.pressed and legend.step_key(local.keycode, local.echo)
		if used or not get_tree().paused:
			get_viewport().set_input_as_handled()
		return
	if not (local is InputEventMouse or local is InputEventScreenTouch or local is InputEventScreenDrag or local is InputEventGesture):
		return
	var point: Vector2 = local.position - legend.position
	if local is InputEventScreenTouch:
		var finger := TouchID.from_index(local.index)
		var on_legend := legend.visible and not _fingers.has(finger)
		if on_legend and legend.pointer(finger, point, local.pressed, local.canceled):
			_can_tap = false
		else:
			_touch_contact(local)
	elif local is InputEventScreenDrag:
		if not legend.dragging(TouchID.from_index(local.index), point):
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
					if local.pressed:
						_stop_locating()
						_mouse_origin = local.position
					elif ride_picker and _mouse_drag and _mouse_origin.distance_to(local.position) <= TAP_SLOP:
						_pick_land(local.position)
					_mouse_drag = local.pressed
	elif local is InputEventMouseMotion:
		if not legend.dragging(-1, point):
			if _mouse_drag and local.button_mask & MOUSE_BUTTON_MASK_LEFT:
				if not ride_picker or local.position.distance_to(_mouse_origin) > TAP_SLOP:
					_mouse_origin = Vector2.INF
					_navigate(local.position - local.relative, local.position, 1.0)
			elif legend.visible:
				legend.hover(point)
	else:
		return
	get_viewport().set_input_as_handled()


func _touch_contact(event: InputEventScreenTouch) -> void:
	var id := TouchID.from_index(event.index)
	if event.pressed and not event.canceled:
		_stop_locating()
		_can_tap = _fingers.is_empty() and _picker_finger == -2
		_touch_start = event.position
		_fingers[id] = event.position
	elif _fingers.has(id):
		_fingers.erase(id)
		if _can_tap and _fingers.is_empty() and not event.canceled and _touch_start.distance_to(event.position) <= TAP_SLOP:
			if ride_picker:
				_pick_land(event.position)
			else:
				toggle()
		_can_tap = false


func _touch_motion(event: InputEventScreenDrag) -> void:
	var id := TouchID.from_index(event.index)
	if not _fingers.has(id):
		return
	var previous := _fingers[id]
	_fingers[id] = event.position
	if _fingers.size() == 1:
		if _can_tap:
			if _touch_start.distance_to(event.position) <= TAP_SLOP:
				return
			_can_tap = false
			previous = _touch_start
		_navigate(previous, event.position, 1.0)
	elif _fingers.size() == 2:
		for finger in _fingers:
			if finger != id:
				var other := _fingers[finger]
				var before := previous.distance_to(other)
				var after := event.position.distance_to(other)
				if minf(before, after) >= 2.0:
					_navigate((previous + other) * 0.5, (event.position + other) * 0.5, after / before)


func _clear_gesture() -> void:
	_stop_locating()
	if _picker_press >= 0:
		_picker_controls.queue_redraw()
	if is_instance_valid(legend):
		legend.cancel_pointer()
	_picker_press = -1
	_picker_finger = -2
	_fingers.clear()
	_can_tap = false
	_mouse_drag = false


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_WINDOW_FOCUS_OUT]:
		_clear_gesture()


func toggle(opening_touch: InputEventScreenTouch = null) -> void:
	if passenger_lock or not _world_bounds.has_area():
		return
	if get_tree().paused and not expanded:
		return

	_clear_gesture()
	expanded = not expanded
	_fit_marker_clip()
	_edge_pan = Vector2.ZERO
	if _player_ping:
		_player_ping.kill()
		_set_ping(1.0)
	north.visible = not expanded
	frame_rate.visible = not expanded
	surface.material = null if expanded else _compact_material
	player_dot.queue_redraw()
	if expanded:
		_compact_offsets = Rect2(offset_left, offset_top, size.x, size.y)
		set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		legend.open(places, safe_inset + Vector2(8, 8))
		_zoom = DETAIL_ZOOM
		_set_projection(_centered_projection(legend.player_world_position, _overview_size()), _zoom)
		_picker_controls.show()
		_picker_controls.queue_redraw()
		if opening_touch:
			_fingers[TouchID.from_index(opening_touch.index)] = make_input_local(opening_touch).position
	else:
		if _pin_tween:
			_pin_tween.kill()
			destination_marker.scale = Vector2.ONE
		ride_picker = false
		ride_pin = Vector2.INF
		_picker_controls.hide()
		legend.close()
		set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
		offset_left = _compact_offsets.position.x
		offset_top = _compact_offsets.position.y
		offset_right = _compact_offsets.end.x
		offset_bottom = _compact_offsets.end.y
	z_index = 1 if expanded else 0
	get_tree().paused = expanded and (ride_picker or not delivery_order_active)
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
	var inner := marker_clip.get_rect()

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
	var index := _picked_place if ride_picker else legend.selected_place
	if expanded and index >= 0:
		var location := places.locations[index]
		var anchor := map_origin + (Vector2(location.x, location.y) - _world_bounds.position) * pixels_per_unit
		if inner.grow(-10).has_point(anchor):
			_draw_located_place(anchor, places.place_names[index], inner)
	markers.position = map_origin - inner.position
	var displayed := places
	var marker_scale := 1.0
	var style := PlaceMarkers.Style.COMPACT_BADGES
	if expanded:
		if not ride_picker and legend.filtered_places:
			displayed = legend.filtered_places
		var cluster_places := displayed == places and _zoom < DETAIL_ZOOM and not _manual_picker_active()
		style = PlaceMarkers.Style.DOTS if cluster_places else PlaceMarkers.Style.DETAIL_BADGES
		var level := 1.0
		for stop: float in MARKER_LEVELS:
			if stop > _zoom:
				break
			level = stop
		marker_scale = _zoom / level
	markers.scale = Vector2.ONE * marker_scale
	var destination := Vector3.INF
	if ride_picker:
		if ride_pin.is_finite():
			destination = Vector3(ride_pin.x, ride_pin.y, -1)
	elif vehicle_waypoint.is_finite():
		destination = Vector3(vehicle_waypoint.x, vehicle_waypoint.y, -1)
	elif legend.destination >= 0 and places and legend.destination < places.locations.size():
		destination = places.locations[legend.destination]
	destination_marker.visible = destination.is_finite()
	if destination_marker.visible:
		var projected := map_origin + (Vector2(destination.x, destination.y) - _world_bounds.position) * pixels_per_unit
		var bounds := inner.grow(-_destination_radius()) if expanded else inner
		var clearance := Vector2.ZERO if expanded else Vector2.ONE * _destination_radius()
		destination_marker.position = _pin_to_edge(projected, bounds, clearance) - inner.position
	bank_notes.visible = expanded
	if expanded:
		bank_notes.queue_redraw()
	var place_destination := destination
	if _manual_picker_active() or (vehicle_waypoint.is_finite() and not (ride_picker or land_waypoint)):
		place_destination = Vector3.INF
	if not expanded:
		markers.set_compact_window(Rect2(-markers.position, marker_clip.size))
	markers.project(displayed, _world_bounds.position, pixels_per_unit / marker_scale, style, place_destination)
	player_dot.position = center - inner.position
	personal_markers.position = map_origin - inner.position
	_personal_scale = pixels_per_unit
	if is_instance_valid(courier):
		_position_courier()
	if taxi_location.is_finite() or not (_personal_positions.is_empty() and _unregistered_positions.is_empty() and _intel_trucks.is_empty() and _intel_luxury.is_empty()):
		personal_markers.queue_redraw()


func setup_garages(registry: Registry) -> void:
	# The map and phone must also list garages outside the loaded scenery cells.
	places = places.duplicate()
	markers.overview_badges.clear()
	var contact_tile := places.icon_labels.find("接头地点")
	for place in places.locations:
		if int(place.z) == contact_tile:
			places.hidden_contacts[place] = true
	var garage_tile := places.icon_labels.find("车库")
	for id: String in registry.Garages.properties:
		var item: Dictionary = registry.Garages.properties[id]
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
	var owned := PackedInt32Array()
	for id: String in _garage_indices:
		var item: Dictionary = registry.Garages.properties[id]
		var status := "领取宝马解锁" if id == Registry.Garages.CSL else "待售"
		var index := _garage_indices[id]
		if registry.deeds.has(id):
			owned.append(index)
			markers.overview_badges[places.locations[index]] = true
			status = "空车位"
		else:
			markers.overview_badges.erase(places.locations[index])
		if registry.parked.has(id):
			markers.occupied_garages[places.locations[index]] = registry.owns(registry.parked[id])
			status = "已存车"
		places.place_areas[index] = item.area + " · " + status
	markers.queue_redraw()
	destination_marker.queue_redraw()
	legend.set_owned_garages(owned)
	legend.queue_redraw()


func place_preview(index: int, extent: Vector2) -> AtlasTexture:
	var place := places.locations[index]
	return world_preview(Vector2(place.x, place.y), extent)


func world_preview(at: Vector2, extent: Vector2) -> AtlasTexture:
	var uv := (at - _world_bounds.position) / _world_bounds.size
	var preview := AtlasTexture.new()
	preview.atlas = chart
	preview.region = Rect2((uv * chart.get_size() - extent * 0.5).round(), extent)
	preview.filter_clip = true
	return preview


func reveal_contact(index: int) -> void:
	var place := places.locations[index]
	if places.hidden_contacts.erase(place):
		markers.overview_badges[place] = true
		legend.reveal_contact(int(place.z))
		markers.invalidate_layout()


func set_place_destination(index: int) -> void:
	if index != -1 and (not places or index < 0 or index >= places.locations.size() or places.hidden_contacts.has(places.locations[index])):
		return
	legend.destination = index
	legend.destination_changed.emit()


func show_garage(id: String, destination: bool) -> void:
	var index := _garage_indices[id]
	if destination:
		set_place_destination(index)
	else:
		toggle()
		legend.locate_index(index)


func set_personal_vehicles(positions: PackedVector2Array, unregistered := PackedVector2Array()) -> void:
	_personal_positions = positions
	_unregistered_positions = unregistered
	personal_markers.queue_redraw()


func set_intel_vehicles(trucks: PackedVector2Array, luxury: PackedVector2Array) -> void:
	_intel_trucks = trucks
	_intel_luxury = luxury
	personal_markers.queue_redraw()


func _draw_personal_vehicles() -> void:
	if not _world_bounds.has_area():
		return
	_draw_vehicle_locations(_unregistered_positions, PlaceMarkers.UNREGISTERED_CAR)
	_draw_vehicle_locations(_personal_positions, PlaceMarkers.REGISTERED_CAR)
	if taxi_location.is_finite():
		var cell := PHONE_ICONS.get_height()
		_draw_vehicle_locations(PackedVector2Array([taxi_location]), Rect2(5 * cell, 0, cell, cell), Color("#80dfc1"), PHONE_ICONS)
	_draw_vehicle_locations(_intel_trucks, Rect2(), Color("#93dfa1"))
	_draw_vehicle_locations(_intel_luxury, Rect2(0, 0, 22, 18), Color("#f6c67a"))


static func _pin_to_edge(point: Vector2, bounds: Rect2, corner_clearance: Vector2) -> Vector2:
	var center := bounds.get_center()
	var offset := point - center
	var ratio := offset.abs() / (bounds.size * 0.5)
	var divisor := maxf(ratio.x, ratio.y)
	if divisor <= 1.0:
		return point
	var edge := center + offset / divisor
	# Keep a diagonal marker astride one edge as it approaches a corner.
	if ratio.x >= ratio.y:
		edge.y = clampf(edge.y, bounds.position.y + corner_clearance.y, bounds.end.y - corner_clearance.y)
	else:
		edge.x = clampf(edge.x, bounds.position.x + corner_clearance.x, bounds.end.x - corner_clearance.x)
	return edge


func _draw_vehicle_locations(positions: PackedVector2Array, symbol: Rect2,
		highlight := Color.TRANSPARENT, atlas := PlaceMarkers.VEHICLE_SYMBOLS) -> void:
	var bounds := Rect2(Vector2.ZERO, marker_clip.size)
	var branded := atlas == PHONE_ICONS
	var extent := Vector2(12, 12) if branded else Vector2(11, 9)
	var clearance := Vector2(8, 8) if highlight.a > 0 else extent * 0.5
	for world_point in positions:
		var point := (world_point - _world_bounds.position) * _personal_scale
		var local := point + personal_markers.position
		if expanded:
			if not bounds.grow(8).has_point(local):
				continue
		else:
			point = _pin_to_edge(local, bounds, clearance) - personal_markers.position
		if highlight.a > 0:
			personal_markers.draw_circle(point, 8, Color("#233733"))
			personal_markers.draw_arc(point, 7, 0, TAU, 24, highlight, 1.5)
			if not symbol.has_area():
				personal_markers.draw_string(get_theme_default_font(), point + Vector2(-5, 4), "$", HORIZONTAL_ALIGNMENT_CENTER, 10, 12, highlight)
				continue
		var tint := highlight if highlight.a > 0 and not branded else Color.WHITE
		personal_markers.draw_texture_rect_region(atlas, Rect2(point - extent * 0.5, extent), symbol, tint)


func mark_vehicle(position_on_map: Vector2) -> void:
	legend.destination = -1
	legend.destination_changed.emit()
	vehicle_waypoint = position_on_map


func track_vehicle(vehicle: Node2D) -> void:
	mark_vehicle(vehicle.global_position)
	tracked_vehicle = vehicle


func mark_land(at: Vector2) -> void:
	mark_vehicle(at)
	land_waypoint = true


func _on_destination_changed() -> void:
	tracked_vehicle = null
	land_waypoint = false
	vehicle_waypoint = Vector2.INF
	_picker_controls.queue_redraw()
	legend.queue_redraw()
	if _pin_tween:
		_pin_tween.kill()
	destination_marker.scale = Vector2.ONE
	if legend.destination >= 0 and not DisplayServer.accessibility_should_reduce_animation():
		destination_marker.scale = Vector2.ONE * (1.35 if expanded else 0.8)
		_pin_tween = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_pin_tween.tween_property(destination_marker, "scale", Vector2.ONE, 0.20)
	destination_marker.queue_redraw()
	surface.queue_redraw()


func _destination_radius() -> float:
	return 11.0 if expanded else 8.0


func _draw_destination() -> void:
	if not ride_picker and not vehicle_waypoint.is_finite() and (not places or legend.destination < 0 or legend.destination >= places.locations.size()):
		return
	var radius := _destination_radius()
	var diameter := 12.0 if expanded else 9.0
	destination_marker.draw_circle(Vector2.ZERO, radius, Color("#22363b"))
	destination_marker.draw_arc(Vector2.ZERO, radius - 1.5, 0, TAU, 32, PlaceLegend.DESTINATION_COLOR, 2)
	if ride_picker and _picked_place >= 0:
		markers.draw_badge(destination_marker, Vector2.ZERO, places.locations[_picked_place], diameter, PlaceMarkers.ATLAS)
	elif ride_picker or land_waypoint:
		destination_marker.draw_circle(Vector2.ZERO, 3, PlaceLegend.DESTINATION_COLOR)
	elif vehicle_waypoint.is_finite():
		destination_marker.draw_texture_rect_region(PlaceMarkers.VEHICLE_SYMBOLS, Rect2(-6,-5,12,10), PlaceMarkers.REGISTERED_CAR)
	else:
		var atlas := PlaceMarkers.ATLAS if expanded else PlaceMarkers.COMPACT_ATLAS
		markers.draw_badge(destination_marker, Vector2.ZERO, places.locations[legend.destination], diameter, atlas)


func _bank_label_at(address: Vector2) -> String:
	if not expanded:
		return ""
	var label: String = bank_labels.get(address, "")
	if label.begins_with("$"):
		if legend.selected_place < 0:
			return ""
		var place := places.locations[legend.selected_place]
		if Vector2(place.x, place.y) != address:
			return ""
	return label


func _draw_bank_estimates() -> void:
	if not expanded or not places:
		return
	var bounds := Rect2(Vector2.ZERO, size - Vector2(4, 4))
	var chart_rect := _overview_rect()
	var scale_factor := chart_rect.size / _world_bounds.size
	var font := get_theme_default_font()
	var occupied: Array[Rect2] = []
	var centers: Dictionary[Vector2, Vector2] = {}
	var tile := places.icon_labels.find("银行")
	for address: Vector2 in bank_labels:
		if legend.filtered_places and not legend.filtered_places.locations.has(Vector3(address.x, address.y, tile)):
			continue
		var center := (chart_rect.position - Vector2(2, 2) + (address - _world_bounds.position) * scale_factor).round()
		if bounds.has_point(center):
			centers[address] = center
			if not legend.filtered_places and _zoom < DETAIL_ZOOM and not _manual_picker_active():
				markers.draw_badge(bank_notes, center, Vector3(address.x, address.y, tile), 10, PlaceMarkers.ATLAS)
			occupied.append(Rect2(center - Vector2(5, 5), Vector2(10, 10)))
	for address: Vector2 in centers:
		var center := centers[address]
		var label := _bank_label_at(address)
		if label.is_empty():
			continue
		var extent := Vector2(ceilf(font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x) + 6, 13)
		var offsets := [Vector2(8, 1), Vector2(-extent.x - 8, 1), Vector2(8, -extent.y - 2),
				Vector2(-extent.x - 8, -extent.y - 2), Vector2(-extent.x / 2, 9)]
		for offset: Vector2 in offsets:
			var rect := Rect2((center + offset).clamp(Vector2.ZERO, bounds.size - extent).round(), extent)
			if occupied.any(func(other: Rect2): return rect.intersects(other)):
				continue
			occupied.append(rect)
			var ink := Color("#a6e7a8") if label.begins_with("$") else PlaceLegend.LIGHT
			bank_notes.draw_line(center, center.clamp(rect.position, rect.end), ink, 1)
			bank_notes.draw_rect(rect, PlaceLegend.BG)
			bank_notes.draw_string(font, rect.position + Vector2(3, 10), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, ink)
			break


func _draw_located_place(anchor: Vector2, title: String, bounds: Rect2) -> void:
	var font := get_theme_default_font()
	if not ride_picker and legend.selected_place != legend.destination:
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
	PlaceLegend.draw_player_arrow(player_dot, Vector2.ZERO, _heading.angle() + PI / 2, 1.25 if expanded else 1.0)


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


func waypoint() -> Vector2:
	if vehicle_waypoint.is_finite():
		return vehicle_waypoint
	if places and legend.destination >= 0 and legend.destination < places.locations.size():
		var loc := places.locations[legend.destination]
		return Vector2(loc.x, loc.y)
	return Vector2.INF


func track_courier(rider: Node2D) -> void:
	courier = rider
	courier_marker.visible = is_instance_valid(rider)
	set_process(courier_marker.visible)
	if courier_marker.visible:
		_position_courier()


func _process(_delta: float) -> void:
	if is_instance_valid(courier):
		_position_courier()
	else:
		track_courier(null)


func _position_courier() -> void:
	var point := personal_markers.position + (courier.global_position - _world_bounds.position) * _personal_scale
	if not expanded:
		var bounds := Rect2(Vector2(7, 14), marker_clip.size - Vector2(14, 16))
		point = _pin_to_edge(point, bounds, Vector2.ZERO)
	courier_marker.position = point


func _draw_courier() -> void:
	# Keep the bag above its street position so the player arrow stays visible at handoff.
	courier_marker.draw_circle(Vector2(0, -7), 7, Color("#423624"))
	courier_marker.draw_line(Vector2(0, -2), Vector2.ZERO, Color("#423624"), 2)
	var cell := PHONE_ICONS.get_height()
	courier_marker.draw_texture_rect_region(PHONE_ICONS, Rect2(-6, -13, 12, 12), Rect2(8 * cell, 0, cell, cell))


func show_courier() -> void:
	if not expanded:
		toggle()
	if expanded and is_instance_valid(courier):
		_center_beside_legend(courier.global_position, 6.0)


func set_taxi_location(at: Vector2) -> void:
	if at == taxi_location:
		return
	taxi_location = at
	personal_markers.queue_redraw()


func choose_ride_destination(book := true) -> void:
	_stop_locating()
	_booking_from_map = book
	ride_picker = true
	if expanded:
		get_tree().paused = true
	else:
		toggle()
	ride_pin = Vector2.INF
	_picked_place = -1
	_picker_message = "点地图选目的地"
	legend.hide()
	_picker_controls.show()
	_picker_controls.queue_redraw()
	destination_marker.queue_redraw()
	surface.queue_redraw()


func _manual_picker_active() -> bool:
	return ride_picker and not _booking_from_map


func _pick_land(point: Vector2, pick_badge := true) -> void:
	_picked_place = -1
	if pick_badge and _manual_picker_active() and places and marker_clip.get_rect().has_point(point):
		var badge := markers.detail_badge_at(markers.to_local(get_global_transform() * point))
		if badge.is_finite():
			_picked_place = places.locations.find(badge)
	var rect := _overview_rect()
	var at := _world_bounds.position + (point - rect.position) / rect.size * _world_bounds.size
	var valid := rect.has_point(point) and land_test.is_valid() and bool(land_test.call(at))
	if _picked_place >= 0:
		var place := places.locations[_picked_place]
		at = Vector2(place.x, place.y)
		valid = true
	ride_pin = at if valid else Vector2.INF
	_picker_message = ("确认打车" if _booking_from_map else MANUAL_DESTINATION_LABEL) if valid else "请换个位置"
	_picker_controls.queue_redraw()
	surface.queue_redraw()
	destination_marker.queue_redraw()


func _picker_button(id: int) -> Rect2:
	if id in [MapButton.ZOOM_IN, MapButton.ZOOM_OUT]:
		if not touch_area.has_area():
			return Rect2()
		var top := touch_area.get_center().y - 34.0 if id == MapButton.ZOOM_IN else touch_area.get_center().y + 2.0
		return Rect2(Vector2(touch_area.end.x - 41.0, top).round(), Vector2(32, 32))
	var end := (touch_area.end if touch_area.has_area() else size - safe_inset) - Vector2(9, 9)
	var primary := Rect2(end - Vector2(91, 24), Vector2(91, 24))
	if id == MapButton.CLEAR_DESTINATION:
		if ride_picker or not waypoint().is_finite():
			return Rect2()
		return Rect2(primary.position - Vector2(75, 0), Vector2(71, 24)) if land_test.is_valid() else primary
	if not land_test.is_valid() or (id == MapButton.BACK and not ride_picker):
		return Rect2()
	if id == MapButton.BACK:
		return Rect2(primary.position - Vector2(56, 0), Vector2(52, 24))
	return primary


func _step_zoom(increase: bool) -> void:
	var target := _zoom
	for level: float in MARKER_LEVELS:
		if is_equal_approx(level, _zoom):
			continue
		if increase and level > _zoom:
			target = level
			break
		if not increase and level < _zoom:
			target = level
	if target != _zoom:
		var center := _map_view_center()
		_navigate(center, center, target / _zoom)


func _picker_input(event: InputEvent) -> bool:
	if ride_picker:
		var shift := Vector2.ZERO
		for action in ["ui_left", "ui_right", "ui_up", "ui_down"]:
			if event.is_action_pressed(action, true):
				shift = {"ui_left": Vector2.LEFT, "ui_right": Vector2.RIGHT, "ui_up": Vector2.UP, "ui_down": Vector2.DOWN}[action]
				break
		if shift != Vector2.ZERO:
			var rect := _overview_rect()
			var start := ride_pin if ride_pin.is_finite() else legend.player_world_position
			var point := rect.position + (start - _world_bounds.position) / _world_bounds.size * rect.size
			_pick_land(point + shift * 3.0, false)
			return true
	if ride_picker and event.is_action_pressed("ui_accept"):
		_confirm_ride()
		return true
	if event is InputEventScreenDrag or event is InputEventMouseMotion:
		var moving: int = TouchID.from_index(event.index) if event is InputEventScreenDrag else -1
		if moving != _picker_finger:
			return false
		if _picker_press >= 0 and not _picker_button(_picker_press).has_point(event.position):
			_picker_press = -1
			_picker_controls.queue_redraw()
		return true
	if not (event is InputEventScreenTouch or (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT)):
		return false
	var finger: int = TouchID.from_index(event.index) if event is InputEventScreenTouch else -1
	var hit := -1
	for id in MapButton.size():
		if _picker_button(id).has_point(event.position):
			hit = id
			break
	if event.pressed and not event.canceled and hit >= 0:
		_can_tap = false
		if _picker_finger != -2:
			return true
		_picker_finger = finger
		_picker_press = hit
		_picker_controls.queue_redraw()
		return true
	if (not event.pressed or event.canceled) and _picker_finger == finger:
		var match_button: bool = hit >= 0 and hit == _picker_press and not event.canceled
		_picker_finger = -2
		_picker_press = -1
		_picker_controls.queue_redraw()
		if match_button:
			if hit in [MapButton.ZOOM_IN, MapButton.ZOOM_OUT]:
				_step_zoom(hit == MapButton.ZOOM_IN)
			elif hit == MapButton.CLEAR_DESTINATION:
				set_place_destination(-1)
			elif not ride_picker:
				choose_ride_destination(false)
			elif hit == 0:
				toggle()
			else:
				_confirm_ride()
		return true
	return false


func _confirm_ride() -> void:
	if ride_pin.is_finite():
		if _booking_from_map:
			ride_confirmed.emit(ride_pin)
		else:
			if _picked_place >= 0:
				set_place_destination(_picked_place)
			else:
					mark_land(ride_pin)
			toggle()


func _draw_picker_controls() -> void:
	for id in MapButton.size():
		var rect := _picker_button(id)
		if not rect.has_area():
			continue
		if id in [MapButton.ZOOM_IN, MapButton.ZOOM_OUT]:
			var plus := id == MapButton.ZOOM_IN
			var enabled := _zoom < MAX_ZOOM if plus else _zoom > 1.0
			var ink := Color.WHITE if enabled else Color.DARK_GRAY
			var center := rect.get_center()
			_picker_controls.draw_style_box(TOUCH_BUTTON, rect)
			if enabled and _picker_press == id:
				_picker_controls.draw_rect(rect.grow(-1), Color(1, 1, 1, 0.2))
			_picker_controls.draw_rect(Rect2(center - Vector2(6, 1), Vector2(12, 2)), ink)
			if plus:
				_picker_controls.draw_rect(Rect2(center - Vector2(1, 6), Vector2(2, 12)), ink)
			continue
		var label := "返回"
		if id == MapButton.DESTINATION:
			label = _picker_message if ride_picker else MANUAL_DESTINATION_LABEL
		elif id == MapButton.CLEAR_DESTINATION:
			label = "取消目的地"
		var active := id == MapButton.DESTINATION and ride_pin.is_finite()
		var fill := Color("#e465a7") if active else Color("#23212b")
		_picker_controls.draw_rect(rect, fill.lightened(0.22) if _picker_press == id else fill)
		_picker_controls.draw_string(get_theme_default_font(), rect.position + Vector2(0, 16),
				label, HORIZONTAL_ALIGNMENT_CENTER,
				rect.size.x, 10, Color("#201b28") if active else Color.WHITE)
