extends Control

signal map_requested(id: String, destination: bool)

const Registry := preload("res://vehicles/vehicle_registry.gd")
const Models := preload("res://vehicles/vehicle_names.gd")
const LISTINGS := Registry.Garages.LISTINGS
const PHOTOS := preload("res://ui/phone/estate_photos.png")
const ICONS := preload("res://ui/phone/app_icons.png")
const INK := Color("#31283b")
const SHEET := Color("#fff6ef")
const PINK := Color("#ef83ad")
const MONEY := Color("#246344")
const MUTED := Color("#655969")
const CARD := Rect2(9, 41, 132, 196)
const PREV := 100
const NEXT := 101
const SELECT := 102
const OPTION := 103
enum Page { LIST, ACTIONS, CONFIRM }

var registry: Registry
var listing := 0
var page := Page.LIST
var focus := 0
var message := ""


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	hide()


func reset() -> void:
	listing = 0
	page = Page.LIST
	focus = 0
	message = ""
	hide()


func id() -> String:
	return LISTINGS.keys()[listing]


func _options() -> Array[String]:
	var options: Array[String] = []
	if page == Page.CONFIRM:
		options.assign(["确认购买", "取消"])
	else:
		if not registry.deeds.has(id()):
			options.append("购买")
		options.append("设为目的地")
		options.append("在地图上查看")
	return options


static func money(amount: int) -> String:
	var value := str(amount)
	var split := value.length() - 3
	while split > 0:
		value = value.insert(split, ",")
		split -= 3
	return "$" + value


func back() -> bool:
	if page == Page.LIST:
		return false
	page = Page.ACTIONS if page == Page.CONFIRM else Page.LIST
	message = ""
	focus = 0
	queue_redraw()
	return true


func step(direction: int) -> void:
	message = ""
	if page == Page.LIST:
		listing = wrapi(listing + direction, 0, LISTINGS.size())
	else:
		focus = wrapi(focus + direction, 0, _options().size())
	queue_redraw()


func navigate(event: InputEvent) -> void:
	if event.is_action_pressed(&"ui_accept"):
		activate(SELECT if page == Page.LIST else OPTION + focus)
	elif event.is_action_pressed(&"ui_left", true) or event.is_action_pressed(&"ui_up", true):
		step(-1)
	elif event.is_action_pressed(&"ui_right", true) or event.is_action_pressed(&"ui_down", true):
		step(1)


func _option_rect(i: int) -> Rect2:
	return Rect2(15, 258 - 22 * (_options().size() - i), 120, 21)


func target(point: Vector2) -> int:
	if page == Page.LIST:
		if Rect2(12, 238, 32, 26).has_point(point):
			return PREV
		if Rect2(106, 238, 32, 26).has_point(point):
			return NEXT
		if CARD.has_point(point) or Rect2(44, 238, 62, 26).has_point(point):
			return SELECT
	else:
		for i in _options().size():
			if _option_rect(i).has_point(point):
				return OPTION + i
	return -1


func activate(action: int) -> void:
	if page == Page.LIST:
		if action == SELECT:
			page = Page.ACTIONS
			focus = 0
		elif action == PREV or action == NEXT:
			step(-1 if action == PREV else 1)
	elif action >= OPTION and action - OPTION < _options().size():
		var row := action - OPTION
		message = ""
		if page == Page.CONFIRM:
			page = Page.ACTIONS
			if row == 0:
				if registry.buy_garage(id()):
					page = Page.LIST
				else:
					message = "余额不足" if registry.wallet.balance < int(LISTINGS[id()].price) else "保存失败"
		elif row == 0 and not registry.deeds.has(id()):
			if registry.wallet.balance < int(LISTINGS[id()].price):
				message = "余额不足"
			else:
				page = Page.CONFIRM
		else:
			map_requested.emit(id(), row == _options().size() - 2)
		focus = 0
	queue_redraw()


func _text(at: Vector2, value: String, px: int, color: Color, width := 120.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(get_theme_default_font(), at, value, align, width, px, color)


func _draw() -> void:
	if not registry or not registry.wallet:
		return
	var item: Dictionary = LISTINGS[id()]
	var owned := registry.deeds.has(id())
	draw_rect(Rect2(9, 21, 132, 243), SHEET)
	draw_rect(Rect2(9, 21, 132, 20), INK)
	_text(Vector2(15, 35), "%d 处房产在售" % (LISTINGS.size() - registry.deeds.size()), 10, SHEET)
	draw_texture_rect_region(ICONS, Rect2(120, 23, 16, 16), Rect2(7 * 48, 0, 48, 48))
	draw_texture_rect_region(PHOTOS, Rect2(9, 41, 132, 111), Rect2(listing * 264, 0, 264, 222))
	_text(Vector2(15, 168), item.title, 12, INK)
	if owned:
		draw_rect(Rect2(9, 173, 132, 17), MONEY)
		_text(Vector2(15, 185), "已拥有", 10, Color.WHITE)
	else:
		_text(Vector2(15, 188), money(item.price), 15, MONEY)
	var status := "1 个车位"
	if registry.parked.has(id()):
		var model := registry.parked[id()].scene_file_path.get_file().get_basename()
		status = "已停放 · " + str(Models.MODELS.get(model, ["", model])[1])
	elif owned:
		status = "1 个空车位"
	_text(Vector2(15, 204), status, 10, INK)
	_text(Vector2(15, 220), item.area, 10, MUTED)
	if page == Page.LIST:
		draw_rect(Rect2(9, 237, 132, 27), INK)
		_text(Vector2(13, 255), "‹", 17, PINK, 28, HORIZONTAL_ALIGNMENT_CENTER)
		_text(Vector2(43, 254), "选择  %d/%d" % [listing + 1, LISTINGS.size()], 10, SHEET, 64, HORIZONTAL_ALIGNMENT_CENTER)
		_text(Vector2(109, 255), "›", 17, PINK, 28, HORIZONTAL_ALIGNMENT_CENTER)
	else:
		var options := _options()
		var top := _option_rect(0).position.y
		draw_rect(Rect2(9, top - 23, 132, 264 - top + 23), INK)
		var heading := "余额 " + money(registry.wallet.balance)
		if page == Page.CONFIRM:
			heading = "购买 " + money(item.price) + "？"
		_text(Vector2(16, top - 8), heading if message.is_empty() else message, 10, Color("#9ee2b2") if message.is_empty() else PINK)
		for i in options.size():
			var rect := _option_rect(i)
			if i == focus:
				draw_rect(rect, SHEET)
			_text(rect.position + Vector2(5, 14), options[i], 10, INK if i == focus else SHEET)
			if options[i] == "购买":
				_text(rect.position + Vector2(0, 14), money(item.price), 10,
						MONEY if i == focus else Color("#9ee2b2"), rect.size.x - 5, HORIZONTAL_ALIGNMENT_RIGHT)
