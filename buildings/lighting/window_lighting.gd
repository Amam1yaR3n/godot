extends Node

signal tint_changed(tint: Color)
signal strength_changed(strength: float)

const LAYOUTS = preload("res://buildings/lighting/windows.json")
const WINDOWS = preload("res://buildings/lighting/windows.png")
const FACADE_MASK := 4
const GROUND_MASK := 1
const SPILL = preload("res://street_props/nightlife/VenueLight.tscn")

var _mobile_batches := OS.has_feature("web") and "--mobile-web-budget" in OS.get_cmdline_user_args()
var _strength := 0.0
var _emission_material := CanvasItemMaterial.new()
var _source_textures: Dictionary[String, ImageTexture] = {}


func _init() -> void:
	_emission_material.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	# Point lights need individual textures. Read back the atlas once and share
	# each cropped light across all instances of that elevation.
	var atlas := WINDOWS.get_image()
	for key: String in LAYOUTS.data:
		var bounds: Array = LAYOUTS.data[key].get("source_light", [])
		if not bounds.is_empty():
			var region := Rect2i(bounds[2], bounds[3], bounds[4], bounds[5])
			_source_textures[key] = ImageTexture.create_from_image(atlas.get_region(region))


func install(building: Node2D) -> void:
	var facade_path: String = building.get_meta(&"host_facade", building.scene_file_path)
	var key := facade_path.get_file().get_basename()
	var layout: Dictionary = LAYOUTS.data.get(key, {})
	if layout.is_empty():
		return
	var panes: Dictionary[Sprite2D, Sprite2D] = {}
	for path: String in layout.layers:
		var facade := building.get_node(path) as Sprite2D
		var bounds: Array = layout.layers[path]
		var pane := Sprite2D.new()
		pane.name = "LitWindows"
		pane.texture = WINDOWS
		pane.centered = false
		pane.offset = facade.offset + Vector2(bounds[0], bounds[1])
		pane.region_enabled = true
		pane.region_rect = Rect2(bounds[2], bounds[3], bounds[4], bounds[5])
		panes[facade] = pane
	_install_panes(panes)

	for path: String in layout.get("animated_signs", []):
		var source := building.get_node(path) as AnimatedSprite2D
		var glow := Sprite2D.new()
		glow.name = "LitSign"
		glow.centered = source.centered
		glow.offset = source.offset
		_attach_emission(source, glow)
		# Follow the rotating pole's current frame, including when it is paused.
		var sync_frame := func():
			glow.texture = source.sprite_frames.get_frame_texture(source.animation, source.frame)
		source.frame_changed.connect(sync_frame)
		sync_frame.call()

	if not layout.pool.is_empty():
		var spill := SPILL.instantiate()
		spill.name = "WindowSpill"
		spill.position = Vector2(layout.pool[0], layout.pool[1])
		spill.color = Color(layout.get("spill_color", "#ffc58a"))
		spill.texture_scale = 0.58
		spill.peak_energy = 0.44
		spill.range_item_cull_mask = GROUND_MASK
		_attach_light(building, spill)

	if layout.has("source_light"):
		var bounds: Array = layout.source_light
		var light := SPILL.instantiate()
		light.name = "WindowSourceLight"
		light.texture = _source_textures[key]
		light.position = Vector2(bounds[0], bounds[1]) + light.texture.get_size() * 0.5
		light.peak_energy = 0.22
		light.range_item_cull_mask = FACADE_MASK | GROUND_MASK
		# Each pane's visibility is already baked into this elevation-shaped light.
		light.shadow_enabled = false
		_attach_light(building, light)

	for sign: Dictionary in layout.get("sign_spills", []):
		var center := Vector2(sign.center[0], sign.center[1])
		var face := Vector2(sign.size[0], sign.size[1])
		var color := Color(sign.color)
		var power := clampf(sqrt(face.x * face.y) / 38.0, 0.32, 1.0)
		var threshold := Vector2(center.x, sign.pavement_y)
		var height := threshold.y - center.y
		var height_loss := 1.0 / (1.0 + height / 135.0)
		_sign_light(building, threshold, Vector2(face.x + 84, 78), color,
				power * height_loss * 0.53, GROUND_MASK)


# Adjacent opaque facade draws normally split the atlas batch. Move only
# lights whose ordering relative to the intervening facade is immaterial.
func _install_panes(panes: Dictionary[Sprite2D, Sprite2D]) -> void:
	var previous: Sprite2D
	for source in panes:
		var glow := panes[source]
		if _mobile_batches and previous and _can_batch(previous, panes[previous], source):
			var anchor := Node2D.new()
			var parent := source.get_parent()
			anchor.position = source.position
			anchor.z_index = source.z_index
			parent.add_child(anchor)
			parent.move_child(anchor, source.get_index() + 1)
			for part: Sprite2D in [previous, source]:
				var pane := panes[part]
				pane.position = part.position - anchor.position
				_attach_emission(anchor, pane)
				pane.visible = part.visible
				part.visibility_changed.connect(func(): pane.visible = part.visible)
			previous = null
		else:
			if previous:
				_attach_emission(previous, panes[previous])
			previous = source
	if previous:
		_attach_emission(previous, panes[previous])


func _can_batch(first: Sprite2D, glow: Sprite2D, second: Sprite2D) -> bool:
	if first.get_parent() != second.get_parent() or first.get_index() + 1 != second.get_index():
		return false
	if first.position.y != second.position.y or first.z_index != second.z_index:
		return false
	for source: Sprite2D in [first, second]:
		if source.get_script() or source.get_child_count() or source.y_sort_enabled or not source.z_as_relative:
			return false
		if source.rotation != 0.0 or source.scale != Vector2.ONE or source.skew != 0.0 or source.modulate != Color.WHITE:
			return false
	var earlier := first.transform * glow.get_rect()
	var later := second.transform * second.get_rect()
	return not earlier.intersects(later, true)


func _sign_light(building: Node2D, at: Vector2, extent: Vector2, color: Color,
		power: float, receivers: int) -> void:
	var light := SPILL.instantiate()
	light.position = at
	light.scale = extent / light.texture.get_size()
	light.color = color
	light.peak_energy = power
	light.range_item_cull_mask = receivers
	_attach_light(building, light)


func _attach_light(building: Node2D, light: PointLight2D) -> void:
	building.add_child(light)
	light.set_strength(_strength)
	strength_changed.connect(light.set_strength)


func _attach_emission(source: Node2D, glow: Sprite2D) -> void:
	glow.material = _emission_material
	glow.self_modulate.a = _strength
	source.add_child(glow)
	tint_changed.connect(glow.set_self_modulate)


func set_strength(value: float) -> void:
	if is_equal_approx(_strength, value):
		return
	_strength = value
	tint_changed.emit(Color(1, 1, 1, value))
	strength_changed.emit(value)
