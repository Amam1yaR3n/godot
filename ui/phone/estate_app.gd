extends "res://ui/phone/phone_page.gd"

signal map_requested(id: String, destination: bool)

const Registry := preload("res://vehicles/vehicle_registry.gd")
const Models := preload("res://vehicles/vehicle_names.gd")
const LISTINGS := Registry.Garages.LISTINGS
const PHOTO_PATH := "res://ui/phone/estate_photos.png"
const PHOTO_SIZE := Vector2i(528, 444)
const PHOTO_COLUMNS := 3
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
var photos: Texture2D
var listing := 0
var page := Page.LIST
var focus := 0
var message := ""
var _photo_layer := Node2D.new()
var _photo_position := 0.0
var _photo_target := 0
var _slide: Tween
var quoted_price := 0


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_photo_layer)
	_photo_layer.draw.connect(_draw_photos)
	hide()
	visibility_changed.connect(_update_photos)


func _update_photos() -> void:
	photos = load(PHOTO_PATH) if is_visible_in_tree() else null
	_photo_layer.queue_redraw()


func reset() -> void:
	if _slide:
		_slide.kill()
	_photo_position = 0.0
	_photo_target = 0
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
	reveal_area(Rect2(9, 190, 132, 74), INK)
	message = ""
	focus = 0
	queue_redraw()
	return true


func step(direction: int, animate := true) -> void:
	message = ""
	if page == Page.LIST:
		_photo_target += direction
		listing = posmod(_photo_target, LISTINGS.size())
		if _slide:
			_slide.kill()
		if animate and is_visible_in_tree() and not DisplayServer.accessibility_should_reduce_animation():
			_slide = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
			_slide.tween_method(_set_photo_position, _photo_position, float(_photo_target), 0.18).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		else:
			_set_photo_position(_photo_target)
	else:
		focus = wrapi(focus + direction, 0, _options().size())
	queue_redraw()


func navigate(event: InputEvent) -> void:
	if event.is_action_pressed(&"ui_accept"):
		activate(SELECT if page == Page.LIST else OPTION + focus)
	elif event.is_action_pressed(&"ui_left", true) or event.is_action_pressed(&"ui_up", true):
		step(-1, false)
	elif event.is_action_pressed(&"ui_right", true) or event.is_action_pressed(&"ui_down", true):
		step(1, false)


func _option_rect(i: int) -> Rect2:
	return Rect2(15, 258 - 22 * (_options().size() - i), 120, 21)


func press_rect(action: int, point: Vector2) -> Rect2:
	match action:
		PREV: return Rect2(12, 238, 32, 26)
		NEXT: return Rect2(106, 238, 32, 26)
		SELECT: return CARD if CARD.has_point(point) else Rect2(44, 238, 62, 26)
	return _option_rect(action - OPTION)


func target(point: Vector2) -> int:
	if page == Page.LIST:
		for action: int in [PREV, NEXT, SELECT]:
			if press_rect(action, point).has_point(point):
				return action
	else:
		for i in _options().size():
			if _option_rect(i).has_point(point):
				return OPTION + i
	return -1


func activate(action: int) -> void:
	var previous_page := page
	if page == Page.LIST:
		if action == SELECT:
			message = ""
			if _slide:
				_slide.kill()
			_set_photo_position(_photo_target)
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
				if quoted_price != registry.next_garage_price():
					message = "价格已更新"
				elif registry.buy_garage(id()):
					page = Page.LIST
					message = "可在车库的武器箱里换枪"
				else:
					message = "余额不足" if not registry.wallet.can_pay(quoted_price) else "保存失败"
		elif row == 0 and not registry.deeds.has(id()):
			quoted_price = registry.next_garage_price()
			if not registry.wallet.can_pay(quoted_price):
				message = "余额不足"
			else:
				page = Page.CONFIRM
		else:
			map_requested.emit(id(), row == _options().size() - 2)
		focus = 0
	if page != previous_page or not message.is_empty():
		reveal_area(Rect2(9, 169, 132, 95), INK)
	queue_redraw()


func _set_photo_position(value: float) -> void:
	_photo_position = value
	_photo_layer.queue_redraw()


func _draw_photos() -> void:
	if photos:
		var first := floori(_photo_position)
		var shift := roundi((_photo_position - first) * 132)
		_draw_photo_slice(first, shift, 132 - shift, 0)
		_draw_photo_slice(first + 1, 0, shift, 132 - shift)


func _draw_photo_slice(index: int, left: int, width: int, dest_x: int) -> void:
	if width <= 0:
		return
	var slot := posmod(index, LISTINGS.size())
	var cell := Vector2i(slot % PHOTO_COLUMNS, slot / PHOTO_COLUMNS) * PHOTO_SIZE
	var source_scale := PHOTO_SIZE.x / 132
	_photo_layer.draw_texture_rect_region(photos, Rect2(9 + dest_x, 41, width, 111),
			Rect2(cell.x + left * source_scale, cell.y, width * source_scale, PHOTO_SIZE.y))


func _text(at: Vector2, value: String, px: int, color: Color, width := 120.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(get_theme_default_font(), at, value, align, width, px, color)


func _draw() -> void:
	if not registry or not registry.wallet:
		return
	var item: Dictionary = LISTINGS[id()]
	var owned := registry.deeds.has(id())
	var price := registry.next_garage_price()
	draw_rect(Rect2(9, 21, 132, 243), SHEET)
	draw_rect(Rect2(9, 21, 132, 20), INK)
	_text(Vector2(15, 35), "%d 处房产在售" % (LISTINGS.size() - registry.purchased_garages()), 10, SHEET)
	draw_texture_rect_region(ICONS, Rect2(120, 23, 16, 16), Rect2(7 * 48, 0, 48, 48))
	_text(Vector2(15, 168), item.title, 12, INK)
	if owned:
		draw_rect(Rect2(9, 173, 132, 17), MONEY)
		_text(Vector2(15, 185), "已拥有", 10, Color.WHITE)
	else:
		_text(Vector2(15, 188), money(price), 15, MONEY)
	var status := "1 个车位"
	if registry.parked.has(id()):
		var model := registry.parked[id()].scene_file_path.get_file().get_basename()
		status = "已停放 · " + str(Models.MODELS.get(model, ["", model])[1])
	elif owned:
		status = "1 个空车位"
	_text(Vector2(15, 204), status, 10, INK)
	if page == Page.LIST and not message.is_empty():
		_text(Vector2(15, 220), message, 10, INK)
	else:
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
		var heading := "现金 " + money(registry.wallet.balance)
		if page == Page.CONFIRM:
			heading = "购买 " + money(quoted_price) + "？"
		_text(Vector2(16, top - 8), heading if message.is_empty() else message, 10, Color("#9ee2b2") if message.is_empty() else PINK)
		for i in options.size():
			var rect := _option_rect(i)
			if i == focus:
				draw_rect(rect, SHEET)
			_text(rect.position + Vector2(5, 14), options[i], 10, INK if i == focus else SHEET)
			if options[i] == "购买":
				_text(rect.position + Vector2(0, 14), money(price), 10,
						MONEY if i == focus else Color("#9ee2b2"), rect.size.x - 5, HORIZONTAL_ALIGNMENT_RIGHT)
