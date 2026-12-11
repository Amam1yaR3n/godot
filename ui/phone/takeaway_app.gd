extends "res://ui/phone/phone_page.gd"

signal map_requested
signal paid

const Service := preload("res://world/main_island/takeaway.gd")
const Markers := preload("res://ui/minimap/place_markers.gd")
enum Page { SHOPS, MENU, CART, ORDER }
enum { BACK, ORDER, PREV, NEXT, FOOTER, TRACK, FIRST_ROW }
const LIST := Rect2(13, 63, 124, 132)
var per_page: int:
	get: return 3 if page == Page.CART else 4
const PAPER := Color("#fff9ed")
const YELLOW := Color("#ffcb42")
const INK := Color("#382d27")
const SECONDARY := Color("#705d4e")
const MONEY := Color("#26714a")
const LINE := Color("#e7dac3")
var service: Service
var page := Page.SHOPS
var from_cart := Page.SHOPS
var shop := ""
var sheet := 0
var shop_sheet := 0
var menu_sheet := 0
var rows: Array[Dictionary] = []
var targets: Dictionary[int, Rect2] = {}
var focused := -1
var note := ""


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	hide()


func open() -> void:
	service.refresh()
	shop_sheet = 0
	show()
	_switch(Page.ORDER if service.pending() or service.awaiting_pickup() else Page.SHOPS)


func _switch(next: Page, index := 0) -> void:
	page = next
	sheet = index
	focused = -1
	note = ""
	_refresh()


func _refresh() -> void:
	rows.clear()
	match page:
		Page.SHOPS:
			for name_ in service.shops:
				rows.append({"shop": name_})
		Page.MENU:
			for id in service.menus[shop]:
				rows.append({"shop": shop, "id": id})
		Page.CART:
			for name_: String in service.cart:
				for id: String in service.cart[name_]:
					rows.append({"shop": name_, "id": id})
		Page.ORDER:
			for id: String in service.wallet.delivery.get("order", {}):
				rows.append({"id": id, "qty": service.wallet.delivery.order[id]})
			if service.awaiting_pickup():
				for stack: Dictionary in service.wallet.delivery.ground:
					if stack.get("awaiting", false):
						rows.append(stack)
	sheet = clampi(sheet, 0, _pages() - 1)
	targets.clear()
	targets[BACK] = Rect2(11, 24, 21, 22)
	if page != Page.ORDER and (service.pending() or service.awaiting_pickup()):
		targets[ORDER] = Rect2(102, 24, 37, 22)
	elif page == Page.ORDER and service.pending():
		targets[TRACK] = Rect2(91, 24, 47, 22)
	for i in mini(per_page, rows.size() - sheet * per_page):
		var rect := _row_rect(i)
		var row := rows[sheet * per_page + i]
		var action := FIRST_ROW + i * 2
		match page:
			Page.SHOPS: targets[action] = rect
			Page.MENU, Page.CART:
				targets[action] = Rect2(109, rect.position.y, 28, rect.size.y)
				if service.cart.get(row.shop, {}).has(row.id):
					targets[action + 1] = Rect2(83, rect.position.y, 24, rect.size.y)
	if sheet > 0:
		targets[PREV] = Rect2(13, 195, 38, 18)
	if sheet + 1 < _pages():
		targets[NEXT] = Rect2(99, 195, 38, 18)
	if page != Page.CART or (not service.cart.is_empty() and service.order_status().is_empty()):
		targets[FOOTER] = Rect2(13, 238, 124, 23)
	if not targets.has(focused):
		focused = -1
	queue_redraw()


func step(direction: int) -> void:
	sheet += direction
	_refresh()


func _pages() -> int:
	return maxi(1, ceili(float(rows.size()) / per_page))


func _row_rect(i: int) -> Rect2:
	var height := 44 if page == Page.CART else 33
	return Rect2(13, 63 + i * height, 124, height)


func target(at: Vector2) -> int:
	for action: int in targets:
		if targets[action].has_point(at):
			return action
	return -1


func press_rect(action: int, _point: Vector2) -> Rect2:
	return targets.get(action, Rect2())


func back() -> bool:
	match page:
		Page.MENU, Page.ORDER: _switch(Page.SHOPS, shop_sheet)
		Page.CART: _switch(from_cart, menu_sheet if from_cart == Page.MENU else shop_sheet)
		_: return false
	return true


func navigate(event: InputEvent) -> void:
	var actions := targets.keys()
	if event.is_action_pressed("ui_accept"):
		activate(focused if focused >= 0 else int(actions[mini(2, actions.size() - 1)]))
		return
	var step := 0
	if event.is_action_pressed("ui_down", true) or event.is_action_pressed("ui_right", true):
		step = 1
	elif event.is_action_pressed("ui_up", true) or event.is_action_pressed("ui_left", true):
		step = -1
	if step != 0:
		focused = actions[posmod(actions.find(focused) + step, actions.size())]
		queue_redraw()


func activate(action: int) -> void:
	if not targets.has(action):
		return
	note = ""
	if page == Page.SHOPS:
		shop_sheet = sheet
	elif page == Page.MENU:
		menu_sheet = sheet
	match action:
		BACK: get_parent().back()
		ORDER: _switch(Page.ORDER)
		TRACK: map_requested.emit()
		PREV, NEXT:
			step(1 if action == NEXT else -1)
		FOOTER:
			if page == Page.CART:
				note = service.checkout()
				if note.is_empty():
					_switch(Page.ORDER)
					paid.emit()
				else:
					_refresh()
			elif page == Page.ORDER:
				_switch(Page.SHOPS, shop_sheet)
			else:
				from_cart = page
				_switch(Page.CART)
		_:
			var row := rows[sheet * per_page + floori(float(action - FIRST_ROW) / 2)]
			match page:
				Page.SHOPS:
					shop = row.shop
					_switch(Page.MENU)
				Page.MENU, Page.CART:
					service.change(row.shop, row.id, 1 if (action - FIRST_ROW) % 2 == 0 else -1)
					_refresh()


func _text(x: int, y: int, caption: String, px := 10, color := INK, width := -1) -> void:
	draw_string(get_theme_default_font(), Vector2(x, y), caption, HORIZONTAL_ALIGNMENT_LEFT, width, px, color)


func _draw() -> void:
	if not service or not visible:
		return
	draw_rect(Rect2(10, 24, 130, 242), PAPER)
	draw_rect(Rect2(10, 24, 130, 22), YELLOW)
	_text(16, 39, "‹", 15)
	_text(31, 39, ["美团外卖", shop, "购物车", "订单"][page], 11, INK, 72)
	if page != Page.ORDER and (service.pending() or service.awaiting_pickup()):
		_text(104, 38, "订单", 9)
	elif page == Page.ORDER and service.pending():
		_text(94, 38, "查看地图", 9)
	var sub := "附近商家"
	if page == Page.MENU:
		sub = "%s · %d米" % [service.branches[shop].area, ceili(service.branches[shop].metres)]
	elif page == Page.CART:
		sub = "订单明细"
	elif page == Page.ORDER:
		sub = ("骑手已到 · " if service.waiting and not service.returning else "配送中 · ") + service.rider_location() if service.pending() else "已送达，请到地面取货"
	_text(16, 58, sub, 9, SECONDARY, 120)
	for i in mini(per_page, rows.size() - sheet * per_page):
		_draw_row(i, rows[sheet * per_page + i])
	if rows.is_empty():
		_text(37, 132, "还没有商品" if page != Page.SHOPS else "暂无营业商家", 10, SECONDARY)
	if _pages() > 1:
		if sheet > 0: _text(18, 208, "‹ 上页", 9)
		_text(65, 208, "%d/%d" % [sheet + 1, _pages()], 9, SECONDARY)
		if sheet + 1 < _pages(): _text(101, 208, "下页 ›", 9)
	_draw_footer()
	if targets.has(focused):
		draw_rect(targets[focused].grow(-1), Color("#a35a22"), false, 1)


func _draw_row(i: int, row: Dictionary) -> void:
	var y := int(_row_rect(i).position.y)
	var height := int(_row_rect(i).size.y)
	draw_rect(Rect2(14, y, 122, height - 1), Color("#fffdf7"))
	draw_line(Vector2(15, y + height - 1), Vector2(135, y + height - 1), LINE)
	if page == Page.SHOPS:
		var branch: Dictionary = service.branches[row.shop]
		draw_texture_rect_region(Markers.ATLAS, Rect2(16, y + 5, 22, 22), Markers.tile_region(branch.tile))
		_text(42, y + 12, row.shop, 10, INK, 91)
		_text(42, y + 26, "%d米" % ceili(branch.metres), 9, SECONDARY)
		_text(81, y + 26, "配送 $%d" % branch.fee, 9, MONEY)
		return
	var item := service.product(row.id)
	var icon: Texture2D = item.icon
	var extent := (icon.get_size() * minf(22.0 / icon.get_width(), 23.0 / icon.get_height())).round()
	draw_texture_rect(icon, Rect2((Vector2(27, y + 16) - extent / 2).round(), extent), false)
	_text(41, y + 12, item.title, 10, INK, 94)
	if page == Page.ORDER:
		_text(41, y + 26, "×%d" % row.qty, 9, SECONDARY)
		_text(98, y + 26, "配送中" if service.pending() else "待取货", 9)
		return
	if page == Page.CART:
		_text(41, y + 24, row.shop, 8, SECONDARY, 91)
		y += 11
	var qty: int = service.cart.get(row.shop, {}).get(row.id, 0)
	_text(41, y + 27, "$%d" % service.wallet.purchase_price(item.price), 10, MONEY)
	if qty > 0:
		_text(85, y + 26, "−", 13)
		_text(98, y + 26, str(qty), 9)
	draw_circle(Vector2(121, y + 22), 7, YELLOW)
	draw_rect(Rect2(117, y + 21, 8, 2), INK)
	draw_rect(Rect2(120, y + 18, 2, 8), INK)


func _draw_footer() -> void:
	var quote := service.quote()
	var detail := note
	var title := "购物车 · %d件" % quote.count
	var action := "去结算"
	if page == Page.CART:
		if detail.is_empty():
			detail = "商品 $%d   配送 $%d" % [quote.goods, quote.fees]
		title = "合计 $%d" % (quote.goods + quote.fees)
		var occupied: String = service.order_status()
		action = "付款" if occupied.is_empty() else "已有订单"
		if not occupied.is_empty():
			detail = occupied
	elif page == Page.ORDER:
		title = "附近商家"
		action = "去逛逛"
	elif page == Page.MENU:
		detail = "本店配送 $%d" % service.branches[shop].fee
	_text(16, 230, detail, 9, MONEY if note.is_empty() else Color("#a6492d"), 120)
	draw_rect(Rect2(13, 238, 124, 23), INK)
	draw_rect(Rect2(91, 238, 46, 23), YELLOW if targets.has(FOOTER) else LINE)
	_text(18, 253, title, 10, Color("#a8e4ab") if page == Page.CART else PAPER, 71)
	_text(97, 253, action, 10)
