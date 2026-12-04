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
	print("Checked 36 overlapping lamps, both road polygons, wall and pedestrian shadows, unloading, camera changes and the night shadow budget.")
	quit(int(failed))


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
	second.free()
	lamp.set_strength(0.0)
	var unlit := await shadow_patch(walker.position)
	shadow.hide()
	var no_shadow := await shadow_patch(walker.position)
	if unlit.get_data() != no_shadow.get_data():
		fail("Unloading and switching off the last lamps left a shadow")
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


func check_night_shadows(texture: Texture2D) -> void:
	var world := Node2D.new()
	var evening := preload("res://street_props/nightlife/street_evening.gd").new()
	evening.name = "StreetEvening"
	evening.day_seconds = 0
	world.add_child(evening)
	var lighting := Lighting.new()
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
	var casters := 0
	var skipped: PointLight2D
	for lamp in lamps:
		if not lamp.enabled or not is_equal_approx(lamp.energy, 0.1):
			fail("Assigning shadows changed a light's illumination")
		if lamp.shadow_enabled:
			casters += 1
		elif lamp != lamps[0]:
			skipped = lamp
	if casters != 6 or lamps[0].shadow_enabled or not skipped:
		fail("Expected six decorative shadows in addition to the headlights")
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
