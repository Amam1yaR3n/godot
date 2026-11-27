extends Sprite2D

const KILL_COLOR := Color("#ff574c")
const KNOCKOUT_COLOR := Color("#ffd358")

@onready var marker: Sprite2D = $HitMarker
@onready var timer: Timer = $MarkerTimer


func show_hit_result(killed: bool) -> void:
	marker.show()
	marker.self_modulate = KILL_COLOR if killed else KNOCKOUT_COLOR
	timer.start()


func clear_hit_result() -> void:
	timer.stop()
	marker.hide()
