extends RefCounted

## Mirrors the local user:// ConfigFile saves to Bilibili Toy cloud storage.
## Push is fire-and-forget; pull waits for the browser callback with a frame poll.
## Outside the web export, or when the Toy SDK is absent, every call is a no-op
## and the game keeps using the existing local files.

const PULL_TIMEOUT_MS := 5000

static var _window = null
static var _flush_ref = null
static var _request := 0
static var _save_refs := {}
static var _pull_refs := {}
static var _pull_results := {}


static func ensure_available() -> bool:
	if not OS.has_feature("web") or "--mobile-benchmark" in OS.get_cmdline_user_args():
		return false
	if _window == null:
		_window = JavaScriptBridge.get_interface("window")
	var ready := _window != null and _window.keyLentoCloudSave != null and _window.keyLentoCloudLoad != null
	if ready and _flush_ref == null:
		_flush_ref = JavaScriptBridge.create_callback(_on_flush)
		_window.keyLentoFlushSave = _flush_ref
	return ready


static func push_file(path: String) -> void:
	if not ensure_available():
		return
	var text := _read(path)
	if text.is_empty():
		return
	var req := _next_request()
	var done := JavaScriptBridge.create_callback(func(args: Array): _on_saved(args))
	_save_refs[req] = done
	_window.keyLentoCloudSave(_slot(path), text, req, done)


static func pull_files(paths: Array[String]) -> void:
	if not ensure_available():
		return
	# Start both reads before polling. A missing parent frame or slow network
	# costs at most one timeout and leaves each unavailable local save intact.
	var pending: Dictionary[int, String] = {}
	var deadline := Time.get_ticks_msec() + PULL_TIMEOUT_MS
	for path in paths:
		var req := _next_request()
		pending[req] = path
		var done := JavaScriptBridge.create_callback(func(args: Array): _on_pulled(req, args))
		_pull_refs[req] = done
		_window.keyLentoCloudLoad(_slot(path), req, done)
	for req in pending:
		while not _pull_results.has(req) and Time.get_ticks_msec() < deadline:
			await Engine.get_main_loop().process_frame
		var result: Dictionary = _pull_results.get(req, {})
		_pull_results.erase(req)
		_pull_refs.erase(req)
		var text: String = result.get("text", "")
		if result.get("ok", false) and not text.is_empty():
			_write(pending[req], text)


static func flush_all() -> void:
	push_file("user://personal_vehicles.cfg")
	push_file("user://ammo_upgrades.cfg")


static func _next_request() -> int:
	_request += 1
	return _request


static func _slot(path: String) -> String:
	return path.get_file().get_basename()


static func _read(path: String) -> String:
	if not FileAccess.file_exists(path):
		return ""
	var file := FileAccess.open(path, FileAccess.READ)
	return "" if file == null else file.get_as_text()


static func _write(path: String, text: String) -> void:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file != null:
		file.store_string(text)


static func _on_saved(args: Array) -> void:
	if args.size() > 0:
		_save_refs.erase(int(args[0]))


static func _on_pulled(req: int, args: Array) -> void:
	if not _pull_refs.has(req):
		return
	var ok: bool = args.size() > 1 and args[1] == true
	var text := ""
	if args.size() > 2 and args[2] is String:
		text = args[2]
	_pull_results[req] = {"ok": ok, "text": text}


static func _on_flush(_args: Array) -> void:
	flush_all()
