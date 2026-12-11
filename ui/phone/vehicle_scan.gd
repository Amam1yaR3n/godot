extends Control

signal dismissed
signal vehicle_scanned(vehicle: VehicleChassis)

const TouchID := preload("res://ui/touch/touch_id.gd")
const SafeArea := preload("res://ui/safe_area.gd")

const Names := preload("res://vehicles/vehicle_names.gd")
const Registry := preload("res://vehicles/vehicle_registry.gd")
const Estate := preload("res://ui/phone/estate_app.gd")
const Icons := preload("res://ui/phone/app_icons.png")
const Chunks := preload("res://world/main_island/scenery_chunks.gd")
const INK := Color("#10292f")
const EDGE := Color("#619a9b")
const CYAN := Color("#a3dbd6")
const WHITE := Color("#e6f3e9")
const GOLD := Color("#ffcf76")
const CASH := Color("#9eebb1")
const CARD := Vector2(156, 142)
const TIER_ROW_HEIGHT := 15
const TIER_NAMES := ["普通车辆", "进阶车辆", "豪华车辆"]
const TRACKER_NAMES := ["无追踪器", "普通追踪器", "高级追踪器"]
const TRACKER_COLORS := [CYAN, GOLD, Color("#ffa294")]
const MISS := -1
const BACK := -2
const PREV := -3
const NEXT := -4

@onready var portrait: Sprite2D = $Portrait
var _camera: Camera2D
var _original_zoom: Vector2
var _original_time_scale := -1.0
var _safe: Rect2
var _chunks: Chunks
var _cars: Array[VehicleChassis] = []
var _frames: Array[Rect2] = []
var _selected := -1
var _tier := -1
var _lens: Tween
var _lock: Tween
var _acquire := 1.0
var _busy := false
var _contacts: Dictionary[int, int] = {}


func _ready() -> void:
	set_process(false)
	resized.connect(_resize)
	SafeArea.watch(self, _resize)


func open(chunks: Chunks) -> void:
	_camera = get_viewport().get_camera_2d()
	if not _camera:
		dismissed.emit()
		return
	_chunks = chunks
	_original_zoom = _camera.zoom
	# SceneTree pause stops actors. Freeze shader TIME and scaled timers as well.
	_original_time_scale = Engine.time_scale
	Engine.time_scale = 0.0
	_busy = true
	show()
	_resize()
	var wide := _original_zoom * 0.58
	if DisplayServer.accessibility_should_reduce_animation():
		_zoom(wide)
		_index_view()
		return
	_lens = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS).set_ignore_time_scale(true)
	_lens.tween_method(_zoom, _original_zoom, wide, 0.27).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_lens.tween_callback(_index_view)


func _zoom(value: Vector2) -> void:
	_camera.zoom = value
	_camera.force_update_scroll()
	queue_redraw()


func close() -> void:
	if _lens:
		_lens.kill()
	if _lock:
		_lock.kill()
	_restore_world()
	_chunks = null
	_contacts.clear()
	_cars.clear()
	_frames.clear()
	_selected = -1
	portrait.hide()
	portrait.texture = null
	portrait.material = null
	set_process(false)
	hide()


func _exit_tree() -> void:
	_restore_world()


func _restore_world() -> void:
	if _original_time_scale >= 0:
		Engine.time_scale = _original_time_scale
		_original_time_scale = -1.0
	if is_instance_valid(_camera):
		_camera.zoom = _original_zoom
		_camera.force_update_scroll()
	_camera = null


func _resize() -> void:
	if not visible:
		return
	_safe = SafeArea.bounds_for(Rect2(Vector2.ZERO, size), get_screen_transform())
	$Filter.material.set_shader_parameter("logical_height", size.y)
	if not _busy:
		_index_view.call_deferred()


func _index_view() -> void:
	if not visible:
		return
	_busy = false
	var settled := not _chunks or _chunks.update_view()
	_collect()
	set_process(not settled)


func _process(_delta: float) -> void:
	# Continue streaming the wider street without advancing its simulation.
	if _chunks.update_view():
		_collect()
		set_process(false)


func _screen_bounds(car: VehicleChassis) -> Rect2:
	var extent := car.body_extents[car.heading]
	var foot: CollisionPolygon2D = car.get_node("Footprint")
	var bottom := 0.0
	for point in foot.polygon:
		bottom = maxf(bottom, point.y)
	var bounds := car.get_global_transform_with_canvas() * Rect2(-extent, Vector2(extent.x * 2, extent.y + bottom + 2))
	var trailer := car.get_node_or_null("Trailer/Sprite") as Sprite2D
	if trailer and trailer.is_visible_in_tree():
		bounds = bounds.merge(trailer.get_global_transform_with_canvas() * trailer.get_rect())
	return bounds


func _collect() -> void:
	var previous: VehicleChassis
	if _selected >= 0 and is_instance_valid(_cars[_selected]):
		previous = _cars[_selected]
	_cars.clear()
	_frames.clear()
	var viewport_rect := Rect2(Vector2.ZERO, size)
	var inverse := get_global_transform_with_canvas().affine_inverse()
	var boxes: Dictionary[VehicleChassis, Rect2] = {}
	for car: VehicleChassis in get_tree().get_nodes_in_group(&"scannable_vehicles"):
		if not car.is_visible_in_tree() or car.is_queued_for_deletion():
			continue
		var bounds := inverse * _screen_bounds(car)
		if viewport_rect.intersects(bounds):
			boxes[car] = bounds.intersection(viewport_rect).grow(2)
			_cars.append(car)
	_cars.sort_custom(func(a: VehicleChassis, b: VehicleChassis): return boxes[a].get_center().x < boxes[b].get_center().x)
	var nearest := -1
	var distance := INF
	for i in _cars.size():
		var frame := boxes[_cars[i]]
		_frames.append(frame)
		var d := frame.get_center().distance_squared_to(size * 0.5)
		if d < distance:
			nearest = i
			distance = d
	_contacts.clear()
	var index := _cars.find(previous) if previous else -1
	_select(index if index >= 0 else nearest, index < 0)


func _select(index: int, animate := true) -> void:
	_selected = index
	_tier = -1
	portrait.visible = index >= 0
	if index >= 0:
		var car := _cars[index]
		_tier = Names.tier(car)
		vehicle_scanned.emit(car)
		var source := car.sprite
		portrait.texture = source.texture
		portrait.material = source.material
		portrait.region_enabled = source.region_enabled
		portrait.region_rect = source.region_rect
		portrait.hframes = source.hframes
		portrait.vframes = source.vframes
		portrait.frame_coords = Vector2i(0, mini(1, source.vframes - 1))
		portrait.self_modulate = source.modulate * source.self_modulate
		var extent := car.body_extents[portrait.frame_coords.y]
		var fit := minf(60.0 / maxf(1, 2 * extent.x), 30.0 / maxf(1, extent.y + 12))
		portrait.scale = source.scale * fit
		portrait.offset = source.offset
		portrait.position = (_card().position + Vector2(78, 26 + (extent.y - 10) * 0.5 * fit)).round()
	# A streaming refresh may update the same car's bounds during acquisition.
	if animate or index < 0:
		if _lock:
			_lock.kill()
		_acquire = 1.0
		if index >= 0 and not DisplayServer.accessibility_should_reduce_animation():
			_acquire = 0.0
			_lock = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS).set_ignore_time_scale(true)
			_lock.tween_method(_set_acquire, 0.0, 1.0, 0.18).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	queue_redraw()


func _set_acquire(value: float) -> void:
	_acquire = value
	queue_redraw()


func _card() -> Rect2:
	var card_size := CARD
	if _tier >= 0:
		card_size.y += TIER_ROW_HEIGHT
	var box := Rect2(Vector2(_safe.end.x - card_size.x - 9, floorf(_safe.get_center().y - card_size.y * 0.5)), card_size)
	if _selected >= 0 and box.grow(8).intersects(_frames[_selected]):
		box.position.x = _safe.position.x + 9
	return box


func _nav() -> Rect2:
	return Rect2(roundf(_safe.get_center().x) - 62, _safe.end.y - 30, 124, 25)


func _target(at: Vector2) -> int:
	if Rect2(_safe.end.x - 41, _safe.position.y, 41, 34).has_point(at):
		return BACK
	if _cars.is_empty():
		return MISS
	var nav := _nav()
	if nav.grow(2).has_point(at):
		if at.x <= nav.position.x + 32:
			return PREV
		if at.x >= nav.end.x - 32:
			return NEXT
		return MISS
	if _card().has_point(at):
		return MISS
	var best := MISS
	var nearest := INF
	for i in _frames.size():
		var frame := _frames[i].grow(4)
		var distance := at.distance_squared_to(frame.get_center())
		if frame.has_point(at) and distance < nearest:
			nearest = distance
			best = i
	return best


func _contact(id: int, at: Vector2, down: bool, canceled: bool) -> void:
	var hit := _target(at)
	if canceled:
		_contacts.erase(id)
	elif down:
		_contacts[id] = hit
	elif _contacts.has(id):
		var matched := _contacts[id] == hit
		_contacts.erase(id)
		if matched:
			match hit:
				BACK: dismissed.emit()
				PREV: _cycle(-1)
				NEXT: _cycle(1)
				_:
					if hit >= 0 and hit != _selected:
						_select(hit)


func _cycle(step: int) -> void:
	if _cars.size() > 1:
		_select(posmod(_selected + step, _cars.size()))


func handle_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"ui_cancel"):
		dismissed.emit()
	elif event.is_action_pressed(&"ui_left", true):
		_cycle(-1)
	elif event.is_action_pressed(&"ui_right", true):
		_cycle(1)
	elif event is InputEventScreenTouch:
		_contact(TouchID.from_index(event.index), make_input_local(event).position, event.pressed, event.canceled)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_contact(-1, make_input_local(event).position, event.pressed, event.canceled)


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT]:
		_contacts.clear()


func _text(at: Vector2, value: String, px: int, color: Color, width := -1.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(get_theme_default_font(), at, value, align, width, px, color)


func _corners(box: Rect2, color: Color, length: float, weight: float) -> void:
	for x in [-1, 1]:
		for y in [-1, 1]:
			var corner := (box.get_center() + box.size * Vector2(x, y) * 0.5).round()
			draw_polyline(PackedVector2Array([corner - Vector2(x * length, 0), corner,
					corner - Vector2(0, y * length)]), color, weight)


func _plate(rect: Rect2) -> void:
	var p := rect.position
	var s := rect.size
	var points := PackedVector2Array([p + Vector2(5, 0), p + Vector2(s.x - 5, 0),
			p + Vector2(s.x, 5), rect.end - Vector2(0, 5), rect.end - Vector2(5, 0),
			p + Vector2(5, s.y), p + Vector2(0, s.y - 5), p + Vector2(0, 5)])
	draw_colored_polygon(points, INK)
	points.append(points[0])
	draw_polyline(points, EDGE, 1)


func _draw() -> void:
	if not visible:
		return
	var safe := _safe.grow(-5)
	_corners(safe, EDGE, 13, 1)
	if _busy and _camera:
		var progress := inverse_lerp(1.0, 0.58, _camera.zoom.x / _original_zoom.x)
		var y := roundf(lerpf(safe.position.y, safe.end.y, progress))
		draw_line(Vector2(safe.position.x, y), Vector2(safe.end.x, y), Color(CYAN, 0.55))
	for i in _frames.size():
		if i != _selected:
			_corners(_frames[i], INK, 4, 2)
			_corners(_frames[i], CYAN, 4, 1)
	if _selected >= 0 and is_instance_valid(_cars[_selected]):
		var box := _frames[_selected].grow(roundf(8.0 * (1.0 - _acquire)))
		_corners(box, INK, 6, 3)
		_corners(box, GOLD, 6, 1.5)
		var label_pos := Vector2(clampf(box.end.x + 6, 4, size.x - 35),
				clampf(box.position.y - 15, 32, size.y - 42)).round()
		var tag := Rect2(label_pos, Vector2(28, 12))
		draw_line(box.position + Vector2(box.size.x, 0), tag.get_center(), GOLD)
		draw_rect(tag, INK)
		draw_rect(tag, GOLD, false, 1)
		_text(label_pos + Vector2(0, 9), "#%02d" % (_selected + 1), 8, GOLD, 28, HORIZONTAL_ALIGNMENT_CENTER)
		_draw_details(_cars[_selected])
		_draw_navigation()
	else:
		var empty := Rect2(size * 0.5 - Vector2(54, 12), Vector2(108, 24))
		_plate(empty)
		_text(empty.position + Vector2(0, 16), "扫描中" if _busy else "未发现载具", 10, CYAN, 108, HORIZONTAL_ALIGNMENT_CENTER)
	draw_set_transform(_safe.position)
	_plate(Rect2(8, 6, 81, 22))
	var cell := Icons.get_height()
	draw_texture_rect_region(Icons, Rect2(13, 9, 16, 16), Rect2(3 * cell, 0, cell, cell))
	_text(Vector2(33, 21), "AI爽窥", 12, WHITE)
	draw_rect(Rect2(75, 12, 2, 9), CYAN)
	draw_rect(Rect2(79, 12, 2, 9), CYAN)
	_plate(Rect2(_safe.size.x - 31, 6, 23, 22))
	var center := Vector2(_safe.size.x - 19.5, 17)
	draw_line(center - Vector2(4, 4), center + Vector2(4, 4), WHITE, 1.5)
	draw_line(center + Vector2(-4, 4), center + Vector2(4, -4), WHITE, 1.5)


func _draw_navigation() -> void:
	var nav := _nav()
	_plate(nav)
	_text(nav.position + Vector2(0, 17), "%02d  /  %02d" % [_selected + 1, _cars.size()], 11, WHITE, nav.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	for direction in [-1, 1]:
		var at := nav.get_center() + Vector2(direction * 45, 0)
		draw_polyline(PackedVector2Array([at + Vector2(-direction * 2, -4),
				at + Vector2(direction * 2, 0), at + Vector2(-direction * 2, 4)]), CYAN if _cars.size() > 1 else EDGE, 1.5)


func _draw_details(car: VehicleChassis) -> void:
	var panel := _card()
	_plate(panel)
	var p := panel.position
	var key := car.scene_file_path.get_file().get_basename()
	var identity: Array = Names.MODELS.get(key, ["海岛车厂", key.capitalize(), "载具"])
	_text(p + Vector2(9, 14), "#%02d" % (_selected + 1), 9, GOLD)
	_text(p + Vector2(52, 14), "已锁定", 9, GOLD, 94, HORIZONTAL_ALIGNMENT_RIGHT)
	draw_line(p + Vector2(10, 49), p + Vector2(146, 49), EDGE)
	var model := str(identity[1])
	var px := 14
	while px > 9 and get_theme_default_font().get_string_size(model, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > 138:
		px -= 1
	_text(p + Vector2(9, 65), model, px, WHITE)
	_text(p + Vector2(10, 78), "%s · %s" % [identity[0], identity[2]], 9, CYAN)
	var condition := "完好"
	if car.condition.wrecked:
		condition = "已报废"
	elif car.condition.health < car.condition.max_health:
		condition = "%d%%" % roundi(100.0 * car.condition.health / car.condition.max_health)
	_text(p + Vector2(10, 92), "车况  " + condition, 9, WHITE)
	if _tier >= 0:
		p.y += TIER_ROW_HEIGHT
		_text(p + Vector2(10, 92), TIER_NAMES[_tier], 10, WHITE)
		_text(p + Vector2(64, 92), TRACKER_NAMES[_tier], 10, TRACKER_COLORS[_tier], 82, HORIZONTAL_ALIGNMENT_RIGHT)
	draw_line(p + Vector2(10, 99), p + Vector2(146, 99), EDGE)
	var registry := get_tree().get_first_node_in_group(&"garage_registry") as Registry
	var permitted := registry != null and registry.trade_block(car).is_empty()
	var can_sell := permitted and Registry.eligible(car) and not car.condition.invulnerable
	var sale := Estate.money(car.sale_price()) if can_sell else "不可出售"
	var registration := Estate.money(Registry.registration_price(car))
	var fee_color := CASH
	if car.is_in_group(Registry.GROUP):
		registration = "已登记"
		fee_color = CYAN
	elif not permitted or not Registry.eligible(car):
		registration = "不可登记"
		fee_color = CYAN
	_text(p + Vector2(10, 116), "出售价格", 10, WHITE)
	_text(p + Vector2(59, 116), sale, 12, CASH if can_sell else CYAN, 87, HORIZONTAL_ALIGNMENT_RIGHT)
	_text(p + Vector2(10, 133), "登记价格", 10, WHITE)
	_text(p + Vector2(59, 133), registration, 12, fee_color, 87, HORIZONTAL_ALIGNMENT_RIGHT)
