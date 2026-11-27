extends AudioStreamPlayer

@onready var riding_gain := volume_linear
var cadence := 0.0
var gain := 0.0


func _ready() -> void:
	set_physics_process(false)


func set_cadence(speed_ratio: float) -> void:
	cadence = clampf(speed_ratio, 0.0, 1.0)
	if cadence <= 0.025 or playing:
		return
	volume_linear = 0.0
	pitch_scale = lerpf(0.89, 1.05, cadence)
	play(randf() * stream.get_length())
	set_physics_process(true)


func _physics_process(delta: float) -> void:
	var target := smoothstep(0.025, 0.45, cadence)
	var fade_time := 0.32 if target > gain else 0.24
	gain = move_toward(gain, target, delta / fade_time)
	volume_linear = riding_gain * gain
	pitch_scale = lerpf(pitch_scale, lerpf(0.89, 1.05, cadence), 1.0 - exp(-6.0 * delta))
	if gain == 0.0 and target == 0.0:
		stop()
		set_physics_process(false)
