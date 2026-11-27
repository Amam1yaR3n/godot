extends Marker2D

const FLASH := preload("res://characters/items/muzzle_flash.png")
const FRAME_SIZE := Vector2(32, 26)
const PEAK_END := 0.065
const EMBERS_START := 0.100
const END_TIME := 0.145

var _age := END_TIME
var _playback_speed := 1.0


func _ready() -> void:
	clear_flash()


func flash(playback_speed := 1.0) -> void:
	_age = 0.0
	_playback_speed = playback_speed
	show()
	set_process(true)
	queue_redraw()


func clear_flash() -> void:
	hide()
	set_process(false)


func _process(delta: float) -> void:
	_age += delta * _playback_speed
	if _age >= END_TIME:
		clear_flash()
	else:
		queue_redraw()


func _draw() -> void:
	var frame := 0
	if _age >= EMBERS_START:
		frame = 2
	elif _age >= PEAK_END:
		frame = 1
	var region := Rect2(Vector2(frame * FRAME_SIZE.x, 0), FRAME_SIZE)
	draw_texture_rect_region(FLASH, Rect2(Vector2(0, -13), FRAME_SIZE), region)
