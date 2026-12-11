extends "res://shadows/bake_shop_shadows.gd"
## Run headless with --script res://buildings/city_bank/interior/bake_shadows.gd.

const Bank := preload("res://buildings/city_bank/interior/bank_interior.gd")
const BANK_SCENE := "res://buildings/city_bank/interior/CityBankInterior.tscn"


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var scene_path := BANK_SCENE if args.is_empty() else args[0]
	var bank := (load(scene_path) as PackedScene).instantiate() as Bank
	var room := bank.get_node("Room") as Node2D
	var solids := room.get_node("Solids")
	var size := Vector2i(bank.room_size)
	var receivers := Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	receivers.fill(Color.WHITE)
	var samples := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGB8)
	var contact := Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	for body: CollisionPolygon2D in solids.get_children():
		if body.has_meta(&"shadow_height"):
			project_wall(body, bank, samples, contact)
	for node in room.get_children():
		var prop := node as Sprite2D
		if not prop:
			continue
		var depth := int(prop.get_meta(&"shadow_depth", 0))
		var footprint := solids.get_node_or_null(NodePath(prop.name)) as CollisionPolygon2D
		var feet := prop.get_node_or_null("Footprint/Feet") as CollisionShape2D
		if footprint:
			var outline := Rect2(footprint.polygon[0], Vector2.ZERO)
			for point in footprint.polygon:
				outline = outline.expand(point)
			depth = ceili(outline.size.y)
		elif feet and feet.shape is RectangleShape2D:
			depth = ceili((feet.shape as RectangleShape2D).size.y)
		if depth == 0:
			continue
		project_sprite(prop, room, bank, prop, depth, false, receivers, samples, contact)
		for part: Sprite2D in prop.find_children("*", "Sprite2D", true, false):
			project_sprite(part, room, bank, prop, depth, false, receivers, samples, contact)
	var result := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
	for y in size.y:
		for x in size.x:
			var hits := samples.get_pixel(x, y)
			var opacity := maxf(contact.get_pixel(x,y).r, 0.105*(hits.r+hits.g+hits.b))
			if opacity > 0:
				result.set_pixel(x, y, Color(INK, opacity))
	bank.free()
	quit(int(result.save_png(scene_path.get_base_dir().path_join("fitting_shadows.png")) != OK))


func project_wall(wall: CollisionPolygon2D, shop: Interior, samples: Image, contact: Image) -> void:
	# Project the whole continuous footprint so individual art modules cannot leave seams.
	var corners := wall.polygon
	var floor_bounds := Rect2i(Vector2i.ZERO, samples.get_size())
	var height := float(wall.get_meta(&"shadow_height"))
	for i in DIFFUSER.size():
		var shift := (shop.shadow_slope(corners[0]) + Vector2(DIFFUSER[i])) * height
		var outline := corners.duplicate()
		for point in corners:
			outline.append(point + shift)
		var hull := Geometry2D.convex_hull(outline)
		var bounds := Rect2(hull[0], Vector2.ZERO)
		for point in hull:
			bounds = bounds.expand(point)
		var area := Rect2i(bounds.grow(1)).intersection(floor_bounds)
		for y in range(area.position.y, area.end.y):
			for x in range(area.position.x, area.end.x):
				if Geometry2D.is_point_in_polygon(Vector2(x+0.5,y+0.5), hull):
					var hits := samples.get_pixel(x,y)
					hits[i] = 1.0
					samples.set_pixel(x,y,hits)
	var base := Rect2(corners[0], Vector2.ZERO)
	for point in corners:
		base = base.expand(point)
	contact.fill_rect(Rect2i(base.grow(1)).intersection(floor_bounds), Color(0.40,0.40,0.40))
