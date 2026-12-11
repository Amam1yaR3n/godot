extends Control

const Vitals := preload("res://characters/polo_man/vitals.gd")
const ICONS := preload("res://ui/vitals_icons.png")
const ICON_SIZE := 11
const HEALTH := Color("#e5a1c2")
const ARMOR := Color("#72b9f0")
const STAMINA := Color("#77ebd1")
const TIRED_STAMINA := Color("#779d99")
const FOCUS := Color("#a381f4")
const ROW_HEIGHT := 12
const HEALTH_WIDTH := 72
const FOCUS_WIDTH := 44
const EDGE := Color("#251f26")
const TRACK := Color("#463d45")

var _vitals: Vitals
var _last_durability := 0.0
var _broken_width := 0
var _break_alpha := 0.0:
	set(value):
		_break_alpha = value
		queue_redraw()
var _break_tween: Tween


func bind(vitals: Vitals) -> void:
	if _vitals:
		_vitals.changed.disconnect(_vitals_changed)
		_vitals.countdown_changed.disconnect(queue_redraw)
		_vitals.armor.equipped_changed.disconnect(_armor_equipped)
	_vitals = vitals
	if _vitals:
		_vitals.changed.connect(_vitals_changed)
		_vitals.countdown_changed.connect(queue_redraw)
		_vitals.armor.equipped_changed.connect(_armor_equipped)
	_armor_equipped("")


func _armor_equipped(_model: String) -> void:
	if _break_tween:
		_break_tween.kill()
	_break_alpha = 0.0
	_last_durability = _vitals.armor.remaining.get(_vitals.armor.equipped, 0.0) if _vitals else 0.0


func _vitals_changed() -> void:
	var armor := _vitals.armor
	var durability: float = armor.remaining.get(armor.equipped, 0.0)
	if _last_durability > 0.0 and durability <= 0.0 and armor.equipped >= 0 and is_visible_in_tree():
		_broken_width = clampi(roundi(HEALTH_WIDTH * _last_durability / float(armor.MODELS[armor.equipped].capacity)), 1, HEALTH_WIDTH)
		_break_alpha = 1.0
		_break_tween = create_tween().set_ignore_time_scale(true)
		if DisplayServer.accessibility_should_reduce_animation():
			_break_tween.tween_interval(0.24)
			_break_tween.tween_callback(set.bind("_break_alpha", 0.0))
		else:
			_break_tween.tween_interval(0.10)
			_break_tween.tween_property(self, "_break_alpha", 0.0, 0.22)
	_last_durability = durability
	queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree() and _vitals:
		_armor_equipped("")


func _draw() -> void:
	if not _vitals:
		return
	# The icon column and the bars occupy disjoint pixels.
	for row in 3:
		var tint := Color.SILVER if row == 1 and _vitals.exhausted else Color.WHITE
		draw_stat_icon(self, row, Vector2(0, row * ROW_HEIGHT), tint)
	_draw_meter(0, HEALTH_WIDTH, _vitals.health, _vitals.extra_health, HEALTH)
	_draw_armor()
	_draw_meter(1, 51, _vitals.stamina, _vitals.extra_stamina, TIRED_STAMINA if _vitals.exhausted else STAMINA)
	_draw_meter(2, FOCUS_WIDTH, _vitals.focus, _vitals.extra_focus, FOCUS)


func _draw_armor() -> void:
	var armor := _vitals.armor
	var durability := armor.remaining.get(armor.equipped, 0.0) as float
	if durability <= 0.0:
		if _break_alpha > 0.0:
			draw_rect(Rect2(14, 0, HEALTH_WIDTH, 2), Color(TRACK, _break_alpha))
			draw_rect(Rect2(14, 0, _broken_width, 1), Color(ARMOR.lightened(0.25), _break_alpha))
		return
	var capacity := float(armor.MODELS[armor.equipped].capacity)
	var filled := clampi(roundi(HEALTH_WIDTH * durability / capacity), 1, HEALTH_WIDTH)
	# The two bars share the health bar's top border.
	draw_rect(Rect2(13, -1, HEALTH_WIDTH + 2, 3), EDGE)
	draw_rect(Rect2(14, 0, HEALTH_WIDTH, 2), TRACK)
	draw_rect(Rect2(14, 0, filled, 2), ARMOR)


func focus_touch_rect() -> Rect2:
	var width := roundi(FOCUS_WIDTH * _vitals.focus_cap / Vitals.BASE_CAP) if _vitals else FOCUS_WIDTH
	return Rect2(position + Vector2(0, 2 * ROW_HEIGHT - 2), Vector2(16 + width, ROW_HEIGHT + 10))


static func draw_stat_icon(canvas: CanvasItem, row: int, at: Vector2, tint := Color.WHITE, icon_size := ICON_SIZE) -> void:
	var diameter := ICONS.get_width()
	canvas.draw_texture_rect_region(ICONS, Rect2(at, Vector2(icon_size, icon_size)),
			Rect2(0, row * diameter, diameter, diameter), tint)


static func draw_stat_icons(canvas: CanvasItem, stats: PackedInt32Array, at: Vector2, alignment := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	const STEP := ICON_SIZE + 2
	var width := stats.size() * STEP - 2
	if alignment == HORIZONTAL_ALIGNMENT_CENTER:
		at.x = roundf(at.x - width * 0.5)
	elif alignment == HORIZONTAL_ALIGNMENT_RIGHT:
		at.x -= width
	for stat in stats:
		draw_stat_icon(canvas, stat, at)
		at.x += STEP


func _draw_meter(row: int, base_width: int, value: float, bonus: float, tint: Color) -> void:
	var y := row * ROW_HEIGHT
	var locked := row == 1 and _vitals.exhausted
	var bonus_width := roundi(base_width * bonus / Vitals.BASE_CAP)
	if bonus > 0:
		bonus_width = maxi(1, bonus_width)
	var total_width := base_width + bonus_width
	var filled := roundi(base_width * value / Vitals.BASE_CAP)
	if bonus_width > 0 and value > Vitals.BASE_CAP:
		filled = maxi(base_width + 1, filled)
	if locked:
		filled = mini(filled, total_width - 1)
	draw_rect(Rect2(13, y + 2, total_width + 2, 7), EDGE)
	draw_rect(Rect2(14, y + 3, total_width, 5), TRACK)
	if bonus_width > 0:
		draw_rect(Rect2(14 + base_width, y + 3, bonus_width, 5), TRACK.lerp(tint, 0.32))
	if filled > 0:
		draw_rect(Rect2(14, y + 3, mini(filled, base_width), 5), tint)
	if filled > base_width:
		draw_rect(Rect2(14 + base_width, y + 3, filled - base_width, 5), tint.lightened(0.45))
	if bonus_width > 0:
		# Mark the base side so even a one-pixel bonus remains visible.
		draw_rect(Rect2(13 + base_width, y + 3, 1, 2), EDGE)
		draw_rect(Rect2(13 + base_width, y + 6, 1, 2), EDGE)

	var seconds := _vitals.seconds_left(row)
	if seconds > 0:
		var clock := "%d:%02d" % [floori(seconds / 60.0), seconds % 60]
		var baseline := Vector2(18 + total_width, y + 9)
		var font := get_theme_default_font()
		draw_string_outline(font, baseline, clock, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, 2, EDGE)
		draw_string(font, baseline, clock, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, tint)
