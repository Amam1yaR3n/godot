extends Node

# Dominant engine pulses measured in the two recordings before pitch shifting.
const IDLE_HZ := 28.0
const DRIVE_HZ := 49.0
const CRUISE_HZ := 54.0
const START_BLEND_TIME := 0.42
const CRUISE_CUT_DB := 10.0
# Seconds to cover 90% of a change in the requested engine speed.
const REV_FALL_TIME := 0.25
const REV_RISE_TIME := 0.15

@onready var idle: AudioStreamPlayer = $Idle
@onready var drive: AudioStreamPlayer = $Drive

var _fade := 0.0
var _speed_mix := 0.0
var _cruise_cut_db := 0.0


func start() -> void:
	_fade = 0.0
	_speed_mix = 0.0
	_cruise_cut_db = 0.0
	update_mix(0.0, 0.0)
	idle.play()
	drive.play()


func update_mix(speed_ratio: float, delta: float) -> void:
	_fade = move_toward(_fade, 1.0, delta / START_BLEND_TIME)
	var response_time := REV_FALL_TIME if speed_ratio < _speed_mix else REV_RISE_TIME
	_speed_mix = lerpf(speed_ratio, _speed_mix, pow(0.1, delta / response_time))
	var pulse_hz := lerpf(IDLE_HZ, CRUISE_HZ, _speed_mix)
	idle.pitch_scale = pulse_hz / IDLE_HZ
	drive.pitch_scale = pulse_hz / DRIVE_HZ

	# Crossfade engine timbres at a shared pitch through the middle speeds.
	var angle := smoothstep(0.08, 0.82, _speed_mix) * PI / 2.0
	idle.volume_linear = db_to_linear(-2.5) * _fade * maxf(0.0, cos(angle))
	# Ease the running engine back as it takes over from idle. Release the cut slowly
	# so lifting off the throttle does not make the engine sound louder.
	var target_cut := CRUISE_CUT_DB * smoothstep(0.25, 1.0, _speed_mix)
	_cruise_cut_db = maxf(target_cut, _cruise_cut_db - 5.0 * delta)
	drive.volume_linear = db_to_linear(-3.5 - _cruise_cut_db) * _fade * sin(angle)


func stop() -> void:
	idle.stop()
	drive.stop()
