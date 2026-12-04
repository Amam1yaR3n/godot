extends Control

const Registry := preload("res://vehicles/vehicle_registry.gd")
const Models := preload("res://vehicles/vehicle_names.gd")
const Estate := preload("res://ui/phone/estate_app.gd")
const Symbols := preload("res://ui/minimap/place_markers.gd")
const BG := Color("#14151c")
const ROW := Color("#292934")
const LIGHT := Color("#f7f3ec")
const SOFT := Color("#bebaca")
const MINT := Color("#83dfca")
const MONEY := Color("#9edf9e")
const VEHICLE := 200
const ORDER := 210
const BACK := 211
const ACTION := Rect2(14, 213, 122, 32)
var registry: Registry
var cars: Array[VehicleChassis] = []
var selected := 0
var detail := false
var delivered := false
var quote := 0
var feedback := ""


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	hide()


func open() -> void:
	cars = registry.registered_vehicles()
	selected = 0
	detail = false
	delivered = false
	feedback = ""
	show()
	queue_redraw()


func back() -> bool:
	if not detail:
		return false
	detail = false
	feedback = ""
	queue_redraw()
	return true


func _row(i: int) -> Rect2:
	return Rect2(13, 47 + i * 36, 124, 32)


func target(at: Vector2) -> int:
	if detail:
		if Rect2(10, 22, 24, 20).has_point(at):
			return BACK
		if not delivered and ACTION.has_point(at):
			return ORDER
	else:
		for i in cars.size():
			if _row(i).has_point(at):
				return VEHICLE + i
	return -1


func activate(action: int) -> void:
	if action == BACK:
		back()
	elif not detail and action >= VEHICLE and action < VEHICLE + cars.size():
		selected = action - VEHICLE
		detail = true
		delivered = false
		feedback = ""
		quote = registry.delivery_price(cars[selected])
	elif action == ORDER and detail and not delivered:
		feedback = registry.deliver(cars[selected], quote)
		delivered = feedback.is_empty()
		if not delivered:
			quote = registry.delivery_price(cars[selected])
	queue_redraw()


func navigate(event: InputEvent) -> void:
	if cars.is_empty():
		return
	if event.is_action_pressed(&"ui_accept"):
		activate(ORDER if detail else VEHICLE + selected)
	elif not detail:
		if event.is_action_pressed(&"ui_down", true):
			selected = mini(selected + 1, cars.size() - 1)
		elif event.is_action_pressed(&"ui_up", true):
			selected = maxi(0, selected - 1)
		queue_redraw()


func _text(pos: Vector2, value: String, px: int, color: Color, width := 112.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(get_theme_default_font(), pos, value, align, width, px, color)


func _draw() -> void:
	if not registry:
		return
	draw_rect(Rect2(9, 20, 132, 250), BG)
	draw_rect(Rect2(9, 21, 132, 21), ROW)
	if not detail:
		_text(Vector2(15, 36), "我的载具", 12, LIGHT)
		_text(Vector2(15, 36), "%d/%d" % [cars.size(), registry.capacity()], 10, MINT, 119, HORIZONTAL_ALIGNMENT_RIGHT)
		if cars.is_empty():
			_text(Vector2(17, 75), "尚无已登记车辆", 10, SOFT)
		for i in cars.size():
			var car := cars[i]
			var row := _row(i)
			draw_rect(row, ROW)
			if selected == i:
				draw_rect(row.grow(-0.5), LIGHT, false, 1)
			draw_texture_rect_region(Symbols.VEHICLE_SYMBOLS, Rect2(row.position + Vector2(6, 9), Vector2(15, 12)), Symbols.REGISTERED_CAR)
			_text(row.position + Vector2(25, 14), Models.model_name(car), 11, LIGHT, 95)
			var garage := car.stored_garage
			var where: String = "车库外" if garage.is_empty() else Registry.Garages.LISTINGS[garage].title
			_text(row.position + Vector2(25, 26), where, 8, SOFT, 95)
		return
	var car := cars[selected]
	_text(Vector2(14, 36), "‹", 15, MINT)
	_text(Vector2(29, 36), Models.model_name(car), 11, LIGHT, 104, HORIZONTAL_ALIGNMENT_CENTER)
	var panel := Rect2(14, 52, 122, 151)
	draw_rect(panel, ROW)
	draw_rect(panel.grow(-0.5), SOFT, false, 1)
	_text(Vector2(21, 71), "维修并派送", 12, LIGHT)
	var sprite := car.sprite
	var cell := sprite.texture.get_size() / Vector2(sprite.hframes, sprite.vframes)
	var fit := minf(95.0 / cell.x, 50.0 / cell.y)
	var extent := cell * fit
	draw_texture_rect_region(sprite.texture, Rect2(Vector2(75, 101) - extent / 2, extent), Rect2(Vector2(0, 3 * cell.y), cell))
	var repair := quote - Registry.DELIVERY_FEE
	_text(Vector2(21, 146), "派送费", 10, SOFT)
	_text(Vector2(21, 146), Estate.money(Registry.DELIVERY_FEE), 11, MONEY, 106, HORIZONTAL_ALIGNMENT_RIGHT)
	_text(Vector2(21, 165), "维修费", 10, SOFT)
	_text(Vector2(21, 165), Estate.money(repair), 11, MONEY, 106, HORIZONTAL_ALIGNMENT_RIGHT)
	draw_line(Vector2(21, 173), Vector2(128, 173), Color("#50515e"))
	_text(Vector2(21, 191), "合计", 11, LIGHT)
	_text(Vector2(21, 191), Estate.money(quote), 13, MONEY, 106, HORIZONTAL_ALIGNMENT_RIGHT)
	draw_rect(ACTION, MINT if not delivered else ROW)
	_text(ACTION.position + Vector2(0, 21), "已送达" if delivered else "确认派送", 12, BG if not delivered else MINT, ACTION.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	if not feedback.is_empty():
		_text(Vector2(13, 260), feedback, 10, Color("#f1b39e"), 124, HORIZONTAL_ALIGNMENT_CENTER)
