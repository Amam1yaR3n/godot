extends "res://ui/phone/phone_page.gd"

signal elias_thread_read
signal elias_truck_requested
signal elias_bank_requested
signal ines_thread_read
signal ines_destination_requested(place: String)
signal thread_read
signal new_unread
signal destination_requested
signal job_pin_requested

enum Status { PENDING, UNREAD, READ, MET }
enum Target { BACK = 400, THREAD, PIN, PREVIOUS, NEXT, INES_THREAD, ELIAS_THREAD }

const Ines := preload("res://buildings/side_b_records/ines_job.gd")
const INES_PORTRAIT := preload("res://characters/ines_vega/phone_portrait.png")
const Elias := preload("res://buildings/bait_charter_shack/rewind/elias_job.gd")
const ELIAS_PORTRAIT := preload("res://characters/elias_mora/phone_portrait.png")
const ELIAS_ROW := Rect2(13, 169, 124, 46)
const Mateo := preload("res://vehicles/mateo_job.gd")
const PLACE := "潮线自助洗衣房"
const CONTACT := "马特奥·里奥斯"
const PREVIEW := "刚出院，手头紧吧？"
const PORTRAIT := preload("res://characters/mateo_rios/phone_portrait.png")
const ROW := Rect2(13, 67, 124, 46)
const INES_ROW := Rect2(13, 118, 124, 46)
const CARD := Rect2(17, 153, 115, 88)
const INK := Color("#282633")
const MUTED := Color("#565077")
const ACCENT := Color("#655d94")
const PAPER := Color("#fffcf6")
const CANVAS := Color("#e8e4e3")
const PIN_COLOR := Color("#ac5279")

var status := Status.PENDING
var selected_thread := Target.THREAD
var ines_thread: bool:
	get: return selected_thread == Target.INES_THREAD
var elias_stage := Elias.Stage.FIRST_MEETING
var bank_preview: AtlasTexture
var bank_pinned := false
var ines_stage := Ines.Stage.PENDING
var truck_preview: AtlasTexture
var truck_pinned := false
var elias_preview: AtlasTexture
var elias_pinned := false
var elias_referral_read := false
var ines_preview: AtlasTexture
var ines_shop_preview: AtlasTexture
var ines_carrying := false
var ines_jeweler_preview: AtlasTexture
var ines_jeweler_pinned := false
var ines_pinned := false
var ines_shop_pinned := false
var keyboard_focus := false
var in_thread := false
var map_preview: AtlasTexture
var pinned := false
var job_stage := Mateo.Stage.FIRST_MEETING
var job_preview: AtlasTexture
var job_pinned := false
var job_taken := false
var page := 0
const THREAD_BODY := Rect2(10, 54, 130, 213)
var _delivery: Tween
var _visible_messages := 3
var _box := StyleBoxFlat.new()


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	_box.anti_aliasing = false
	hide()


func open() -> void:
	in_thread = false
	show()
	queue_redraw()


func receive_intro() -> void:
	_visible_messages = 1
	queue_redraw()
	if _delivery:
		_delivery.kill()
	_delivery = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	for count in [2, 3]:
		_delivery.tween_interval(0.9)
		_delivery.tween_callback(_reveal_message.bind(count))


func _reveal_message(count: int) -> void:
	_visible_messages = count
	if in_thread and selected_thread == Target.THREAD and page == 0:
		reveal_area(Rect2(17, 94, 115, 49) if count == 2 else CARD, CANVAS)
	if status == Status.READ and not (is_visible_in_tree() and in_thread and selected_thread == Target.THREAD):
		new_unread.emit()
	queue_redraw()


func has_unread() -> bool:
	return mateo_unread() or ines_unread() or Elias.unread(elias_stage)


func ines_unread() -> bool:
	return Ines.unread(ines_stage) or (ines_stage >= Ines.Stage.INTEL_UNREAD and not elias_referral_read)


func mateo_unread() -> bool:
	return status == Status.UNREAD or Mateo.unread(job_stage)


func latest_page() -> int:
	if selected_thread == Target.ELIAS_THREAD:
		if elias_stage >= Elias.Stage.INTEL_UNREAD:
			return 3
		if Elias.tailing(elias_stage):
			return 2
		return 1 if elias_stage >= Elias.Stage.DONE_UNREAD else 0
	if ines_thread:
		if ines_stage >= Ines.Stage.INTEL_UNREAD:
			return 5
		if Ines.jewelry_job(ines_stage):
			return 3
		if ines_stage >= Ines.Stage.DONE_UNREAD:
			return 2
		return 1 if Ines.active(ines_stage) else 0
	return _mateo_page()


func _mateo_page() -> int:
	if job_stage >= Mateo.Stage.SOLD_UNREAD:
		return 4
	if Mateo.tracker_job(job_stage):
		return 3
	if job_stage >= Mateo.Stage.RETURN_UNREAD:
		return 2
	return 1 if Mateo.awaiting_car(job_stage) else 0


func back() -> bool:
	if not in_thread:
		return false
	in_thread = false
	reveal_area(THREAD_BODY, CANVAS)
	queue_redraw()
	return true


func press_rect(action: int, _point: Vector2) -> Rect2:
	match action:
		Target.BACK: return Rect2(10, 24, 24, 28)
		Target.THREAD: return ROW
		Target.INES_THREAD: return INES_ROW
		Target.ELIAS_THREAD: return ELIAS_ROW
		Target.PIN: return CARD
		Target.PREVIOUS: return Rect2(10, 242, 65, 25)
	return Rect2(75, 242, 65, 25)


func target(point: Vector2) -> int:
	if press_rect(Target.BACK, point).has_point(point):
		return Target.BACK
	if not in_thread:
		if status != Status.PENDING and ROW.has_point(point):
			return Target.THREAD
		if ines_stage != Ines.Stage.PENDING and INES_ROW.has_point(point):
			return Target.INES_THREAD
		if elias_stage != Elias.Stage.FIRST_MEETING and ELIAS_ROW.has_point(point):
			return Target.ELIAS_THREAD
		return -1
	if Rect2(10, 242, 130, 25).has_point(point):
		if point.x < 75 and page > 0:
			return Target.PREVIOUS
		if point.x >= 75 and page < latest_page():
			return Target.NEXT
	if _card_available() and CARD.has_point(point):
		return Target.PIN
	return -1


func activate(id: int) -> void:
	match id:
		Target.BACK:
			get_parent().back()
		Target.THREAD, Target.INES_THREAD, Target.ELIAS_THREAD:
			selected_thread = id as Target
			in_thread = true
			page = latest_page()
			reveal_area(THREAD_BODY, CANVAS)
			if selected_thread == Target.ELIAS_THREAD:
				elias_thread_read.emit()
			elif ines_thread:
				ines_thread_read.emit()
			elif mateo_unread():
				thread_read.emit()
		Target.PIN:
			if _card_available():
				if selected_thread == Target.ELIAS_THREAD:
					if page == 0:
						elias_bank_requested.emit()
					elif page == 2:
						elias_truck_requested.emit()
					else:
						ines_destination_requested.emit(Ines.ELIAS_PLACE)
				elif ines_thread:
					ines_destination_requested.emit(_ines_pin_name())
				elif page in [1, 3] and job_preview:
					job_pin_requested.emit()
				else:
					destination_requested.emit()
		Target.PREVIOUS:
			if page > 0:
				page -= 1
				reveal_area(THREAD_BODY, CANVAS)
		Target.NEXT:
			if page < latest_page():
				page += 1
				reveal_area(THREAD_BODY, CANVAS)
	queue_redraw()


func _ines_pin_name() -> String:
	match page:
		5: return Ines.ELIAS_PLACE
		1: return Ines.SHOP
		3: return Ines.PLACE if ines_carrying else Ines.JEWELER
	return Ines.PLACE


func _card_available() -> bool:
	if selected_thread == Target.ELIAS_THREAD:
		if page == 2:
			return truck_preview != null
		return bank_preview != null if page == 0 else elias_preview != null
	if ines_thread:
		match page:
			5: return elias_preview != null
			1: return ines_shop_preview != null
			3: return ines_preview != null if ines_carrying else ines_jeweler_preview != null
		return ines_preview != null
	if page >= 3:
		return page == 3 and Mateo.tracker_job(job_stage) and job_preview != null
	if page == 1:
		return Mateo.awaiting_car(job_stage)
	return map_preview != null and (page == 2 or _visible_messages == 3)


func navigate(event: InputEvent) -> void:
	if in_thread and event.is_action_pressed(&"ui_left"):
		activate(Target.PREVIOUS)
	elif in_thread and event.is_action_pressed(&"ui_right"):
		activate(Target.NEXT)
	if not in_thread and (event.is_action_pressed(&"ui_down") or event.is_action_pressed(&"ui_up")):
		var rows: Array[int] = []
		if status != Status.PENDING:
			rows.append(Target.THREAD)
		if ines_stage != Ines.Stage.PENDING:
			rows.append(Target.INES_THREAD)
		if elias_stage != Elias.Stage.FIRST_MEETING:
			rows.append(Target.ELIAS_THREAD)
		if not rows.is_empty():
			keyboard_focus = true
			var direction := 1 if event.is_action_pressed(&"ui_down") else -1
			selected_thread = rows[clampi(rows.find(selected_thread) + direction, 0, rows.size() - 1)] as Target
			queue_redraw()
	if event.is_action_pressed(&"ui_accept") and status != Status.PENDING:
		activate(Target.PIN if in_thread else selected_thread)


func _panel(rect: Rect2, color: Color, radius := 4) -> void:
	_box.bg_color = color
	_box.set_corner_radius_all(radius)
	draw_style_box(_box, rect)


func _label(at: Vector2, caption: String, pixels := 10, color := INK) -> void:
	draw_string(get_theme_default_font(), at, caption, HORIZONTAL_ALIGNMENT_LEFT, -1, pixels, color)


func _portrait(center: Vector2, radius: int, texture: Texture2D) -> void:
	var half_size := Vector2.ONE * radius
	draw_texture_rect(texture, Rect2(center - half_size, half_size * 2), false)


func _row(rect: Rect2, texture: Texture2D, title: String, snippet: String, unread: bool, selected: bool) -> void:
	if selected and keyboard_focus:
		_panel(rect.grow(1), ACCENT)
	_panel(rect, PAPER)
	_portrait(rect.position + Vector2(17, 21), 12, texture)
	_label(rect.position + Vector2(34, 18), title, 11)
	_label(rect.position + Vector2(34, 34), snippet, 8, MUTED)
	if unread:
		draw_circle(rect.position + Vector2(115, 11), 3, PIN_COLOR)


func _draw() -> void:
	draw_rect(Rect2(10, 24, 130, 243), CANVAS)
	draw_rect(Rect2(10, 24, 130, 29), PAPER)
	draw_line(Vector2(10, 53), Vector2(139, 53), Color("#c8c2cb"))
	draw_polyline(PackedVector2Array([Vector2(23, 32), Vector2(17, 38), Vector2(23, 44)]), MUTED, 2)
	if not in_thread:
		draw_string(get_theme_default_font(), Vector2(10, 43), "聊么", HORIZONTAL_ALIGNMENT_CENTER, 130, 14, INK)
		if status == Status.PENDING and ines_stage == Ines.Stage.PENDING:
			_label(Vector2(54, 109), "暂无消息", 10, MUTED)
		if status != Status.PENDING:
			var latest := [PREVIEW, "有几辆好车要换东家。", "[位置] " + PLACE]
			var snippet: String = latest[_visible_messages - 1]
			match _mateo_page():
				1: snippet = "[位置] 小杏仁" if job_taken else "[位置] " + Mateo.PARKING_LABEL
				2: snippet = Mateo.CALLBACK
				3: snippet = "下辆车，你来挑。"
				4: snippet = "车收到了。这单结了。"
			_row(ROW, PORTRAIT, CONTACT, snippet, mateo_unread(), selected_thread == Target.THREAD)
		if ines_stage != Ines.Stage.PENDING:
			var snippet := "[位置] " + Ines.PLACE
			if Ines.active(ines_stage):
				snippet = "[位置] " + Ines.SHOP
			elif ines_stage >= Ines.Stage.INTEL_UNREAD:
				snippet = "[位置] " + Ines.ELIAS_PLACE
			elif Ines.jewelry_job(ines_stage):
				snippet = "[位置] " + (Ines.PLACE if ines_carrying else Ines.JEWELER)
			elif ines_stage >= Ines.Stage.DONE_UNREAD:
				snippet = "回唱片行一趟。"
			_row(INES_ROW, INES_PORTRAIT, Ines.CONTACT, snippet, ines_unread(), ines_thread)
		if elias_stage != Elias.Stage.FIRST_MEETING:
			var snippet := "回渔具铺一趟。" if elias_stage >= Elias.Stage.DONE_UNREAD else "[位置] 海崖巷分行"
			if Elias.tailing(elias_stage):
				snippet = "[位置] 运钞车"
			elif elias_stage >= Elias.Stage.INTEL_UNREAD:
				snippet = "以后来铺里买消息。"
			_row(ELIAS_ROW, ELIAS_PORTRAIT, "埃利亚斯·莫拉", snippet, Elias.unread(elias_stage), selected_thread == Target.ELIAS_THREAD)
		return
	var portrait := PORTRAIT
	var speaker := CONTACT
	if ines_thread:
		portrait = INES_PORTRAIT
		speaker = Ines.CONTACT
	elif selected_thread == Target.ELIAS_THREAD:
		portrait = ELIAS_PORTRAIT
		speaker = "埃利亚斯·莫拉"
	_portrait(Vector2(125, 38), 9, portrait)
	draw_string(get_theme_default_font(), Vector2(10, 42), speaker, HORIZONTAL_ALIGNMENT_CENTER, 130, 10, INK)
	var first := PREVIEW
	var lines := ["有几辆好车要换东家。", "想挣这笔，来洗衣房。", "里间找我，见面再聊。"]
	var location := PLACE
	var chart_texture := map_preview
	var located := pinned
	if selected_thread == Target.ELIAS_THREAD:
		if page == 0:
			first = "海崖巷这家。"
			lines = ["拿保险箱里的钱。", "金库锁着，别耽搁。", "拿到就走。"]
			location = "海崖巷分行"
			chart_texture = bank_preview
			located = bank_pinned
		elif page == 2:
			first = "跟上这辆车。"
			lines = ["等押运员打开金库。", "拿到库里的钱就成。"]
			if not truck_preview and Elias.tailing(elias_stage):
				lines.append("等下班车的位置。")
			location = "运钞车"
			chart_texture = truck_preview
			located = truck_pinned
		else:
			first = "这单算你过关。" if page == 1 else "钱拿到了。"
			lines = ["回渔具铺一趟。", "下一单当面跟你谈。"] if page == 1 else ["往后来铺里买消息。", "一条一万。"]
			location = Ines.ELIAS_PLACE
			chart_texture = elias_preview
			located = elias_pinned
	elif ines_thread:
		location = _ines_pin_name()
		chart_texture = ines_preview
		located = ines_pinned
		if page == 0:
			first = "听说你刚出院。"
			lines = ["手头紧？来唱片行。", "到里间找伊内丝。", "有单活儿，当面谈。"]
		elif page == 1:
			first = "步行街这家。"
			lines = ["阳光便利店。", "我要这家收银台的钱。", "拿到了，这单就结。"]
			chart_texture = ines_shop_preview
			located = ines_shop_pinned
		elif page == 2:
			first = "步行街那单，结了。"
			lines = ["回唱片行一趟。", "还有单活儿，当面说。"]
		elif page == 3 and ines_carrying:
			first = "带着货回来。"
			lines = ["唱片行里间，老地方。", "等你来结账。"]
		elif page == 3:
			first = "盐草甸路，喜鹊。"
			lines = ["有保安，先去趟枪店。", "先打碎展柜玻璃，", "再拿件首饰回来卖我。"]
			chart_texture = ines_jeweler_preview
			located = ines_jeweler_pinned
		elif page == 4:
			first = "喜鹊的货收到了。"
			lines = ["珠宝情报也对你开了。", "头一条我请，来拿。"]
		elif page == 5:
			first = "给你介绍个人。"
			lines = ["埃利亚斯·莫拉。", "运钞车的消息归他。", "去渔具铺，提我的名。"]
			chart_texture = elias_preview
			located = elias_pinned
	elif page == 1:
		first = "珊瑚红的那辆小杏仁。"
		lines = ["市政区，五金店对面。", "把那辆车开走，卖给", "城里任意一家喷漆店。"]
		if job_preview:
			chart_texture = job_preview
			location = "小杏仁的位置" if job_taken else Mateo.PARKING_LABEL
			located = job_pinned
		elif Mateo.awaiting_car(job_stage):
			lines = ["车报废了。", "回洗衣房，我给你", "再安排一辆。"]
	elif page == 2:
		first = "车收到了。"
		lines = ["回洗衣房一趟。", "还是里间，见面聊。"]
	elif page == 3:
		first = "下辆车，你来挑。"
		lines = ["用「AI爽窥」扫车。", "找辆带普通追踪器的，", "开到任意喷漆店卖掉。"]
		if job_preview:
			chart_texture = job_preview
			location = "已扫描车辆"
			located = job_pinned
	elif page == 4:
		first = "车收到了。"
		lines = ["高级追踪器也能办了。", "开到我任意一家店，", "要登记，要卖，都行。"]
	_panel(Rect2(17, 65, 115 if page == 1 else 99, 24), PAPER)
	_label(Vector2(23, 81), first)
	if selected_thread == Target.THREAD and page == 0 and _visible_messages < 2:
		return
	_panel(Rect2(17, 94, 115, 49), PAPER)
	for i in lines.size():
		_label(Vector2(23, 108 + 14 * i), lines[i])
	if selected_thread == Target.THREAD and page == 4:
		_panel(Rect2(17, 153, 115, 35), PAPER)
		_label(Vector2(23, 167), "来洗衣房找我。")
		_label(Vector2(23, 181), "第一条豪车情报我请。")
	if latest_page() > 0:
		if page > 0:
			_label(Vector2(18, 258), "‹ 上条", 10, MUTED)
		if page < latest_page():
			_label(Vector2(99, 258), "下条 ›", 10, MUTED)
		elif selected_thread == Target.THREAD and job_stage == Mateo.Stage.CLEARED:
			_label(Vector2(93, 258), "已回访", 10, MUTED)
	elif selected_thread == Target.THREAD and status == Status.MET:
		_label(Vector2(19, 258), "已与马特奥见面", 9, MUTED)
	if selected_thread == Target.THREAD and page == 1 and job_stage >= Mateo.Stage.RETURN_UNREAD:
		_label(Vector2(23, 175), "小杏仁已交车", 10, MUTED)
		return
	if not _card_available():
		return
	_panel(CARD, ACCENT)
	_panel(CARD.grow(-1), PAPER, 3)
	var chart := Rect2(20, 156, 109, 41)
	if chart_texture:
		draw_texture_rect(chart_texture, chart, false)
	var pin := chart.get_center().round()
	draw_colored_polygon(PackedVector2Array([pin + Vector2(-5, -4), pin + Vector2(5, -4), pin]), PIN_COLOR)
	draw_circle(pin + Vector2(0, -6), 6, PIN_COLOR)
	draw_circle(pin + Vector2(0, -6), 2, PAPER)
	_label(Vector2(23, 212), location, 11)
	_panel(Rect2(21, 217, 107, 20), Color("#e5e0ee"), 3)
	_label(Vector2(49, 231), "已设目的地" if located else "设置目的地", 10, MUTED)
