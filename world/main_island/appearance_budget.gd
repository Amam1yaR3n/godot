extends RefCounted

# Share a rendered frame between ambient traffic, pedestrian activation and cabin artwork.
static var _used_frame := -1

static func reserve_dispatch() -> void:
	_used_frame = Engine.get_process_frames()

static func available() -> bool:
	return _used_frame != Engine.get_process_frames()

static func claim() -> bool:
	var frame := Engine.get_process_frames()
	if _used_frame == frame:
		return false
	_used_frame = frame
	return true
