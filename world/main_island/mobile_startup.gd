extends Node

# Draw the same Compatibility canvas shaders with and without a shadowed light.
# Keep the island's shader resources alive across the scene change.
const CloudSave := preload("res://web/cloud_save.gd")
const ISLAND := preload("res://world/IslandGame.tscn")
const Traffic := preload("res://world/main_island/traffic.gd")
const Masks := preload("res://characters/occlusion_mask_frames.gd")
const Wardrobe := preload("res://characters/crowd/wardrobe.gd")
# Resource decoding takes about 20 ms on the unthrottled mobile Web profile.
const SLOW_DECODE_US := 50000
const DAY_SHADOW := preload("res://world/day_shadow.gdshader")
const SURFACE_JOIN := preload("res://world/main_island/join_tint.gdshader")
const LAMP_COVERAGE := preload("res://street_props/nightlife/lamp_coverage_add.tres")
const MATERIALS := [
	[null, DAY_SHADOW, preload("res://world/main_island/mobile_terrain_albedo.gdshader"),
		preload("res://world/main_island/mobile_terrain_light_add.gdshader")],
	[preload("res://world/main_island/facade_paint.gdshader"), preload("res://world/frontage_light.gdshader"),
		preload("res://world/pedestrian_light.gdshader"), preload("res://characters/hit_flash.tres")],
	[preload("res://vehicles/painted_rolling.gdshader"), preload("res://vehicles/rolling_tiles.gdshader"),
		preload("res://world/main_island/road_page_light_add.gdshader"), SURFACE_JOIN],
]

func _ready() -> void:
	# Child nodes read saves and start physics as soon as the island enters the tree.
	await CloudSave.pull_files(["user://personal_vehicles.cfg", "user://ammo_upgrades.cfg"])
	if not "--mobile-web-budget" in OS.get_cmdline_user_args():
		get_tree().change_scene_to_packed.call_deferred(ISLAND)
		return
	var target := SubViewport.new()
	target.size = Vector2i(32, 16)
	target.disable_3d = true
	target.world_2d = World2D.new()
	add_child(target)
	var pixels := Image.create_empty(8, 8, false, Image.FORMAT_RGBA8)
	pixels.fill(Color.WHITE)
	var tile := ImageTexture.create_from_image(pixels)
	var light := PointLight2D.new()
	light.texture = tile
	light.texture_scale = 12
	light.position = Vector2(16, 8)
	light.shadow_enabled = true
	target.add_child(light)
	var wall := LightOccluder2D.new()
	wall.occluder = OccluderPolygon2D.new()
	wall.occluder.polygon = PackedVector2Array([Vector2(1, 1), Vector2(3, 1), Vector2(2, 3)])
	target.add_child(wall)
	for batch: Array in MATERIALS:
		var cards: Array[CanvasItem] = []
		# Road joins and the coverage mask render into viewports without lights.
		var unlit_only: Array[CanvasItem] = []
		for i in batch.size():
			var entry: Resource = batch[i]
			var card := Sprite2D.new()
			card.texture = tile
			card.position = Vector2(4 + 8 * i, 8)
			if entry is Material:
				card.material = entry
			elif entry is Shader:
				var material := ShaderMaterial.new()
				material.shader = entry
				for uniform in entry.get_shader_uniform_list():
					if uniform.type == TYPE_OBJECT and uniform.hint_string == "Texture2D":
						material.set_shader_parameter(uniform.name, tile)
				card.material = material
			target.add_child(card)
			cards.append(card)
			if entry == SURFACE_JOIN:
				unlit_only.append(card)
			# Polygons and sprite quads use different WebGL programs.
			if entry == null or entry == DAY_SHADOW or entry == SURFACE_JOIN:
				var patch := Polygon2D.new()
				patch.polygon = PackedVector2Array([Vector2(1, 1), Vector2(6, 1), Vector2(3, 5)])
				patch.material = card.material
				target.add_child(patch)
				cards.append(patch)
				if entry == SURFACE_JOIN:
					unlit_only.append(patch)
		if batch.has(null):
			var plain := CanvasItemMaterial.new()
			plain.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
			for material in [plain, LAMP_COVERAGE]:
				var unlit := Sprite2D.new()
				unlit.texture = tile
				unlit.position = Vector2(28, 12)
				unlit.material = material
				target.add_child(unlit)
				cards.append(unlit)
				if material == LAMP_COVERAGE:
					unlit_only.append(unlit)
		for enabled in [false, true]:
			light.enabled = enabled
			for item in unlit_only:
				item.visible = not enabled
			target.render_target_update_mode = SubViewport.UPDATE_ONCE
			await RenderingServer.frame_post_draw
			await get_tree().process_frame
		for card in cards:
			card.free()
	# Time actual CPU work, excluding network, cloud storage and shader compilation.
	var decode_start := Time.get_ticks_usec()
	Masks.prepare_index()
	var decode_us := Time.get_ticks_usec() - decode_start
	await get_tree().process_frame
	decode_start = Time.get_ticks_usec()
	Wardrobe.prepare_atlases()
	decode_us += Time.get_ticks_usec() - decode_start
	Traffic.AppearanceBudget.limited = decode_us >= SLOW_DECODE_US
	if Traffic.AppearanceBudget.limited:
		Engine.physics_ticks_per_second = Traffic.AppearanceBudget.LIMITED_PHYSICS_HZ
		get_tree().physics_interpolation = true
		if OS.has_feature("web"):
			JavaScriptBridge.get_interface("window").keyLentoStartLowResolution()
	var game := ISLAND.instantiate()
	(game.get_node("Traffic") as Traffic).prepare_models()
	get_tree().change_scene_to_node(game)
