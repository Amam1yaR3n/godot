extends AudioStreamPlayer

@onready var full_speed_gain := volume_linear
var target_gain := 0.0
var gain := 0.0


func _ready() -> void:
	set_physics_process(false)


func set_speed(speed_ratio: float) -> void:
	target_gain = smoothstep(0.08, 1.0, speed_ratio)
	if target_gain > 0.0 and not playing:
		volume_linear = 0.0
		play()
		set_physics_process(true)


func _physics_process(delta: float) -> void:
	var fade_seconds := 1.2 if target_gain > gain else 0.8
	gain = move_toward(gain, target_gain, delta / fade_seconds)
	volume_linear = full_speed_gain * gain
	# drive() supplies actual travel each tick. A dismount or interrupted ride fades out too.
	target_gain = 0.0
	if gain == 0.0:
		stop()
		set_physics_process(false)
