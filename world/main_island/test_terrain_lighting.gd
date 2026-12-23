extends SceneTree
## Run with a graphical renderer: godot --path . -s res://world/main_island/test_terrain_lighting.gd

const Lighting := preload("res://world/main_island/terrain_lighting.gd")
const Source := preload("res://street_props/nightlife/VenueLight.tscn")
const COUNT := 36
const POWER := 0.021
var failed := false


func _initialize() -> void:
	call_deferred("run")


func run() -> void:
	# Run separately with --fixed-fps 60 -- --test-interpolated-headlights.
	if "--test-interpolated-headlights" in OS.get_cmdline_user_args():
		await check_interpolated_headlights()
		quit(int(failed))
		return
	check_shadow_budget_feedback()
	var world := Node2D.new()
	var city := Node2D.new()
	world.add_child(city)
	for span: Vector2 in [Vector2(-400, 256), Vector2(256, 1256)]:
		var road := Polygon2D.new()
		road.color = Color("8b9398")
		road.polygon = PackedVector2Array([Vector2(span.x, 0), Vector2(span.y, 0),
				Vector2(span.y, 320), Vector2(span.x, 320)])
		city.add_child(road)
	var lighting := Lighting.new()
	lighting._mobile_rendering = "--test-mobile-terrain" in OS.get_cmdline_user_args()
	lighting.prepare(city)
	world.add_child(lighting)
	var ambient := preload("res://street_props/nightlife/street_evening.gd").new()
	ambient.name = "StreetEvening"
	ambient.day_seconds = 0.0
	world.add_child(ambient)

	var image := Image.create_empty(256, 128, false, Image.FORMAT_RGBA8)
	image.fill(Color.WHITE)
	var texture := ImageTexture.create_from_image(image)
	var lamps: Array[PointLight2D] = []
	for i in COUNT:
		var lamp := Source.instantiate() as PointLight2D
		lamp.texture = texture
		lamp.position = Vector2(256, 160)
		lamp.energy = POWER
		lamp.enabled = true
		lamps.append(lamp)
		world.add_child(lamp)
	var wall := LightOccluder2D.new()
	wall.occluder = OccluderPolygon2D.new()
	wall.occluder.polygon = PackedVector2Array([
		Vector2(276, 146), Vector2(280, 146), Vector2(280, 174), Vector2(276, 174)])
	world.add_child(wall)
	root.add_child(world)
	ambient.color = Color("4a547a")

	var crowded := await sample_road()
	if lighting._mobile_rendering:
		var vehicle := preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate() as VehicleChassis
		vehicle.position = Vector2(-3000, -3000)
		world.add_child(vehicle)
		lighting.driven_vehicle = vehicle
		for i in 18:
			await RenderingServer.frame_post_draw
		if not lighting._road_pages.showing or not lighting._road_pages.lit_pages.visible:
			fail("Driving did not draw completed road pages directly")
		var paged := await sample_road()
		for i in crowded.size():
			if paged[i].distance_to(crowded[i]) > 0.015:
				fail("Driving changed overlapping lights at road sample %d: %s vs %s" % [i, paged[i], crowded[i]])
		lighting.driven_vehicle = null
		vehicle.free()
	for i in range(1, COUNT):
		lamps[i].free()
	lamps[0].energy = POWER * COUNT
	var single := await sample_road()
	lamps[0].free()
	var dark := await sample_road()
	for i in crowded.size():
		if crowded[i].distance_to(single[i]) > 0.015:
			fail("Overlapping lights differ from an equal-power lamp at sample %d" % i)
	if crowded[0].distance_to(dark[0]) < 0.15 or crowded[2].distance_to(dark[2]) < 0.15:
		fail("Light is missing on one side of the road seam")
	if crowded[3].distance_to(dark[3]) > 0.015:
		fail("The wall did not shadow the accumulated lights")
	wall.free()
	await check_street_lamp(world)
	await check_moving_camera(world, texture)
	world.free()
	await check_night_shadows(texture)
	if "--test-mobile-terrain" in OS.get_cmdline_user_args():
		check_headlight_cells()
		await check_headlight_batch(texture)
		await check_ground_tracking()
		await check_day_facade(texture)
		await check_fixed_lamps(texture)
		await check_emission_batch()
	print("Checked 36 overlapping lamps, both road polygons, wall and pedestrian shadows, unloading, camera changes and the night shadow budget.")
	quit(int(failed))


func check_interpolated_headlights() -> void:
	Lighting.AppearanceBudget.limited = true
	Engine.physics_ticks_per_second = Lighting.AppearanceBudget.LIMITED_PHYSICS_HZ
	physics_interpolation = true
	var world := Node2D.new()
	var city := Node2D.new()
	world.add_child(city)
	var road := Polygon2D.new()
	road.color = Color("8b9398")
	road.polygon = PackedVector2Array([Vector2(-1000,-600), Vector2(2500,-600), Vector2(2500,900), Vector2(-1000,900)])
	city.add_child(road)
	# Stripes on the far side stay outside the beam. Their period deliberately
	# doesn't divide the page size, so a misplaced recycled page is observable.
	for i in range(-21, 52):
		var stripe := Polygon2D.new()
		stripe.position.x = i * 48
		stripe.polygon = PackedVector2Array([Vector2(-8,-600), Vector2(8,-600), Vector2(8,75), Vector2(-8,75)])
		city.add_child(stripe)
	var evening := preload("res://street_props/nightlife/street_evening.gd").new()
	evening.name = "StreetEvening"
	evening.day_seconds = 0
	world.add_child(evening)
	var lighting := Lighting.new()
	lighting._mobile_rendering = true
	lighting.prepare(city)
	world.add_child(lighting)
	var car := preload("res://vehicles/midengine_supercar/MidengineSupercar.tscn").instantiate() as VehicleChassis
	car.position = Vector2(120, 160)
	car.heading = 0
	var camera := Camera2D.new()
	camera.zoom = Vector2.ONE * 0.8
	camera.process_callback = Camera2D.CAMERA2D_PROCESS_PHYSICS
	car.add_child(camera)
	world.add_child(car)
	lighting.driven_vehicle = car
	root.add_child(world)
	evening.apply_hour(23)
	for i in 24:
		await RenderingServer.frame_post_draw
	var screen := root.get_texture().get_image()
	var scale := Vector2(screen.get_size()) / root.get_visible_rect().size
	var sample := Vector2i(screen.get_size() * 0.5 + Vector2(80, 0) * camera.zoom * scale)
	var parked := screen.get_pixelv(sample).g8
	if parked < 80 or not lighting._road_pages.showing:
		fail("Expected lit, fully populated driving pages")
	var advance := func(): car.position.x += 18.0
	physics_frame.connect(advance)
	var beam_errors := 0
	var road_errors := 0
	for i in 138:
		await RenderingServer.frame_post_draw
		screen = root.get_texture().get_image()
		if absi(screen.get_pixelv(sample).g8 - parked) > 3:
			beam_errors += 1
		var inverse := root.canvas_transform.affine_inverse()
		var row := roundi((root.canvas_transform * Vector2(0, 40)).y * scale.y)
		for x in range(0, screen.get_width(), 8):
			var world_x := (inverse * Vector2((x + 0.5) / scale.x, 0)).x
			var gap := absf(wrapf(world_x, -24, 24))
			var green := screen.get_pixel(x, row).g8
			if (gap < 6 and green < 78) or (gap > 10 and absi(green - 48) > 2):
				road_errors += 1
				break
	physics_frame.disconnect(advance)
	if beam_errors or road_errors:
		fail("Moving headlights changed on %d frames, misplaced road stripes on %d frames" % [beam_errors, road_errors])
	else:
		print("Checked 138 interpolated frames of headlights and recycled road markings.")
	world.free()


func check_shadow_budget_feedback() -> void:
	var world := Node2D.new()
	root.add_child(world)
	var lighting := Lighting.new()
	lighting._mobile_rendering = false
	world.add_child(lighting)
	lighting._shadow_limit = 4
	lighting._night_budget = true
	for i in 3:
		lighting._adjust_shadow_budget(35)
	if lighting._shadow_limit != 2:
		fail("Sustained low FPS should reduce the night shadow budget")
	for i in 12:
		lighting._adjust_shadow_budget(60)
	if lighting._shadow_limit != 4:
		fail("Sustained recovery should restore the night shadow budget")
	world.free()


func check_street_lamp(world: Node2D) -> void:
	var evening = world.get_node("StreetEvening")
	evening.apply_hour(22)
	var walker := preload("res://characters/polo_man/PoloMan.tscn").instantiate()
	walker.position = Vector2(212, 90)
	world.add_child(walker)
	var lamp := preload("res://street_props/StreetLampLight.tscn").instantiate()
	lamp.texture_scale = 0.5
	lamp.position = walker.position + Vector2(-28, 0)
	world.add_child(lamp)
	var distant := preload("res://street_props/StreetLampLight.tscn").instantiate()
	distant.position = Vector2(50000, 20000)
	world.add_child(distant)
	var shadow: Sprite2D = walker.get_node("SunShadow")
	for offset in [Vector2(-28, 0), Vector2(28, 0), Vector2(0, 140)]:
		lamp.position = walker.position + offset
		var actual := await shadow_patch(walker.position)
		shadow.hide()
		var hidden := await shadow_patch(walker.position)
		shadow.show()
		if offset.y != 0:
			if actual.get_data() != hidden.get_data():
				fail("A street shadow remained outside the pool")
		else:
			if actual.get_data() == hidden.get_data():
				fail("The pedestrian's day shadow was missing inside the pool")
			evening.shadow_material.set_shader_parameter("sunlight", 1.0)
			var full_day_shadow := await shadow_patch(walker.position)
			if actual.get_data() != full_day_shadow.get_data():
				fail("The lamp changed the shape or opacity of the day shadow")
			evening.shadow_material.set_shader_parameter("sunlight", 0.0)
	var second := preload("res://street_props/StreetLampLight.tscn").instantiate()
	lamp.position = walker.position
	second.position = walker.position
	world.add_child(second)
	var overlap := await shadow_patch(walker.position)
	evening.shadow_material.set_shader_parameter("sunlight", 1.0)
	var reference := await shadow_patch(walker.position)
	if overlap.get_data() != reference.get_data():
		fail("Overlapping street lamps changed the day shadow")
	evening.shadow_material.set_shader_parameter("sunlight", 0.0)
	if evening._lamp_coverage._pools.size() != 2:
		fail("A distant street lamp allocated a shadow-mask draw item")
	second.free()
	lamp.set_strength(0.0)
	var unlit := await shadow_patch(walker.position)
	shadow.hide()
	var no_shadow := await shadow_patch(walker.position)
	if unlit.get_data() != no_shadow.get_data():
		fail("Unloading and switching off the last lamps left a shadow")
	shadow.show()
	distant.position = walker.position
	var moved_in := await shadow_patch(walker.position)
	if moved_in.get_data() == no_shadow.get_data() or evening._lamp_coverage._used != 1:
		fail("Moving a distant lamp into view failed to reuse a shadow-mask slot")
	distant.free()
	walker.free()
	lamp.free()


func shadow_patch(feet: Vector2) -> Image:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	var scale := Vector2(frame.get_size()) / root.get_visible_rect().size
	return frame.get_region(Rect2i((feet - Vector2(16, 8)) * scale, Vector2(50, 28) * scale))


func check_moving_camera(world: Node2D, texture: Texture2D) -> void:
	var camera := Camera2D.new()
	camera.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	world.add_child(camera)
	var probe := Vector2(940, 160)
	# One lamp crosses the left edge. The distant lamp moves between the
	# second and third batches, whose previous bounds are far apart.
	for i in 31:
		var lamp := PointLight2D.new()
		lamp.texture = texture
		lamp.position = Vector2(220, 160)
		if i == 0:
			lamp.position.x = -120
		elif i == 30:
			lamp.position = probe
		lamp.energy = 0.7
		world.add_child(lamp)
	for zoom_factor: float in [0.5, 0.25]:
		camera.zoom = Vector2.ONE * zoom_factor
		for step: int in [0, 32, 0, 32, 0]:
			camera.position.x = step
			camera.force_update_scroll()
			await RenderingServer.frame_post_draw
			var frame := root.get_texture().get_image()
			var scale := Vector2(frame.get_size()) / root.get_visible_rect().size
			var pixel := Vector2i((root.canvas_transform * probe) * scale)
			var brightness := frame.get_pixelv(pixel).r
			if brightness < 0.45:
				fail("Distant lamp missing on the first frame at x=%d, zoom=%.2f" % [step, zoom_factor])


func check_headlight_cells() -> void:
	var beams := preload("res://world/main_island/headlight_casters.gd").new()
	var car := preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate() as VehicleChassis
	root.add_child(car)
	var test_image := Image.create_empty(16, 16, false, Image.FORMAT_RGBA8)
	var texture := ImageTexture.create_from_image(test_image)
	var lamps := [car.left_headlight, car.right_headlight]
	for i in lamps.size():
		var lamp: PointLight2D = lamps[i]
		lamp.enabled = true
		lamp.shadow_enabled = true
		lamp.shadow_item_cull_mask = 9
		lamp.texture = texture
		lamp.texture_scale = 1.0
		lamp.offset = Vector2.ZERO
		lamp.global_position = Vector2(80 + i * 360, 160)
	var wall := preload("res://world/shadow_caster.gd").new()
	wall.occluder_light_mask = 8
	wall.occluder = OccluderPolygon2D.new()
	wall.occluder.polygon = PackedVector2Array([Vector2(-2,-2), Vector2(2,-2), Vector2(2,2), Vector2(-2,2)])
	root.add_child(wall)
	wall.global_position = car.left_headlight.global_position
	beams.register(wall)
	var parked := preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate() as VehicleChassis
	parked.position = wall.global_position
	root.add_child(parked)
	var hull := parked.get_node("BodyOccluder") as LightOccluder2D
	beams.register(hull)
	beams.update(car)
	if (hull.occluder_light_mask & beams.BEAMS) != beams.LEFT:
		fail("A parked vehicle failed to block another car's headlight")
	beams.unregister(hull)
	parked.free()
	beams.register(wall)
	if (wall.occluder_light_mask & beams.BEAMS) != beams.LEFT:
		fail("Left headlight lost its blocker or tagged it for the opposite light")
	wall.global_position = car.right_headlight.global_position
	wall.force_update_transform()
	beams.update(car)
	if (wall.occluder_light_mask & beams.BEAMS) != beams.RIGHT:
		fail("A moved fence remained in the wrong headlight's cell")
	car.left_headlight.global_position = wall.global_position
	beams.update(car)
	if (wall.occluder_light_mask & beams.BEAMS) != beams.BEAMS:
		fail("A shared blocker was lost from overlapping beams")
	wall.hide()
	beams.update(car)
	if wall.occluder_light_mask != 8:
		fail("A hidden fence still cast a headlight shadow")
	wall.show()
	beams.update(car)
	beams.update(null)
	if wall.occluder_light_mask != 8 or car.left_headlight.shadow_item_cull_mask != 9 or car.right_headlight.shadow_item_cull_mask != 9:
		fail("Leaving the vehicle failed to restore authored masks")
	beams.unregister(wall)
	wall.free()
	car.free()


func check_headlight_batch(texture: Texture2D) -> void:
	var world := Node2D.new()
	root.add_child(world)
	var road := Polygon2D.new()
	road.polygon = PackedVector2Array([Vector2(0,0), Vector2(576,0), Vector2(576,320), Vector2(0,320)])
	world.add_child(road)
	var ambient := CanvasModulate.new()
	ambient.color = Color(0.1, 0.1, 0.1)
	world.add_child(ambient)
	var car := preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate() as VehicleChassis
	car.position = Vector2(-1000, 0)
	world.add_child(car)
	var beams := preload("res://world/main_island/headlight_casters.gd").new()
	beams.prepare(world)
	var lamps := [car.left_headlight, car.right_headlight]
	for i in lamps.size():
		var lamp: PointLight2D = lamps[i]
		lamp.texture = texture
		lamp.offset = Vector2.ZERO
		lamp.global_position = Vector2(250 + i*10, 160)
		lamp.shadow_item_cull_mask = 9
		lamp.energy = 0.42
		lamp.enabled = true
		lamp.shadow_enabled = true
		lamp.show()
	var walls: Array[LightOccluder2D] = []
	for x: int in [232, 284, 308]:
		var wall := preload("res://world/shadow_caster.gd").new()
		wall.position = Vector2(x, 160)
		wall.occluder_light_mask = 8
		wall.occluder = OccluderPolygon2D.new()
		wall.occluder.polygon = PackedVector2Array([Vector2(-2,-10), Vector2(2,-10), Vector2(2,10), Vector2(-2,10)])
		world.add_child(wall)
		beams.register(wall)
		walls.append(wall)
	for phase in 5:
		match phase:
			1:
				walls[0].position.y += 32
				car.left_headlight.position.y -= 12
				walls[0].force_update_transform()
			2: walls[1].hide()
			3:
				walls[1].show()
				walls[1].occluder.cull_mode = OccluderPolygon2D.CULL_CLOCKWISE
			4:
				beams.unregister(walls[0])
				walls[0].free()
		beams.update(car)
		await sample_road()
		var combined := root.get_texture().get_image()
		if phase == 0 and (not beams.batches[beams.LEFT].proxy.visible or not beams.batches[beams.RIGHT].proxy.visible):
			fail("Both headlights must submit the grouped walls")
		beams.update(null)
		var native := await sample_road()
		var original := root.get_texture().get_image()
		if combined.compute_image_metrics(original, false)["max"] > 1:
			fail("Grouped headlights changed the rendered shadows in phase %d" % phase)
		if phase == 0 and (native[0].x > 0.5 or native[3].x > 0.5 or native[1].x < 0.5):
			fail("Headlight fixture did not cast both wall shadows")
		beams.update(car)
	beams.update(null)
	beams.unregister(walls[1])
	beams.unregister(walls[2])
	world.free()


# Sample the ground itself: a correct light mask can hide stale or inverted terrain UVs.
func check_ground_tracking() -> void:
	var world := Node2D.new()
	var city := Node2D.new()
	var mark := Polygon2D.new()
	mark.color = Color.RED
	mark.polygon = PackedVector2Array([Vector2(-4, -4), Vector2(4, -4), Vector2(4, 4), Vector2(-4, 4)])
	mark.position = Vector2(128, 96)
	city.add_child(mark)
	world.add_child(city)
	var lighting := Lighting.new()
	lighting._mobile_rendering = true
	lighting.prepare(city)
	world.add_child(lighting)
	var camera := Camera2D.new()
	camera.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	world.add_child(camera)
	root.add_child(world)
	for zoom_factor: float in [1.0, 0.75]:
		camera.zoom = Vector2.ONE * zoom_factor
		for step: Vector2 in [Vector2.ZERO, Vector2(8, 12), Vector2(2, -6), Vector2(88, 47)]:
			camera.position = step
			camera.force_update_scroll()
			await RenderingServer.frame_post_draw
			var frame := root.get_texture().get_image()
			var scale := Vector2(frame.get_size()) / root.get_visible_rect().size
			var pixel := Vector2i((root.canvas_transform * mark.position) * scale)
			var color := frame.get_pixelv(pixel)
			var outside := Vector2i((root.canvas_transform * (mark.position + Vector2(12, 12))) * scale)
			if color.r < 0.8 or color.g > 0.2 or frame.get_pixelv(outside).r > 0.8:
				fail("Cached terrain misplaced at camera %s and zoom %.2f" % [step, zoom_factor])
	# Expire the coastal animation timer without moving the inland camera.
	lighting._terrain_refresh_at = 0
	await RenderingServer.frame_post_draw
	if lighting._terrain_refresh_at != 0:
		fail("An unchanged inland view redrew the terrain")
	camera.position += Vector2(1.125, 2.375)
	camera.force_update_scroll()
	await RenderingServer.frame_post_draw
	if not lighting._terrain_camera.is_equal_approx(root.canvas_transform):
		fail("A fractional camera offset kept sampling an out-of-phase raster")
	mark.color = Color.GREEN
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var changed := root.get_texture().get_image()
	var screen_scale := Vector2(changed.get_size()) / root.get_visible_rect().size
	var probe := Vector2i((root.canvas_transform * mark.position) * screen_scale)
	if changed.get_pixelv(probe).g < 0.8:
		fail("An edit to visible terrain did not invalidate its cache")
	var tide := Lighting.BeachTide.new()
	tide.material = ShaderMaterial.new()
	tide.points = PackedVector2Array([Vector2(0, 96), Vector2(180, 96)])
	lighting._terrain_layer.add_child(tide)
	await RenderingServer.frame_post_draw
	lighting._terrain_refresh_at = 0
	await RenderingServer.frame_post_draw
	if lighting._terrain_refresh_at == 0:
		fail("Visible coastal animation stopped refreshing")
	# Drive across a page boundary, change a cached marking and animate just
	# the shoreline. Sample the combined terrain through the actual camera.
	var car := preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate() as VehicleChassis
	car.position = Vector2(-3000, -3000)
	world.add_child(car)
	lighting.driven_vehicle = car
	camera.zoom = Vector2.ONE * 2.0
	camera.position = Vector2(68, 48)
	camera.force_update_scroll()
	var shader := Shader.new()
	shader.code = "shader_type canvas_item; uniform float beach_phase; void fragment(){COLOR=vec4(0.,0.,step(1.,beach_phase),1.);}"
	tide.swash.shader = shader
	tide.set_process(false)
	tide.swash.set_shader_parameter("beach_phase", 0.0)
	for i in 18:
		await RenderingServer.frame_post_draw
	if not lighting._road_pages.showing:
		fail("Driving never switched to the populated road pages")
	tide.swash.set_shader_parameter("beach_phase", 2.0)
	lighting._road_pages.next_tide_update = 0
	for i in 3:
		await RenderingServer.frame_post_draw
	probe = Vector2i((root.canvas_transform * mark.position) * screen_scale)
	if root.get_texture().get_image().get_pixelv(probe).b < 0.8:
		fail("Animation stalled on a cached shoreline page")
	tide.free()
	for i in 16:
		await RenderingServer.frame_post_draw
	lighting._terrain_refresh_at = 0
	await RenderingServer.frame_post_draw
	if lighting._terrain_refresh_at != 0:
		fail("Unloading the coast left its refresh timer active")
	mark.color = Color.RED
	mark.position += Vector2(270, 0)
	camera.position += Vector2(256, 0)
	camera.force_update_scroll()
	for i in 16:
		await RenderingServer.frame_post_draw
	probe = Vector2i((root.canvas_transform * mark.position) * screen_scale)
	if not lighting._road_pages.showing or root.get_texture().get_image().get_pixelv(probe).r < 0.8:
		fail("A recycled driving page lost its road marking")
	lighting.driven_vehicle = null
	await RenderingServer.frame_post_draw
	if lighting._road_pages.showing or not lighting._road_pages.pages.is_empty():
		fail("Leaving the vehicle retained the driving pages")
	RenderingServer.frame_pre_draw.disconnect(lighting._update_lights)
	var cache := lighting._road_pages
	var required := Rect2(0, 0, 256, 256)
	var prefetch := Rect2(0, 0, 1024, 256)
	cache.update(prefetch, required, lighting._tides, 0, 64)
	if cache.showing:
		fail("A newly submitted page appeared before the renderer drew it")
	await RenderingServer.frame_post_draw
	cache.update(prefetch, required, lighting._tides, 0, 64)
	if not cache.showing:
		fail("An unfinished offscreen strip hid a completed visible page")
	cache.update(prefetch, Rect2(768, 0, 256, 256), lighting._tides, 0, 64)
	if cache.showing:
		fail("Moving onto a newly submitted page skipped the terrain fallback")
	cache.update(Rect2(-512, -512, 1536, 1536), required, lighting._tides, 0, 64)
	if not cache.showing or cache.pages.size() != 1:
		fail("An oversized prefetch rectangle discarded usable visible terrain")
	world.free()


# A headlight can enter the view in broad daylight. The original window
# anchors and wall receivers must be active before that frame is rendered.
func check_day_facade(texture: Texture2D) -> void:
	var world := Node2D.new()
	var city := Node2D.new()
	world.add_child(city)
	var lighting := Lighting.new()
	lighting.name = "TerrainLighting"
	lighting._mobile_rendering = true
	lighting.prepare(city)
	world.add_child(lighting)
	var building := preload("res://buildings/palm_arcade/PalmArcadeFront.tscn").instantiate()
	building.position = Vector2(260, 220)
	world.add_child(building)
	root.add_child(world)
	await RenderingServer.frame_post_draw
	var batch: Sprite2D = building.get_node("WestWingBatch")
	var east: Sprite2D = building.get_node("EastWing")
	if not batch.visible or east.visible:
		fail("An unlit daytime facade did not use its batch")
	var lamp := PointLight2D.new()
	lamp.position = building.position
	lamp.texture = texture
	world.add_child(lamp)
	await RenderingServer.frame_post_draw
	if batch.visible or not east.visible:
		fail("An arriving light did not restore the individual wall receivers")
	lamp.free()
	await RenderingServer.frame_post_draw
	if not batch.visible or east.visible:
		fail("Removing the light did not restore the daytime facade batch")
	var facade_lamp := Source.instantiate() as PointLight2D
	facade_lamp.texture = texture
	facade_lamp.enabled = true
	facade_lamp.range_item_cull_mask = 1
	facade_lamp.position = Vector2(3500, 120)
	world.add_child(facade_lamp)
	await RenderingServer.frame_post_draw
	if not batch.visible or facade_lamp in lighting._candidate_lights:
		fail("A distant facade lamp should be outside the cached view")
	facade_lamp.position = building.position
	await RenderingServer.frame_post_draw
	if batch.visible or lighting._sources[facade_lamp] == 0:
		fail("Moving a facade lamp into the cached view lost its ground pass")
	facade_lamp.position.x += 3500
	await RenderingServer.frame_post_draw
	if not batch.visible or lighting._sources[facade_lamp] != 0:
		fail("Moving a facade lamp out of view retained its ground pass")
	facade_lamp.texture_scale = 32.0
	await RenderingServer.frame_post_draw
	if lighting._sources[facade_lamp] == 0:
		fail("An offscreen lamp whose footprint expanded into view lost its ground pass")
	facade_lamp.texture_scale = 1.0
	await RenderingServer.frame_post_draw
	if facade_lamp in lighting._candidate_lights:
		fail("A shrunken offscreen lamp remained in nearby cells")
	world.free()


# Compare cached and native wall silhouettes at the same pixels, including
# separated contours, transform/visibility changes and a streamed-out wall.
func check_fixed_lamps(texture: Texture2D) -> void:
	var world := Node2D.new()
	root.add_child(world)
	var ground := Polygon2D.new()
	ground.polygon = PackedVector2Array([Vector2(0, 0), Vector2(520, 0), Vector2(520, 320), Vector2(0, 320)])
	world.add_child(ground)
	var ambient := CanvasModulate.new()
	ambient.color = Color(0.1, 0.1, 0.1)
	world.add_child(ambient)
	var lamp := PointLight2D.new()
	lamp.position = Vector2(256, 160)
	lamp.texture = texture
	lamp.shadow_enabled = true
	lamp.shadow_item_cull_mask = 5 | Lighting.FixedShadows.ORIGINAL_WALL
	world.add_child(lamp)
	var cache := Lighting.FixedShadows.new()
	cache.prepare(world)
	var walls: Array[Lighting.FixedWall] = []
	for x: int in [230, 282]:
		var wall := Lighting.FixedWall.new()
		wall.position = Vector2(x, 160)
		wall.occluder = OccluderPolygon2D.new()
		wall.occluder.polygon = PackedVector2Array([Vector2(-2,-8), Vector2(2,-8), Vector2(2,8), Vector2(-2,8)])
		world.add_child(wall)
		cache.track(wall)
		walls.append(wall)
	var selected: Dictionary[PointLight2D, bool] = {lamp: true}
	for phase in 4:
		if phase == 1:
			walls[0].position.y += 45
		elif phase == 2:
			walls[1].hide()
		elif phase == 3:
			cache.remove_wall(walls[0])
			walls[0].free()
			walls[1].show()
		cache.release(lamp)
		var original := await sample_road()
		cache.update(selected)
		var cached := await sample_road()
		for j in original.size():
			if original[j].distance_to(cached[j]) > 0.015:
				fail("Cached shop shadow disagreed with the live wall at phase %d, sample %d" % [phase, j])
		if original[0].x < 0.5 and phase > 0 or original[3].x < 0.5 and phase == 2:
			fail("Hidden, moved or removed shop wall continued casting")
		if phase == 0 and (original[0].x > 0.5 or original[3].x > 0.5 or original[1].x < 0.5):
			fail("Separated shop walls failed to cast on both sides of the lamp")
	walls[1].hide()
	var door := LightOccluder2D.new()
	door.occluder = walls[1].occluder
	door.occluder_light_mask = 4
	door.position = walls[1].position
	world.add_child(door)
	cache.register(door)
	for live: bool in [true, false, true]:
		selected[lamp] = live
		cache.update(selected)
		var samples := await sample_road()
		if (samples[3].x < 0.5) != live:
			fail("Static and dynamic slots did not separate the moving door")
	cache.unregister(door)
	cache.remove_wall(walls[1])
	world.free()


func check_emission_batch() -> void:
	var windows := preload("res://buildings/lighting/window_lighting.gd").new()
	windows._mobile_batches = true
	var scene := preload("res://buildings/palm_arcade/PalmArcadeFront.tscn")
	var facade := scene.instantiate() as Node2D
	facade.position = Vector2(260, 220)
	root.add_child(facade)
	windows.install(facade)
	var left := facade.get_node("WestWing") as Sprite2D
	var right := facade.get_node("EastWing") as Sprite2D
	var batch := facade.get_child(right.get_index() + 1)
	if batch.get_child_count() != 2 or not batch.get_child(0) is Sprite2D or not batch.get_child(1) is Sprite2D:
		fail("Equal-depth arcade wings did not share a window emission batch")
	else:
		var first: Sprite2D = batch.get_child(0)
		var second: Sprite2D = batch.get_child(1)
		left.hide()
		if first.visible or not second.visible:
			fail("Hiding one facade wing affected the wrong batched windows")
		left.show()
		windows.set_strength(0.4)
		if not first.visible or not is_equal_approx(first.self_modulate.a, 0.4):
			fail("Batched windows lost visibility or evening strength")
	var original := scene.instantiate() as Node2D
	original.position = facade.position
	original.hide()
	root.add_child(original)
	windows._mobile_batches = false
	windows.install(original)
	for strength: float in [0.35, 1.0]:
		windows.set_strength(strength)
		# The whole building fades when it obscures an actor.
		facade.modulate.a = 0.6
		original.modulate.a = 0.6
		original.hide()
		facade.show()
		await RenderingServer.frame_post_draw
		var batched := root.get_texture().get_image().get_data()
		facade.hide()
		original.show()
		await RenderingServer.frame_post_draw
		if batched != root.get_texture().get_image().get_data():
			fail("Window batching changed the faded facade at strength %s" % strength)
	original.free()
	facade.free()
	windows.free()


func check_night_shadows(texture: Texture2D) -> void:
	var world := Node2D.new()
	var evening := preload("res://street_props/nightlife/street_evening.gd").new()
	evening.name = "StreetEvening"
	evening.day_seconds = 0
	world.add_child(evening)
	var lighting := Lighting.new()
	lighting._mobile_rendering = "--test-mobile-terrain" in OS.get_cmdline_user_args()
	var city := Node2D.new()
	world.add_child(city)
	lighting.prepare(city)
	world.add_child(lighting)
	var car := preload("res://vehicles/compact_sedan/CompactSedan.tscn").instantiate() as VehicleChassis
	car.position = Vector2(100, 150)
	car.heading = 0
	world.add_child(car)
	lighting.driven_vehicle = car
	var junction := preload("res://street_props/StreetLampLight.tscn").instantiate() as PointLight2D
	junction.position = Vector2(400, 150)
	world.add_child(junction)
	var lamps: Array[PointLight2D] = []
	for i in 12:
		var lamp := PointLight2D.new()
		lamp.texture = texture
		lamp.energy = 0.1
		lamp.position = Vector2(170 + i, 150)
		lamp.shadow_enabled = i != 0
		world.add_child(lamp)
		lamps.append(lamp)
	root.add_child(world)
	evening.apply_hour(23)
	await RenderingServer.frame_post_draw
	if not (car.left_headlight.shadow_enabled and car.right_headlight.shadow_enabled) or junction.shadow_enabled:
		fail("Only the headlights should use real-time shadows here")
	if lighting._mobile_rendering:
		var actor := CharacterBody2D.new()
		actor.position = Vector2(320, 160)
		actor.velocity = Vector2(50, 0)
		world.add_child(actor)
		lighting._activity_at = 0
		lighting._update_activity(Rect2(0, 0, 576, 320))
		var near_actor := lighting._shadow_score(lamps[1], Vector2(160, 150), Rect2(290, 120, 60, 80))
		var idle := lighting._shadow_score(lamps[2], Vector2(160, 150), Rect2(0, 0, 32, 32))
		var driver := lighting._shadow_score(car.left_headlight, Vector2.ZERO, Rect2())
		if near_actor >= idle or driver >= near_actor:
			fail("Moving subjects and the driver's headlights lost their shadow priority")
		actor.free()
	var casters := 0
	var skipped: PointLight2D
	for lamp in lamps:
		if not lamp.enabled or not is_equal_approx(lamp.energy, 0.1):
			fail("Assigning shadows changed a light's illumination")
		if lamp.shadow_enabled:
			casters += 1
		elif lamp != lamps[0]:
			skipped = lamp
	var expected := 2 if lighting._mobile_rendering else 6
	if casters != expected or lamps[0].shadow_enabled or not skipped:
		fail("Expected %d decorative shadows in addition to the headlights" % expected)
	if skipped:
		world.remove_child(skipped)
		if not skipped.shadow_enabled:
			fail("Removing a budgeted light lost its authored setting")
		world.add_child(skipped)
		await RenderingServer.frame_post_draw
		if skipped.shadow_enabled:
			fail("Reinserting a light bypassed the shadow budget")
	lighting._shadow_limit = 4
	await RenderingServer.frame_post_draw
	var decorative := lamps.filter(func(lamp: PointLight2D): return lamp.shadow_enabled).size()
	if not car.left_headlight.shadow_enabled or not car.right_headlight.shadow_enabled or decorative != 2:
		fail("The mobile budget must keep both headlights and two nearby shadows")
	lighting._shadow_limit = 2
	await RenderingServer.frame_post_draw
	if not car.left_headlight.shadow_enabled or not car.right_headlight.shadow_enabled or lamps.any(
			func(lamp: PointLight2D): return lamp.shadow_enabled):
		fail("Under sustained load both headlights must keep their shadows")
	evening.apply_hour(12)
	await RenderingServer.frame_post_draw
	for i in lamps.size():
		if lamps[i].shadow_enabled != (i != 0):
			fail("Daybreak did not restore the authored shadow settings")
	world.free()


func sample_road() -> Array[Vector3]:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	var scale := Vector2(frame.get_size()) / root.get_visible_rect().size
	var result: Array[Vector3] = []
	for point in [Vector2(220, 160), Vector2(255, 160), Vector2(257, 160), Vector2(320, 160)]:
		var pixel := frame.get_pixelv(Vector2i(point * scale))
		result.append(Vector3(pixel.r, pixel.g, pixel.b))
	return result


func fail(detail: String) -> void:
	push_error(detail)
	failed = true
