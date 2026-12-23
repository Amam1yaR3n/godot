extends RefCounted

# Share a rendered frame between ambient traffic, pedestrian activation and cabin artwork.
const LIMITED_PHYSICS_HZ := 20
static var _used_frame := -1
static var limited := false
static var _checked_frame := -1
static var _last_tick := -1
static var _last_idle := 0
static var _background_slot := true


# Spend spare time between physics steps. Never starve streaming if every
# rendered frame carries a physics step (e.g. a 30 Hz WebView).
static func background_slot() -> bool:
	# A deferred driver can run before the island's _process callback.
	var frame := Engine.get_process_frames()
	if frame == _checked_frame:
		return _background_slot
	_checked_frame = frame
	var tick := Engine.get_physics_frames()
	var now := Time.get_ticks_msec()
	_background_slot = tick == _last_tick or now - _last_idle >= 64
	_last_tick = tick
	if _background_slot:
		_last_idle = now
	return _background_slot


static func reserve_dispatch() -> void:
	_used_frame = Engine.get_process_frames()

static func available() -> bool:
	return _used_frame != Engine.get_process_frames()

static func claim() -> bool:
	if limited and not background_slot():
		return false
	var frame := Engine.get_process_frames()
	if _used_frame == frame:
		return false
	_used_frame = frame
	return true
