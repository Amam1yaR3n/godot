extends Control

const Wanted := preload("res://world/main_island/wanted.gd")
const STARS := preload("res://ui/wanted/stars.png")
const RADIO_CALLS: Array[AudioStream] = [
	preload("res://ui/wanted/police_radio_chirp.wav"),
	preload("res://ui/wanted/police_radio_chirp_2.wav"),
	preload("res://ui/wanted/police_radio_chirp_3.wav"),
	preload("res://ui/wanted/police_radio_chirp_4.wav"),
	preload("res://ui/wanted/police_radio_chirp_5.wav"),
]
const ICON_SIZE := Vector2(11, 13)
const SPACING := 13
var lit := 0
var _level := 0
var _previous := 0
var _rise := 0.0:
	set(value):
		_rise = value
		queue_redraw()
var _offense: Label
var _offense_timer: Tween
var _motion: Tween
@onready var _radio: AudioStreamPlayer = $RadioChirp


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	hide()
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST


func show_level(count: int, blink_off := false) -> void:
	var displayed := 0 if blink_off else count
	if displayed != lit:
		lit = displayed
		queue_redraw()
	if count == _level:
		return
	_previous = _level
	_level = count
	visible = count > 0
	if _motion:
		_motion.kill()
	if not visible:
		_radio.stop()
		return
	if _level > _previous:
		_radio.stream = RADIO_CALLS[mini(_level, RADIO_CALLS.size()) - 1]
		_radio.play()
	_rise = 3.0 if _level > _previous else -2.0
	_motion = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_motion.tween_property(self, "_rise", 0.0, 0.20)


func _draw() -> void:
	var frame := Vector2(STARS.get_width() / 2.0, STARS.get_height())
	for star in Wanted.MAX_LEVEL:
		var source := Rect2(Vector2(frame.x if star < lit else 0.0, 0), frame)
		var changed := star >= mini(_level, _previous) and star < maxi(_level, _previous)
		var y := -roundf(_rise) if changed else 0.0
		draw_texture_rect_region(STARS, Rect2(Vector2(star * SPACING, y), ICON_SIZE), source)

func announce_offense(caption: String) -> void:
	if not _offense:
		_offense = Label.new()
		_offense.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_offense.position = Vector2(0, 14)
		_offense.size.x = size.x
		_offense.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		_offense.add_theme_font_size_override("font_size", 10)
		_offense.add_theme_constant_override("outline_size", 2)
		add_child(_offense)
	_offense.text = caption
	_offense.show()
	if _offense_timer:
		_offense_timer.kill()
	_offense_timer = create_tween()
	_offense_timer.tween_interval(2.0)
	_offense_timer.tween_callback(_offense.hide)
