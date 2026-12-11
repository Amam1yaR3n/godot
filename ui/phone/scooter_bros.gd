extends "res://ui/phone/phone_page.gd"

signal vehicle_destination_requested(vehicle: VehicleChassis)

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
const ORDER := 180
const BACK := 181
const UPGRADE := 182
const BUY := 183
const CANCEL := 184
const LOCATE := 185
const RENAME := 186
const LOCATE_ROW := Rect2(14, 108, 122, 23)
const RENAME_ROW := Rect2(14, 135, 122, 23)
const MEMBER_ACTIONS := [ORDER, LOCATE, RENAME]
const PREMIUM_CARD := preload("res://ui/phone/scooter_premium.png")
const UPGRADE_ROW := Rect2(14, 240, 122, 23)
const BUY_ROW := Rect2(14, 213, 122, 23)
const CANCEL_ROW := Rect2(14, 240, 122, 23)
const MEMBER_ORDER := Rect2(14, 47, 122, 57)
const ACTION := Rect2(14, 211, 122, 26)
const BODY := Rect2(9, 43, 132, 221)
var rename_dialog: ConfirmationDialog
var name_field: LineEdit
var registry: Registry
var cars: Array[VehicleChassis] = []
var selected := 0
var detail := false
var upgrading := false
var focused := ORDER
var delivered := false
var quote := 0
var _delivery_fee := 0
var feedback := ""


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	hide()


func open() -> void:
	cars = registry.registered_vehicles()
	selected = 0
	detail = false
	upgrading = false
	focused = ORDER
	delivered = false
	feedback = ""
	show()
	queue_redraw()


func back() -> bool:
	if upgrading:
		upgrading = false
		focused = UPGRADE
		reveal_area(BODY, BG)
		feedback = ""
		queue_redraw()
		return true
	if not detail:
		return false
	detail = false
	reveal_area(BODY, BG)
	feedback = ""
	queue_redraw()
	return true


func _row(i: int) -> Rect2:
	var stride := mini(36, floori(221.0 / maxi(1, cars.size())))
	return Rect2(13, 47 + i * stride, 124, stride - 3)


func press_rect(action: int, _point: Vector2) -> Rect2:
	match action:
		BUY: return BUY_ROW
		CANCEL: return CANCEL_ROW
		UPGRADE: return UPGRADE_ROW
		BACK: return Rect2(10, 22, 24, 20)
		LOCATE: return LOCATE_ROW
		RENAME: return RENAME_ROW
		ORDER: return MEMBER_ORDER if registry.scooter_member() else ACTION
	return _row(action - VEHICLE)


func target(at: Vector2) -> int:
	if upgrading:
		if BUY_ROW.has_point(at):
			return BUY
		if CANCEL_ROW.has_point(at):
			return CANCEL
		return -1
	if not registry.scooter_member() and (detail or cars.is_empty()) and UPGRADE_ROW.has_point(at):
		return UPGRADE
	if detail:
		if press_rect(BACK, at).has_point(at):
			return BACK
		if registry.scooter_member():
			if LOCATE_ROW.has_point(at):
				return LOCATE
			if RENAME_ROW.has_point(at):
				return RENAME
		if not delivered and press_rect(ORDER, at).has_point(at):
			return ORDER
	else:
		for i in cars.size():
			if _row(i).has_point(at):
				return VEHICLE + i
	return -1


func activate(action: int) -> void:
	if upgrading:
		if action == CANCEL or action == BACK:
			back()
		elif action == BUY:
			feedback = registry.buy_scooter_premium()
			if feedback.is_empty():
				upgrading = false
				reveal_area(BODY, BG)
				focused = ORDER
				delivered = false
				if detail:
					_quote_delivery()
			else:
				reveal_area(Rect2(14, 182, 122, 24), BG)
		queue_redraw()
		return
	if action == UPGRADE and not registry.scooter_member() and (detail or cars.is_empty()):
		upgrading = true
		reveal_area(BODY, BG)
		focused = BUY
		feedback = ""
	elif action == BACK:
		back()
	elif not detail and action >= VEHICLE and action < VEHICLE + cars.size():
		selected = action - VEHICLE
		detail = true
		reveal_area(BODY, BG)
		focused = ORDER
		delivered = false
		feedback = ""
		_quote_delivery()
	elif action == LOCATE and detail and registry.scooter_member():
		vehicle_destination_requested.emit(cars[selected])
	elif action == RENAME and detail and registry.scooter_member():
		_open_rename()
	elif action == ORDER and detail and not delivered:
		feedback = registry.deliver(cars[selected], quote)
		delivered = feedback.is_empty()
		if delivered:
			reveal_area(MEMBER_ORDER if registry.scooter_member() else ACTION, BG)
		else:
			_quote_delivery()
			reveal_area(Rect2(14, 162, 122, 41), BG)
	queue_redraw()


func _quote_delivery() -> void:
	quote = registry.delivery_price(cars[selected])
	_delivery_fee = registry.wallet.purchase_price(Registry.DELIVERY_FEE) if quote > 0 else 0


func navigate(event: InputEvent) -> void:
	var down := event.is_action_pressed(&"ui_down", true)
	var up := event.is_action_pressed(&"ui_up", true)
	if upgrading or detail:
		if down or up:
			if upgrading:
				focused = CANCEL if down else BUY
			elif not registry.scooter_member():
				focused = UPGRADE if down else ORDER
			else:
				var index := MEMBER_ACTIONS.find(focused) + (1 if down else -1)
				focused = MEMBER_ACTIONS[clampi(index, 0, MEMBER_ACTIONS.size() - 1)]
			queue_redraw()
		elif event.is_action_pressed(&"ui_accept"):
			activate(focused)
	elif event.is_action_pressed(&"ui_accept"):
		activate(UPGRADE if cars.is_empty() else VEHICLE + selected)
	elif not cars.is_empty() and (up or down):
		selected = clampi(selected + (1 if down else -1), 0, cars.size() - 1)
		queue_redraw()


func _vehicle_name(car: VehicleChassis) -> String:
	var nickname: String = car.get_meta(&"scooter_nickname", "")
	return Models.model_name(car) if nickname.is_empty() else nickname


func _open_rename() -> void:
	if not rename_dialog:
		rename_dialog = ConfirmationDialog.new()
		rename_dialog.title = "重命名载具"
		rename_dialog.ok_button_text = "确定"
		rename_dialog.cancel_button_text = "取消"
		name_field = LineEdit.new()
		name_field.max_length = 18
		rename_dialog.add_child(name_field)
		add_child(rename_dialog)
		rename_dialog.register_text_enter(name_field)
		rename_dialog.confirmed.connect(_rename_selected)
	name_field.text = _vehicle_name(cars[selected])
	rename_dialog.popup_centered(Vector2i(194, 84))
	name_field.grab_focus()
	name_field.select_all()


func _rename_selected() -> void:
	feedback = "" if registry.rename_vehicle(cars[selected], name_field.text) else "保存失败"
	queue_redraw()


func _text(pos: Vector2, value: String, px: int, color: Color, width := 112.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(get_theme_default_font(), pos, value, align, width, px, color)


func _button(rect: Rect2, label: String, active: bool, color := LIGHT) -> void:
	draw_rect(rect, ROW)
	if active:
		draw_rect(rect.grow(-0.5), LIGHT, false, 1)
	_text(rect.position + Vector2(5, 15), label, 10, color, rect.size.x - 10)


func _draw_purchase() -> void:
	draw_texture(PREMIUM_CARD, Vector2(14, 24))
	_text(Vector2(14, 101), "P R E M I U M", 8, LIGHT, 122, HORIZONTAL_ALIGNMENT_CENTER)
	_text(Vector2(15, 136), "一次升级，每日可免费使用", 10, LIGHT, 121)
	_text(Vector2(15, 151), "%d 次维修与派送服务。" % Registry.DAILY_SERVICES, 10, LIGHT, 121)
	_button(BUY_ROW, "升级（%s）" % Estate.money(registry.wallet.purchase_price(Registry.SCOOTER_PREMIUM_PRICE)), focused == BUY, MONEY)
	_button(CANCEL_ROW, "取消", focused == CANCEL)


func _draw_member_order() -> void:
	var remaining := registry.free_services()
	var label := "已送达" if delivered else "维修并派送"
	draw_rect(MEMBER_ORDER, ROW)
	if focused == ORDER:
		draw_rect(MEMBER_ORDER.grow(-0.5), LIGHT, false, 1)
	_text(Vector2(19, 64), label, 11, LIGHT, 75)
	draw_rect(Rect2(92, 51, 39, 17), BG)
	_text(Vector2(93, 64), "%d/%d" % [remaining, Registry.DAILY_SERVICES], 10, LIGHT, 25, HORIZONTAL_ALIGNMENT_CENTER)
	draw_circle(Vector2(124, 59), 5, MINT)
	_text(Vector2(119, 62), "S", 7, BG, 10, HORIZONTAL_ALIGNMENT_CENTER)
	_text(Vector2(19, 85), "免费次数每日刷新", 9, SOFT)
	_button(LOCATE_ROW, "设为目的地", focused == LOCATE)
	_button(RENAME_ROW, "重命名", focused == RENAME)
	var pin := LOCATE_ROW.end - Vector2(10, 12)
	draw_circle(pin - Vector2(0, 1), 4, MINT)
	draw_colored_polygon(PackedVector2Array([pin + Vector2(-4, 0), pin + Vector2(4, 0), pin + Vector2(0, 6)]), MINT)
	draw_circle(pin - Vector2(0, 1), 1.5, ROW)
	var pencil := RENAME_ROW.end - Vector2(10, 12)
	draw_circle(pencil, 5, MINT)
	draw_line(pencil + Vector2(-2, 2), pencil + Vector2(2, -2), ROW, 2)
	if remaining == 0 and not delivered:
		_text(Vector2(19, 99), "本次 " + Estate.money(quote), 10, MONEY)


func _draw() -> void:
	if not registry:
		return
	draw_rect(Rect2(9, 20, 132, 250), BG)
	if upgrading:
		_draw_purchase()
		if not feedback.is_empty():
			_text(Vector2(15, 198), feedback, 10, LIGHT)
		return
	draw_rect(Rect2(9, 21, 132, 21), ROW)
	if not detail:
		_text(Vector2(15, 36), "我的载具", 12, LIGHT)
		_text(Vector2(15, 36), "%d/%d" % [cars.size(), registry.capacity()], 10, MINT, 119, HORIZONTAL_ALIGNMENT_RIGHT)
		if cars.is_empty():
			_text(Vector2(17, 75), "尚无已登记车辆", 10, SOFT)
			if not registry.scooter_member():
				_button(UPGRADE_ROW, "升级为高级会员", true)
			else:
				_text(Vector2(17, 97), "今日免费 %d / %d" % [registry.free_services(), Registry.DAILY_SERVICES], 10, MINT)
		for i in cars.size():
			var car := cars[i]
			var row := _row(i)
			draw_rect(row, ROW)
			if selected == i:
				draw_rect(row.grow(-0.5), LIGHT, false, 1)
			draw_texture_rect_region(Symbols.VEHICLE_SYMBOLS, Rect2(row.position + Vector2(6, 9), Vector2(15, 12)), Symbols.REGISTERED_CAR)
			_text(row.position + Vector2(25, 14), _vehicle_name(car), 11, LIGHT, 95)
			var garage := car.stored_garage
			var where: String = "车库外" if garage.is_empty() else Registry.Garages.properties[garage].title
			_text(row.position + Vector2(25, 26), where, 8, SOFT, 95)
		return
	var car := cars[selected]
	_text(Vector2(14, 36), "‹", 15, MINT)
	_text(Vector2(29, 36), _vehicle_name(car), 11, LIGHT, 104, HORIZONTAL_ALIGNMENT_CENTER)
	if registry.scooter_member():
		_draw_member_order()
		if not feedback.is_empty():
			_text(Vector2(19, 177), feedback, 10, SOFT)
		return
	var panel := Rect2(14, 52, 122, 151)
	draw_rect(panel, ROW)
	draw_rect(panel.grow(-0.5), SOFT, false, 1)
	_text(Vector2(21, 71), "维修并派送", 12, LIGHT)
	var sprite := car.sprite
	var cell := sprite.texture.get_size() / Vector2(sprite.hframes, sprite.vframes)
	var fit := minf(95.0 / cell.x, 50.0 / cell.y)
	var extent := cell * fit
	draw_texture_rect_region(sprite.texture, Rect2(Vector2(75, 101) - extent / 2, extent), Rect2(Vector2(0, 3 * cell.y), cell))
	var repair := quote - _delivery_fee
	_text(Vector2(21, 146), "派送费", 10, SOFT)
	_text(Vector2(21, 146), Estate.money(_delivery_fee), 11, MONEY, 106, HORIZONTAL_ALIGNMENT_RIGHT)
	_text(Vector2(21, 165), "维修费", 10, SOFT)
	_text(Vector2(21, 165), Estate.money(repair), 11, MONEY, 106, HORIZONTAL_ALIGNMENT_RIGHT)
	draw_line(Vector2(21, 173), Vector2(128, 173), Color("#50515e"))
	_text(Vector2(21, 191), "合计", 11, LIGHT)
	_text(Vector2(21, 191), Estate.money(quote), 13, MONEY, 106, HORIZONTAL_ALIGNMENT_RIGHT)
	draw_rect(ACTION, MINT if not delivered else ROW)
	if focused == ORDER:
		draw_rect(ACTION.grow(-0.5), LIGHT, false, 1)
	_text(ACTION.position + Vector2(0, 18), "已送达" if delivered else "确认派送", 12, BG if not delivered else MINT, ACTION.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	_button(UPGRADE_ROW, "升级为高级会员", focused == UPGRADE)
	if not feedback.is_empty():
		draw_rect(Rect2(14, 179, 122, 24), ROW)
		_text(Vector2(13, 195), feedback, 10, Color("#f1b39e"), 124, HORIZONTAL_ALIGNMENT_CENTER)
