extends Control

signal destination_changed
signal filter_changed
signal player_location_requested
signal place_located(world_position: Vector2)

const Places := preload("res://ui/minimap/map_places.gd")
const Markers := preload("res://ui/minimap/place_markers.gd")
const SYMBOLS := preload("res://ui/minimap/legend_symbols.png")
const PLAYER := Vector2i(-1, -1)
const OUTSIDE := Vector2i(-2, -2)
const HEADER := Vector2i(-6, -1)
# Distinct hit targets for the store list and its footer.
const STORE_ROW := -3
const PAGE_BUTTON := -4
const DESTINATION_BUTTON := -5
const DESTINATION_COLOR := Color("#79dace")
const PAGE_SIZE := 6
const STORE_WIDTH := 150
const ROW := 26
const PANEL_WIDTH := 113
const BG := Color("#202531f5")
const ACTIVE := Color("#ece8dc")
const DARK := Color("#222730")
const LIGHT := Color("#f1eee5")
const ACCENT := Color("#dd96ae")

static var _player_arrow := PackedVector2Array([
	Vector2(0, -2.65), Vector2(2.25, 1.9), Vector2(0, 1.0), Vector2(-2.25, 1.9)
])

var destination := -1
var selected_place := -1
var player_world_position := Vector2.ZERO
var filtered_places: Places
var _places: Places
var _groups: Array[String] = []
var _tiles: Array[PackedInt32Array] = []
var _counts := PackedInt32Array()
var _personal_tiles := PackedInt32Array()
var _garage_tile := -1
var _owned_garages := PackedInt32Array()
var _selection := PLAYER
var _stores: Array[int] = []
var _page := 0
var _swiping_stores := false
var _pressed := OUTSIDE
var _pointer := -2
var _start := Vector2.ZERO
var _hover_rect := Rect2()
var _press_rect := Rect2()
var _rail_y := 0.0
var _content_offset := Vector2.ZERO
var _settled := 1.0
var _transition: Tween


func open(places: Places, inset: Vector2) -> void:
	position = inset.max(Vector2(8, 8))
	set_places(places)
	visible = not (_groups.is_empty() and _personal_tiles.is_empty())
	_rail_y = 0.0
	_select(PLAYER)


func set_places(places: Places) -> void:
	if places != _places:
		_places = places
		destination = -1
		destination_changed.emit()
		_groups.clear()
		_tiles.clear()
		_counts.clear()
		_personal_tiles.clear()
		_owned_garages.clear()
		_garage_tile = -1
		if places:
			var contact_tile := places.icon_labels.find("接头地点")
			_garage_tile = places.icon_labels.find("车库")
			_counts.resize(places.icon_labels.size())
			for place in places.locations:
				if places.hidden_contacts.has(place):
					continue
				_counts[int(place.z)] += 1
			for tile in _counts.size():
				if _counts[tile] == 0:
					continue
				if tile == contact_tile:
					_personal_tiles.append(tile)
					continue
				var group := places.icon_groups[tile]
				if not _groups.has(group):
					_groups.append(group)
					_tiles.append(PackedInt32Array())
				_tiles[_groups.find(group)].append(tile)

			if _garage_tile >= 0:
				_personal_tiles.append(_garage_tile)


func reveal_contact(tile: int) -> void:
	if _counts[tile] == 0:
		_personal_tiles.insert(0, tile)
	_counts[tile] += 1
	if visible and _selection.y == tile:
		_select(_selection)
	queue_redraw()


func set_owned_garages(indices: PackedInt32Array) -> void:
	if _owned_garages == indices:
		return
	_owned_garages = indices
	if visible and selected_place >= 0:
		if int(_places.locations[selected_place].z) == _garage_tile:
			locate_index(selected_place)
	elif visible:
		_select(_selection)
	else:
		queue_redraw()


func _entries(group: int) -> PackedInt32Array:
	return _personal_tiles if group == PLAYER.x else _tiles[group]


func _entry_label(group: int, tile: int) -> String:
	return "我的车库" if group == PLAYER.x and tile == _garage_tile else _places.icon_labels[tile]


func _entry_count(group: int, tile: int) -> int:
	if tile == _garage_tile:
		return _owned_garages.size() if group == PLAYER.x else _counts[tile] - _owned_garages.size()
	return _counts[tile]


func locate_index(index: int) -> void:
	if _places.hidden_contacts.has(_places.locations[index]):
		return
	var tile := int(_places.locations[index].z)
	var group := PLAYER.x
	if not _personal_tiles.has(tile) or (tile == _garage_tile and not _owned_garages.has(index)):
		group = _groups.find(_places.icon_groups[tile])
	_select(Vector2i(group, tile))
	_locate(_stores.find(index))


func close() -> void:
	hide()
	cancel_pointer()
	_hover_rect = Rect2()
	if _transition:
		_transition.kill()


# Animate the ink inside each row. Input and map filters use their final layout immediately.
func _animate(shift: Vector2) -> void:
	if _transition:
		_transition.kill()
	_hover_rect = Rect2()
	if not visible:
		return
	if DisplayServer.accessibility_should_reduce_animation():
		_paint_step(1.0, _rail_y, shift)
		return
	_transition = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_paint_step(0.0, _rail_y, shift)
	_transition.tween_method(_paint_step.bind(_rail_y, shift), 0.0, 1.0, 0.17)


func _paint_step(t: float, start_y: float, shift: Vector2) -> void:
	_settled = t
	_rail_y = lerpf(start_y, (_selection.x + 1) * ROW, t)
	_content_offset = (shift * (1.0 - t)).round()
	queue_redraw()


func _locate_player() -> void:
	_select(PLAYER)
	player_location_requested.emit()


func panel_right() -> float:
	return position.x + _panel().end.x


func _select(target: Vector2i, open_stores := true) -> void:
	var going_back := not _stores.is_empty() or target == PLAYER
	_selection = target
	selected_place = -1
	_stores.clear()
	_page = 0
	filtered_places = null
	if target != PLAYER:
		filtered_places = Places.new()
		var locations := PackedVector3Array()
		var named := _places.place_names.size() == _places.locations.size() and _places.place_areas.size() == _places.locations.size()
		for index in _places.locations.size():
			var place := _places.locations[index]
			if _places.hidden_contacts.has(place):
				continue
			var tile := int(place.z)
			if tile == _garage_tile and _owned_garages.has(index) != (target.x == PLAYER.x):
				continue
			if tile == target.y or (target.y < 0 and _entries(target.x).has(tile)):
				locations.append(place)
				if open_stores and named and tile == target.y:
					_stores.append(index)
		_stores.sort_custom(_store_before)
		filtered_places.locations = locations
	_animate(Vector2.LEFT * 5 if going_back else Vector2.RIGHT * 5)
	filter_changed.emit()


func _store_before(a: int, b: int) -> bool:
	var location_a := _places.locations[a]
	var location_b := _places.locations[b]
	var distance_a := player_world_position.distance_squared_to(Vector2(location_a.x, location_a.y))
	var distance_b := player_world_position.distance_squared_to(Vector2(location_b.x, location_b.y))
	if distance_a != distance_b:
		return distance_a < distance_b
	if _places.place_names[a] == _places.place_names[b]:
		return _places.place_areas[a].naturalnocasecmp_to(_places.place_areas[b]) < 0
	return _places.place_names[a].naturalnocasecmp_to(_places.place_names[b]) < 0


func _locate(row: int) -> void:
	var previous_page := _page
	selected_place = _stores[row]
	_page = row / PAGE_SIZE
	var location := _places.locations[selected_place]
	filtered_places = Places.new()
	filtered_places.locations = PackedVector3Array([location])
	place_located.emit(Vector2(location.x, location.y))
	filter_changed.emit()
	_animate(Vector2.DOWN * 4 * signi(_page - previous_page))


func _turn_page(direction: int) -> void:
	var next := clampi(_page + direction, 0, (_stores.size() - 1) / PAGE_SIZE)
	if next != _page:
		_page = next
		_animate(Vector2.DOWN * 4 * direction)


func scroll_stores(point: Vector2, direction: int) -> bool:
	if _stores.is_empty() or not _panel().has_point(point) or _hit(point) == HEADER:
		return false
	_turn_page(direction)
	return true


func _panel() -> Rect2:
	var rows := 1
	var width := PANEL_WIDTH
	if not _stores.is_empty():
		width = STORE_WIDTH
		rows += mini(PAGE_SIZE, _stores.size()) + int(_stores.size() > PAGE_SIZE)
	else:
		rows += _entries(_selection.x).size()
	var top := mini((_selection.x + 1) * ROW, (_groups.size() + 1 - rows) * ROW)
	return Rect2(ROW + 2, maxi(0, top), width, rows * ROW)


func _destination_button() -> Rect2:
	if selected_place < 0 or _stores.find(selected_place) / PAGE_SIZE != _page:
		return Rect2()
	var panel := _panel()
	return Rect2(panel.position.x, panel.end.y + 2, panel.size.x, ROW)


func _toggle_destination() -> void:
	destination = -1 if destination == selected_place else selected_place
	destination_changed.emit()
	_animate(Vector2.ZERO)


func _hit(point: Vector2) -> Vector2i:
	if Rect2(0, 0, ROW, ROW * (_groups.size() + 1)).has_point(point):
		return Vector2i(floori(point.y / ROW) - 1, -1)
	if _destination_button().has_point(point):
		return Vector2i(DESTINATION_BUTTON, selected_place)
	var panel := _panel()
	if panel.has_point(point):
		var row := floori((point.y - panel.position.y) / ROW)
		if row == 0:
			return PLAYER if _selection.x == PLAYER.x and _stores.is_empty() else HEADER
		if not _stores.is_empty():
			if row == PAGE_SIZE + 1:
				return Vector2i(PAGE_BUTTON, -1 if point.x < panel.get_center().x else 1)
			var index := _page * PAGE_SIZE + row - 1
			return Vector2i(STORE_ROW, index if index < _stores.size() else -1)
		return Vector2i(_selection.x, _entries(_selection.x)[row - 1])
	return OUTSIDE


func _cell_at(point: Vector2) -> Rect2:
	var hit := _hit(point)
	if hit == OUTSIDE or hit == HEADER or (hit.x == STORE_ROW and hit.y < 0):
		return Rect2()
	if hit.x == DESTINATION_BUTTON:
		return _destination_button()
	if point.x < ROW:
		return Rect2(0, (hit.x + 1) * ROW, ROW, ROW)
	var panel := _panel()
	var y := panel.position.y + floorf((point.y - panel.position.y) / ROW) * ROW
	if hit.x == PAGE_BUTTON:
		if _page + hit.y < 0 or (_page + hit.y) * PAGE_SIZE >= _stores.size():
			return Rect2()
		var half := panel.size.x * 0.5
		return Rect2(panel.position.x + (half if hit.y > 0 else 0.0), y, half, ROW)
	return Rect2(panel.position.x, y, panel.size.x, ROW)


func hover(point: Vector2) -> void:
	var rect := _cell_at(point)
	if rect != _hover_rect:
		_hover_rect = rect
		queue_redraw()


func cancel_pointer() -> void:
	_press_rect = Rect2()
	queue_redraw()
	_pointer = -2
	_pressed = OUTSIDE
	_swiping_stores = false


# Capture the original contact until release, including drags outside the rail.
func pointer(id: int, point: Vector2, down: bool, canceled: bool = false) -> bool:
	var hit := _hit(point)
	if down and not canceled:
		if hit == OUTSIDE:
			return false
		if _pointer == -2:
			_pointer = id
			_pressed = hit
			_start = point
			_press_rect = _cell_at(point)
			_hover_rect = Rect2()
			queue_redraw()
			_swiping_stores = hit.x == STORE_ROW
		return true
	if id != _pointer:
		return false
	if not canceled and _swiping_stores and absf(point.y - _start.y) >= ROW:
		_turn_page(1 if point.y < _start.y else -1)
	elif not canceled and hit != OUTSIDE and hit != HEADER and hit == _pressed and point.distance_to(_start) <= 5.0:
		match hit.x:
			STORE_ROW:
				if hit.y >= 0:
					_locate(hit.y)
			DESTINATION_BUTTON:
				_toggle_destination()
			PAGE_BUTTON:
				_turn_page(hit.y)
			_:
				if hit == PLAYER:
					_locate_player()
				else:
					_select(hit)
	cancel_pointer()
	return true


func dragging(id: int, point: Vector2) -> bool:
	if id != _pointer:
		return false
	if _pressed != OUTSIDE and point.distance_to(_start) > 5.0:
		_pressed = OUTSIDE
		_press_rect = Rect2()
		queue_redraw()
	return true


func over_panel(point: Vector2) -> bool:
	return _hit(point) != OUTSIDE


func step_key(code: Key, echo := false) -> bool:
	if echo and code in [KEY_ENTER, KEY_KP_ENTER]:
		return true
	var group := _selection.x
	if not _stores.is_empty():
		var row := _stores.find(selected_place)
		var current_page := row >= 0 and row / PAGE_SIZE == _page
		match code:
			KEY_DOWN, KEY_UP:
				var first := _page * PAGE_SIZE
				var next := row + (1 if code == KEY_DOWN else -1)
				_locate(clampi(next if current_page else first, 0, _stores.size() - 1))
			KEY_ENTER, KEY_KP_ENTER:
				if current_page:
					_toggle_destination()
				else:
					_locate(_page * PAGE_SIZE)
			KEY_RIGHT:
				_locate(row if current_page else _page * PAGE_SIZE)
			KEY_LEFT:
				_select(_selection, false)
			_:
				return false
		return true
	if code == KEY_LEFT:
		_select(Vector2i(group, -1) if _selection.y >= 0 else PLAYER)
	elif code in [KEY_RIGHT, KEY_ENTER, KEY_KP_ENTER]:
		if _selection == PLAYER and code != KEY_RIGHT:
			_locate_player()
		elif _selection.y < 0:
			var entries := _entries(group)
			if not entries.is_empty():
				_select(Vector2i(group, entries[0]), false)
		else:
			_select(_selection)
	elif code == KEY_UP or code == KEY_DOWN:
		var step := 1 if code == KEY_DOWN else -1
		if _selection.y < 0:
			_select(Vector2i(clampi(group + step, -1, _groups.size() - 1), -1))
		else:
			var entries := _entries(group)
			_select(Vector2i(group, entries[clampi(entries.find(_selection.y) + step, 0, entries.size() - 1)]), false)
	else:
		return false
	return true


static func draw_player_arrow(canvas: CanvasItem, center: Vector2, angle: float, icon_scale: float) -> void:
	canvas.draw_circle(center, 3.6 * icon_scale, Color("#141318"))
	canvas.draw_circle(center, 3.35 * icon_scale, Color("#25232a"))
	canvas.draw_set_transform(center, angle, Vector2.ONE * icon_scale)
	canvas.draw_colored_polygon(_player_arrow, Color("#fbf8f7"))
	canvas.draw_set_transform(Vector2.ZERO)


func _icon(origin: Vector2, tile: int, rail := false, tint := Color.WHITE) -> void:
	var source := Markers.tile_region(tile)
	draw_texture_rect_region(SYMBOLS if rail else Markers.ATLAS, Rect2(origin, Vector2(16, 16)), source, tint)


func _draw() -> void:
	if not visible:
		return
	draw_rect(Rect2(0, 0, ROW, ROW * (_groups.size() + 1)), BG)
	var active_y := roundi(_rail_y)
	var highlighted := roundi(_rail_y / ROW) - 1
	draw_rect(Rect2(2, active_y + 2, ROW - 4, ROW - 4), ACTIVE)
	draw_rect(Rect2(0, active_y + 3, 2, ROW - 6), ACCENT)
	var center := Vector2(ROW, ROW) * 0.5
	draw_player_arrow(self, center, 0.0, 2.0)
	for group in _groups.size():
		_icon(Vector2(5, (group + 1) * ROW + 5), _tiles[group][0], true, DARK if group == highlighted else LIGHT)

	var panel := _panel()
	draw_rect(panel, BG)
	_draw_panel(panel)
	var feedback := _press_rect if _press_rect.has_area() else _hover_rect
	if feedback.has_area():
		draw_rect(feedback.grow(-1), Color(ACCENT, 0.26 if _press_rect.has_area() else 0.12))
		draw_rect(feedback.grow(-1), ACCENT, false, 1)


func _draw_panel(panel: Rect2) -> void:
	if not _stores.is_empty():
		_draw_stores(panel)
		var button := _destination_button()
		if button.has_area():
			var pinned := destination == selected_place
			var base := Color("#294746") if pinned else BG
			draw_rect(button, base.lerp(DESTINATION_COLOR, (1.0 - _settled) * 0.30))
			draw_rect(Rect2(button.position, Vector2(2, ROW)), DESTINATION_COLOR)
			var label := "取消目的地" if destination == selected_place else "设为目的地"
			draw_string(get_theme_default_font(), button.position + Vector2(0, 17), label, HORIZONTAL_ALIGNMENT_CENTER, button.size.x, 11, DESTINATION_COLOR)
		return
	var group := _selection.x
	var heading := panel.position + _content_offset + Vector2(7, 17)
	var entries := _entries(group)
	var title := "我的位置" if group == PLAYER.x else _groups[group]
	draw_string(get_theme_default_font(), heading, title, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, LIGHT)
	if group != PLAYER.x:
		var count := 0
		for tile in entries:
			count += _entry_count(group, tile)
		draw_string(get_theme_default_font(), panel.position + _content_offset + Vector2(0, 17), str(count), HORIZONTAL_ALIGNMENT_RIGHT, panel.size.x - 7, 10, LIGHT)
	for row in entries.size():
		var tile := entries[row]
		var top := panel.position + Vector2(0, (row + 1) * ROW)
		var ink := LIGHT
		if tile == _selection.y:
			draw_rect(Rect2(top + Vector2(2, 1), Vector2(PANEL_WIDTH - 4, ROW - 2)), ACTIVE)
			ink = DARK
		top += _content_offset
		_icon(top + Vector2(5, 5), tile)
		draw_string(get_theme_default_font(), top + Vector2(25, 17), _entry_label(group, tile), HORIZONTAL_ALIGNMENT_LEFT, -1, 10, ink)
		draw_string(get_theme_default_font(), top + Vector2(0, 17), str(_entry_count(group, tile)), HORIZONTAL_ALIGNMENT_RIGHT, PANEL_WIDTH - 7, 10, ink)


func _draw_stores(panel: Rect2) -> void:
	var font := get_theme_default_font()
	var top := panel.position + _content_offset
	draw_string(font, top + Vector2(7, 17), _entry_label(_selection.x, _selection.y), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, LIGHT)
	draw_string(font, top + Vector2(0, 17), str(_stores.size()), HORIZONTAL_ALIGNMENT_RIGHT, STORE_WIDTH - 7, 10, LIGHT)
	var first := _page * PAGE_SIZE
	for row in mini(PAGE_SIZE, _stores.size() - first):
		var index := _stores[first + row]
		var origin := top + Vector2(0, (row + 1) * ROW)
		var selected := index == selected_place
		if selected:
			draw_rect(Rect2(origin - _content_offset + Vector2(2, 0), Vector2(STORE_WIDTH - 4, ROW)), ACCENT.lerp(ACTIVE, _settled))
		var ink := DARK if selected else LIGHT
		draw_string(font, origin + Vector2(8, 12), _places.place_names[index], HORIZONTAL_ALIGNMENT_LEFT, STORE_WIDTH - 16, 11, ink)
		draw_string(font, origin + Vector2(8, 23), _places.place_areas[index], HORIZONTAL_ALIGNMENT_LEFT, STORE_WIDTH - 16, 9, Color("#495360") if selected else Color("#bfc6ce"))
	if _stores.size() <= PAGE_SIZE:
		return
	var last := (_stores.size() - 1) / PAGE_SIZE
	var footer := panel.position + Vector2(0, ROW * (PAGE_SIZE + 1))
	draw_line(footer + Vector2(6, 0), footer + Vector2(STORE_WIDTH - 6, 0), Color("#505560"))
	draw_string(font, footer + Vector2(9, 17), "‹", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, LIGHT if _page > 0 else Color.DIM_GRAY)
	draw_string(font, footer + Vector2(0, 17), "%d / %d" % [_page + 1, last + 1], HORIZONTAL_ALIGNMENT_CENTER, STORE_WIDTH, 10, LIGHT)
	draw_string(font, footer + Vector2(0, 17), "›", HORIZONTAL_ALIGNMENT_RIGHT, STORE_WIDTH - 9, 13, LIGHT if _page < last else Color.DIM_GRAY)
