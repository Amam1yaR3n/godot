extends Node2D

const CORE := Color("#fff6d8")
const SPARK := Color("#ffd17d")
const EMBER := Color("#df9452")
const LIFETIME := 0.32

var age := 0.0


func _process(delta: float) -> void:
	age += delta
	if age >= LIFETIME:
		queue_free()
	else:
		queue_redraw()


func _draw() -> void:
	# The arc starts on the wire. Its three tips separate and fall at different speeds.
	if age < 0.055:
		draw_rect(Rect2(-2, -1, 4, 3), CORE)
		draw_rect(Rect2(2, -2, 3, 2), SPARK)
		draw_rect(Rect2(5, -3, 2, 1), CORE)
		draw_rect(Rect2(-4, 1, 2, 2), SPARK)
		draw_rect(Rect2(1, 2, 2, 3), SPARK)
	elif age < 0.11:
		draw_rect(Rect2(0, 0, 2, 1), SPARK)
		draw_rect(Rect2(6, -3, 4, 1), CORE)
		draw_rect(Rect2(7, -2, 2, 1), SPARK)
		draw_rect(Rect2(-7, 3, 3, 2), SPARK)
		draw_rect(Rect2(2, 5, 2, 3), CORE)
	elif age < 0.18:
		draw_rect(Rect2(10, -1, 3, 2), SPARK)
		draw_rect(Rect2(-9, 6, 2, 2), SPARK)
		draw_rect(Rect2(4, 9, 2, 3), SPARK)
	elif age < 0.25:
		draw_rect(Rect2(13, 3, 2, 1), EMBER)
		draw_rect(Rect2(-11, 10, 1, 2), EMBER)
		draw_rect(Rect2(5, 13, 2, 2), SPARK)
	else:
		draw_rect(Rect2(6, 17, 1, 2), EMBER)
