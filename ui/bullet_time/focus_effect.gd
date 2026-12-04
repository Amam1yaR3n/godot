extends Control

const ENTRY_VOLUME_DB := -7.0
const ENTRY_SPEED := 0.8
const HOLD_STRENGTH := 0.83

@onready var _grade := $Grade.material as ShaderMaterial
@onready var _entry: AudioStreamPlayer = $Entry
var _transition: Tween
var strength := 0.0:
	set(value):
		strength = value
		_grade.set_shader_parameter(&"strength", value)


func enter(world_speed: float) -> void:
	if _transition:
		_transition.kill()
	show()
	_entry.volume_db = ENTRY_VOLUME_DB
	# The bass cue already falls in pitch. Keep that sweep audible in the slowed mix.
	_entry.pitch_scale = ENTRY_SPEED / world_speed
	_entry.play()
	_transition = create_tween().set_ignore_time_scale(true)
	_transition.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_transition.tween_property(self, "strength", 1.0, 0.085)
	_transition.tween_property(self, "strength", HOLD_STRENGTH, 0.26)


func leave() -> void:
	_entry.pitch_scale = 1.0
	if not visible or not is_inside_tree():
		return
	if _transition:
		_transition.kill()
	if not can_process():
		_clear()
		return
	_transition = create_tween().set_ignore_time_scale(true)
	_transition.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_transition.tween_property(self, "strength", 0.0, 0.15)
	if _entry.playing:
		_transition.parallel().tween_property(_entry, "volume_db", -60.0, 0.065)
	_transition.tween_callback(_clear)


func _clear() -> void:
	_entry.stop()
	hide()
	strength = 0.0


func _notification(what: int) -> void:
	if what in [NOTIFICATION_PAUSED, NOTIFICATION_DISABLED, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT]:
		if is_node_ready() and visible:
			if _transition:
				_transition.kill()
			_clear()
