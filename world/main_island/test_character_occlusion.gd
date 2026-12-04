extends SceneTree
## Run with the graphical renderer and --fixed-fps 60 to check the player coverage and whole-object fading.

var failed := false


func _initialize() -> void:
	run.call_deferred()


func frame(ticks := 20) -> Image:
	for i in ticks:
		await process_frame
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image()


func sample(image: Image, actor: Node2D, point: Vector2) -> Vector3:
	var transform := root.get_stretch_transform() * actor.get_global_transform_with_canvas()
	var pixel := image.get_pixelv(Vector2i(transform * point))
	return Vector3(pixel.r, pixel.g, pixel.b)


func check(condition: bool, message: String) -> void:
	if not condition:
		failed = true
		push_error(message)


func run() -> void:
	var street := Node2D.new()
	street.y_sort_enabled = true
	root.add_child(street)
	var player := preload("res://characters/polo_man/PoloMan.tscn").instantiate() as CharacterRig
	var npc := preload("res://characters/coffee_clerk/CoffeeClerk.tscn").instantiate() as CharacterRig
	player.add_child(preload("res://characters/OcclusionReveal.tscn").instantiate())
	street.add_child(player)
	street.add_child(npc)
	street.process_mode = Node.PROCESS_MODE_DISABLED
	player.position = Vector2(-8030, 3000)
	npc.position = player.position + Vector2(85, 4)
	var camera := preload("res://world/follow_camera.gd").new()
	camera.position = player.position + Vector2(35, -15)
	camera.zoom = Vector2(0.75, 0.75)
	street.add_child(camera)
	player.get_node("OcclusionReveal").follow_camera = camera
	camera.make_current()
	camera.force_update_scroll()

	var wall := Polygon2D.new()
	wall.z_index = player.z_index
	wall.position = player.position + Vector2(0, 40)
	wall.polygon = PackedVector2Array([Vector2(-200, -145), Vector2(220, -145),
			Vector2(220, 80), Vector2(-200, 80)])
	wall.color = Color("9b4630")
	var building := Node2D.new()
	street.add_child(building)
	building.position = wall.position
	wall.position = Vector2.ZERO
	building.add_child(wall)
	var sign := Polygon2D.new()
	sign.z_index = wall.z_index + 1
	sign.position = Vector2(-65, -75)
	sign.polygon = PackedVector2Array([Vector2(-7, -7), Vector2(7, -7), Vector2(7, 7), Vector2(-7, 7)])
	sign.color = Color.SEA_GREEN
	building.add_child(sign)
	building.hide()
	var clear := await frame()
	building.show()
	var entering := await frame(5)
	var covered := await frame()
	var paint := Vector3(wall.color.r, wall.color.g, wall.color.b)
	var chest := Vector2(0, -36)
	var original := sample(clear, player, chest)
	var blended := sample(covered, player, chest)
	var mid := sample(entering, player, chest).distance_to(paint)
	check(mid > 0.01 and mid < blended.distance_to(paint) - 0.01,
			"Entering cover must render an intermediate opacity")
	check(original.distance_to(paint) > 0.15, "The test pose needs contrast against the wall")
	check(blended.distance_to(original) < original.distance_to(paint) * 0.30,
			"The fully covered player should be revealed")
	check(blended.distance_to(original) > 0.015, "Some foreground should remain visible")
	check(sample(covered, player, Vector2(-110, -36)).distance_to(paint) > 0.1,
			"The entire wall must fade well beyond the player's silhouette")
	check(sample(covered, sign, Vector2.ZERO).distance_to(Vector3(sign.color.r, sign.color.g, sign.color.b)) > 0.1,
			"A separate sign on the same building must fade with its wall")
	var other := wall.duplicate() as Polygon2D
	other.position = npc.position + Vector2(0, 60)
	other.polygon = PackedVector2Array([Vector2(-22, -120), Vector2(22, -120), Vector2(22, 0), Vector2(-22, 0)])
	street.add_child(other)
	var neighbors := await frame()
	check(sample(neighbors, npc, chest).distance_to(paint) < 0.01,
			"The separate wall covering only an NPC must stay opaque")

	# A second prop's bounds overlap the player, but its transparent opening doesn't block any ink.
	var foliage := Image.create_empty(100, 100, false, Image.FORMAT_RGBA8)
	foliage.fill(Color.DARK_GREEN)
	foliage.fill_rect(Rect2i(25, 10, 50, 80), Color.TRANSPARENT)
	var tree := Sprite2D.new()
	tree.texture = ImageTexture.create_from_image(foliage)
	tree.position = player.position + Vector2(0, 4)
	tree.offset.y = -20
	tree.z_index = wall.z_index + 1
	street.add_child(tree)
	var branches := await frame()
	var green := Vector3(Color.DARK_GREEN.r, Color.DARK_GREEN.g, Color.DARK_GREEN.b)
	check(sample(branches, tree, Vector2(40, -35)).distance_to(green) < 0.01,
			"A transparent gap must not select the neighboring tree")
	tree.position.x += 46
	var both := await frame()
	check(sample(both, tree, Vector2(40, -35)).distance_to(green) > 0.1,
			"Both overlapping opaque objects must fade over their full extent")
	tree.free()

	# Leave just the outstretched hand on the far side of an opaque edge.
	var shape := wall.polygon
	player.pose_hand(CharacterRig.Hand.LEFT, Vector2(58, -24), 0, false)
	wall.polygon = PackedVector2Array([Vector2(-200, -145), Vector2(24, -145),
			Vector2(24, 80), Vector2(-200, 80)])
	var recovering := await frame(5)
	var restoring := sample(recovering, player, chest).distance_to(paint)
	check(restoring > 0.01 and restoring < blended.distance_to(paint) - 0.01,
			"Leaving cover must restore opacity over several frames")
	var edge := wall.polygon
	wall.polygon = shape
	var reversed := await frame(2)
	var returning := sample(reversed, player, chest).distance_to(paint)
	check(returning > restoring and returning < blended.distance_to(paint) - 0.01,
			"Re-entering mid-recovery must continue from the current opacity")
	wall.polygon = edge
	var partial := await frame()
	check(sample(partial, player, chest).distance_to(paint) < 0.01, "An exposed hand must prevent a reveal")
	# A second item covers the remaining hand. Neither item alone covers the player.
	var post := Polygon2D.new()
	post.z_index = wall.z_index
	post.position = wall.global_position + Vector2(24, 1)
	post.polygon = PackedVector2Array([Vector2(0, -145), Vector2(14, -145), Vector2(14, 80), Vector2(0, 80)])
	post.color = wall.color
	street.add_child(post)
	var combined := await frame()
	check(sample(combined, player, chest).distance_to(original) < original.distance_to(paint) * 0.3,
			"Overlapping scenery must collectively cover the player")
	post.free()
	player.rest_hand(CharacterRig.Hand.LEFT)
	wall.polygon = shape

	# Translucent glass still lets the character show through.
	wall.color.a = 0.65
	var glass := await frame()
	var reveal: Node2D = player.get_node("OcclusionReveal")
	reveal.hide()
	var plain_glass := await frame()
	check(sample(glass, player, chest).distance_to(sample(plain_glass, player, chest)) < 0.01,
			"Translucent scenery alone must not trigger a reveal")
	reveal.show()
	wall.color.a = 1

	# Change depth without changing which pixels the wall occupies.
	building.position.y -= 85
	wall.offset.y += 85
	var front := await frame()
	check(sample(front, player, Vector2(0, -36)).distance_to(sample(clear, player, Vector2(0, -36))) < 0.01,
			"A character in front must retain its original color")
	building.position.y += 85
	wall.offset.y -= 85
	player.hide()
	var hidden := await frame()
	check(sample(hidden, player, Vector2(0, -36)).distance_to(paint) < 0.01,
			"A hidden player must leave no hole in the wall")
	# The parked bike stays under the wall while control transfers to and from it.
	var bike := preload("res://vehicles/beach_cruiser/BeachCruiser.tscn").instantiate() as VehicleChassis
	bike.position = player.position
	bike.heading = 0
	street.add_child(bike)
	player.position.x -= 240
	camera.vehicle = bike
	bike.show_driver(true)
	var bike_hidden := await frame()
	var wall_point := Vector2(-110, -70)
	check(sample(bike_hidden, wall, wall_point).distance_to(paint) > 0.1,
			"A fully covered player-driven bike must fade the entire building")
	# Lower the top edge to expose the rider's head above the covered bike.
	wall.offset.y = 70
	var rider_visible := await frame()
	check(sample(rider_visible, wall, wall_point).distance_to(paint) < 0.01,
			"An exposed rider must keep the wall opaque even when the bike is covered")
	wall.offset.y = 0
	bike.position.x += 205
	var wheel_visible := await frame()
	check(sample(wheel_visible, wall, wall_point).distance_to(paint) < 0.01,
			"An exposed wheel must prevent the reveal")
	bike.position.x -= 205
	await frame()
	camera.vehicle = null
	bike.show_driver(false)
	player.show()
	var dismounted := await frame()
	check(sample(dismounted, wall, wall_point).distance_to(paint) < 0.01,
			"After dismounting the parked bike must release its blocker")
	player.position = bike.position - Vector2(65, 0)
	var walking := await frame()
	check(sample(walking, wall, wall_point).distance_to(paint) > 0.1,
			"After dismounting a covered pedestrian must trigger the effect again")
	print("Checked pedestrian and driven vehicle coverage, riders, dismounts and whole-object fading.")
	street.free()
	quit(int(failed))
