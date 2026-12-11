extends RefCounted


static func bounds_for(bounds: Rect2, screen_transform: Transform2D) -> Rect2:
	var usable := bounds
	if OS.has_feature("web"):
		var fractions = JavaScriptBridge.get_interface("window").keyLentoSafeArea
		if fractions == null:
			return bounds
		# All callers lay out against a full-viewport rect in logical UI units.
		usable = Rect2(bounds.position + Vector2(fractions[0], fractions[1]) * bounds.size,
				Vector2(fractions[2], fractions[3]) * bounds.size)
	elif OS.has_feature("mobile"):
		var screen_area := Rect2(DisplayServer.get_display_safe_area())
		usable = bounds.intersection(screen_transform.affine_inverse() * screen_area)
	return usable if usable.has_area() else bounds


static func watch(node: Node, layout: Callable) -> void:
	if not OS.has_feature("web"):
		return
	var browser := JavaScriptBridge.get_interface("window")
	var callback := JavaScriptBridge.create_callback(func(_args: Array): layout.call_deferred())
	browser.addEventListener("key-lento-safe-area", callback)
	node.tree_exiting.connect(func(): browser.removeEventListener("key-lento-safe-area", callback), CONNECT_ONE_SHOT)
