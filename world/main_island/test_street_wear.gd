extends SceneTree
## Run graphically with --script res://world/main_island/test_street_wear.gd -- [output directory] [--all].
## Samples each atlas region on the streamed island and checks new furniture against static bodies.
const Layout := preload("res://world/main_island/StreetWear.tscn")
var game: Node2D
var output := ""
var survey_all := false
var failed := false

func _initialize() -> void:
	call_deferred("_run")

func _approach(at: Vector2, item_name: StringName) -> Node2D:
	game.player.global_position = at + Vector2(65, 41)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	var block := game.get_node("Objects/StreetWear")
	for tick in 180:
		await physics_frame
		var item := block.get_node_or_null(NodePath(item_name)) as Node2D
		if tick >= 6 and item:
			return item
	return null

func _inspect_sprite(sprite: Sprite2D, save_crop: bool) -> int:
	paused = true
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	assert(frame.get_size() == Vector2i(2304, 1280))
	var screen := root.get_stretch_transform() * sprite.get_global_transform_with_canvas()
	var rect := Rect2i((screen * sprite.get_rect()).abs().grow(1))
	var original := frame.get_region(rect)
	var center := rect.get_center()
	sprite.hide()
	await RenderingServer.frame_post_draw
	var hidden := root.get_texture().get_image().get_region(rect)
	sprite.show()
	paused = false
	var changed := 0
	for y in rect.size.y:
		for x in rect.size.x:
			if original.get_pixel(x,y) != hidden.get_pixel(x,y):
				changed += 1
	if changed > 0 and save_crop and output != "":
		var size := Vector2i(maxi(180,rect.size.x+24),maxi(96,rect.size.y+24))
		frame.get_region(Rect2i(center-size/2,size)).save_png(output.path_join(str(sprite.name)+".png"))
	return changed

func _check_foot(body: StaticBody2D) -> void:
	var foot := body.get_node("Foot") as CollisionPolygon2D
	var shape := ConvexPolygonShape2D.new()
	shape.points = foot.polygon
	var probe := PhysicsShapeQueryParameters2D.new()
	probe.shape = shape
	probe.transform = foot.global_transform
	probe.exclude = [body.get_rid()]
	for hit in body.get_world_2d().direct_space_state.intersect_shape(probe):
		if hit.collider is StaticBody2D:
			failed = true
			push_error("%s overlaps %s at %s" % [body.name,hit.collider.get_path(),body.position])

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	survey_all = args.has("--all")
	for arg in args:
		if arg == "--all":
			continue
		output = arg
		if DirAccess.make_dir_recursive_absolute(output) != OK:
			quit(1)
			return
	game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	game.get_node("StreetEvening").day_seconds = 0
	game.get_node("StreetEvening").apply_hour(12)
	var plan := Layout.instantiate()
	var checked := {}
	for point in plan.get_children():
		var reference := point as Sprite2D
		if reference and not survey_all and checked.has(reference.region_rect):
			continue
		var live := await _approach(point.position,point.name)
		if not live:
			failed = true
			push_error("Missing streamed item %s" % point.name)
		elif reference:
			var count := await _inspect_sprite(live, not checked.has(reference.region_rect))
			print("VIS ",live.name," ",count," at ",live.position)
			if count > 0:
				checked[reference.region_rect] = true
			elif survey_all:
				failed = true
				push_error("Fully occluded placement %s" % live.name)
		else:
			_check_foot(live)
	for point in plan.get_children():
		if point is Sprite2D and not checked.has(point.region_rect):
			failed = true
			push_error("No visible placement for %s" % point.name)
			checked[point.region_rect] = false
	print("Reviewed ",checked.size()," atlas regions and ",plan.get_child_count()," placements.")
	plan.free()
	game.queue_free()
	await process_frame
	await process_frame
	quit(1 if failed else 0)
