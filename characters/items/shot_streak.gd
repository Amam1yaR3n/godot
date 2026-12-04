extends Node2D

const SWEEP_SPEED := 1500.0
const TAIL_DELAY := 0.036
const TAIL_COLOR := Color("#d18d4540")
const MID_COLOR := Color("#efb25c")
const TIP_COLOR := Color("#fff2c5")

var length_px: float
var _travel_time: float
var _age := 0.0


func _ready() -> void:
	_travel_time = maxf(0.045, length_px / SWEEP_SPEED)
	var duration := _travel_time + TAIL_DELAY
	var sweep := create_tween().set_ignore_time_scale(true)
	sweep.tween_method(_set_age, 0.0, duration, duration)
	sweep.tween_callback(queue_free)


func _set_age(age: float) -> void:
	_age = age
	modulate.a = 1.0 - clampf((_age - _travel_time) / TAIL_DELAY, 0.0, 1.0)
	queue_redraw()


func _draw() -> void:
	# Both ends travel along the click-time ray. Only the tail lingers.
	var head := lerpf(minf(6.0, length_px), length_px, minf(_age / _travel_time, 1.0))
	var tail := length_px * clampf((_age - TAIL_DELAY) / _travel_time, 0.0, 1.0)
	var mid := lerpf(tail, head, 0.65)
	draw_polygon(PackedVector2Array([
		Vector2(tail, 0), Vector2(mid, -0.7), Vector2(head, -1),
		Vector2(head, 1), Vector2(mid, 0.7)
	]), PackedColorArray([TAIL_COLOR, MID_COLOR, TIP_COLOR, TIP_COLOR, MID_COLOR]))
