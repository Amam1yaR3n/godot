extends RefCounted

const SPEED := {
	"res://street_props/boundaries/CrossBracePanel.tscn": 108,
	"res://street_props/boundaries/SteelPaling.tscn": 108,
	"res://street_props/boundaries/PierRail.tscn": 86,
	"res://street_props/boundaries/HibiscusHedge.tscn": 58,
	"res://street_props/boundaries/PittosporumHedge.tscn": 58,
	"res://vegetation/hedgerow/HedgeModule.tscn": 58,
	"res://vegetation/hedgerow/BroadHedge.tscn": 58,
	"res://vegetation/hedgerow/RoundedHedge.tscn": 58,
	"res://vegetation/hedgerow/SparseHedge.tscn": 58,
	"res://street_props/residential/ChainLinkPanel.tscn": 102.0,
	"res://street_props/old_street/GateLeaf.tscn": 96.0,
	"res://street_props/boundaries/PicketPanel.tscn": 65.0,
	"res://street_props/boundaries/TimberFence.tscn": 92.0,
	"res://street_props/boundaries/CedarSlatRail.tscn": 78.0,
	"res://street_props/picket_fence/PicketFence.tscn": 70.0,
	"res://street_props/garden_fence/TimberRail.tscn": 80.0,
	"res://street_props/garden_fence/HalfRail.tscn": 70.0,
	"res://street_props/garden_fence/HalfLowRail.tscn": 62.0,
	"res://street_props/garden_fence/HeightTransition.tscn": 75.0,
	"res://street_props/garden_fence/GradedRail.tscn": 80.0,
	"res://street_props/garden_fence/WallRail.tscn": 80.0,
}


static func hit_module(prop: StaticBody2D, point: Vector2, shape: Node) -> int:
	if shape and shape.has_meta(&"module_index"):
		return shape.get_meta(&"module_index")
	if not prop.has_node("RunArt") or prop.run_modules == 1 or prop.piece > 1:
		return 0
	var local := prop.to_local(point)
	var index := roundi(local.y / 20.0) if prop.piece == 1 else roundi(local.x / 32.0)
	return clampi(index, 0, prop.run_modules - 1)


# Intact runs keep their authored single collider until the first impact.
# Divide that exact footprint (including short end caps) at the tile seams.
static func _divide_run(prop: StaticBody2D, vertical: bool) -> void:
	var original: CollisionPolygon2D = prop.get_node("Along" if vertical else "Across")
	var bounds := Rect2(original.polygon[0], Vector2.ZERO)
	for p in original.polygon:
		bounds = bounds.expand(p)
	var axis := Vector2.AXIS_Y if vertical else Vector2.AXIS_X
	var step := 20 if vertical else 32
	for i in prop.run_modules:
		var low := bounds.position
		var high := bounds.end
		low[axis] = maxf(low[axis], (i - 0.5) * step)
		high[axis] = minf(high[axis], (i + 0.5) * step)
		var foot := original.duplicate(0) as CollisionPolygon2D
		foot.name = "ModuleFoot%d" % i
		foot.polygon = PackedVector2Array([low, Vector2(high.x, low.y), high, Vector2(low.x, high.y)])
		foot.set_meta(&"module_index", i)
		var caster := foot.get_node_or_null("LightBarrier") as LightOccluder2D
		if caster:
			caster.occluder = caster.occluder.duplicate()
			caster.occluder.polygon = foot.polygon
		prop.add_child(foot)
	original.disabled = true
	original.hide()


# Leave a subpixel clearance at exposed ends. A car exactly one module wide
# otherwise catches both coplanar corners on the solver's recovery margin.
static func _trim_end(prop: StaticBody2D, index: int, axis: int, upper: bool) -> void:
	var foot := prop.get_node_or_null("ModuleFoot%d" % index) as CollisionPolygon2D
	if not foot or foot.disabled:
		return
	var points := foot.polygon
	var edge := points[2][axis] if upper else points[0][axis]
	for i in points.size():
		if is_equal_approx(points[i][axis], edge):
			points[i][axis] += -0.5 if upper else 0.5
	foot.polygon = points
	var caster := foot.get_node_or_null("LightBarrier") as LightOccluder2D
	if caster:
		caster.occluder.polygon = points


static func knock_out(prop: StaticBody2D, index: int, travel: Vector2, animate: bool) -> void:
	var run: bool = prop.has_node("RunArt") and prop.run_modules > 1 and prop.piece <= 1
	var art := prop.get_node("Art") as Sprite2D
	var panel := art.duplicate(0) as Sprite2D
	panel.material = null
	panel.name = "FallenPanel%d" % index
	var origin := Vector2.ZERO
	if run:
		var vertical: bool = prop.piece == 1
		var cell := (Vector2i.DOWN if vertical else Vector2i.RIGHT) * index
		origin = Vector2(cell * Vector2i(32, 20))
		if not prop.has_node("ModuleFoot0"):
			_divide_run(prop, vertical)
		var foot := prop.get_node("ModuleFoot%d" % index) as CollisionPolygon2D
		foot.disabled = true
		foot.hide()
		var axis := Vector2.AXIS_Y if vertical else Vector2.AXIS_X
		_trim_end(prop, index - 1, axis, true)
		_trim_end(prop, index + 1, axis, false)
		if index > 0:
			var tiles := prop.get_node("RunArt") as TileMapLayer
			panel.frame_coords = tiles.get_cell_atlas_coords(cell)
			tiles.erase_cell(cell)
			prop.get_node("RunShade").erase_cell(cell)
	else:
		prop.collision_layer = 0
		prop.collision_mask = 0
		for child in prop.get_children():
			if child is CollisionShape2D or child is CollisionPolygon2D:
				child.hide()
	if index == 0:
		art.hide()
		var standing_shade := prop.get_node_or_null("Shade") as CanvasItem
		if not standing_shade:
			standing_shade = prop.get_node("SunShadow")
		standing_shade.hide()
	var material_name := prop.scene_file_path.get_file().get_basename()
	if "Hedge" in material_name:
		_scatter_branches(prop,panel,origin,travel,animate)
		panel.free()
		return
	if material_name in ["CrossBracePanel","SteelPaling"]:
		_bend_panel(panel,travel)
	panel.show()
	# Rotate the broken panel around its own middle even for end-anchored rails.
	var middle := panel.get_rect().get_center()
	panel.offset -= middle
	origin += art.position + middle
	var shade := panel.duplicate(0) as Sprite2D
	shade.name = "FallenShadow%d" % index
	shade.modulate = Color(0.18, 0.16, 0.14, 0.20)
	shade.z_as_relative = false
	shade.z_index = 1
	shade.hide()
	prop.add_child(shade)
	prop.add_child(panel)
	var spin := -1.0 if travel.x < 0 else 1.0
	var pose := func(t: float):
		var slide := 1.0 - (1.0 - t) ** 2
		panel.position = (origin + travel * slide + Vector2.UP * (5.0 * sin(t * PI))).round()
		panel.rotation = spin * (0.55 * slide + 0.12 * sin(t * TAU))
		if t > 0.65:
			shade.show()
			shade.position = (origin + travel * slide).round() + Vector2(1, 1)
			shade.rotation = panel.rotation
			panel.z_as_relative = false
			panel.z_index = 1
	pose.call(0.0)
	if animate:
		prop.create_tween().tween_method(pose, 0.0, 1.0, 0.42)
	else:
		pose.call(1.0)


# Work on the selected tile, including the half-width cap and knee-high row.
static func _frame(panel: Sprite2D) -> Image:
	var rect := panel.region_rect if panel.region_enabled else Rect2(Vector2.ZERO,panel.texture.get_size())
	rect.size /= Vector2(panel.hframes,panel.vframes)
	rect.position += Vector2(panel.frame_coords)*rect.size
	return panel.texture.get_image().get_region(Rect2i(rect))


static func _bend_panel(panel: Sprite2D, travel: Vector2) -> void:
	var frame := _frame(panel)
	var box := frame.get_used_rect()
	var bent := Image.create_empty(frame.get_width()+4,frame.get_height()+4,false,Image.FORMAT_RGBA8)
	var side := 1 if travel.x>=0 else -1
	for x in range(box.position.x,box.end.x):
		var t := float(x-box.position.x)/maxi(1,box.size.x-1)
		var bend := 1.0-absf(t*2-1)
		var column := Rect2i(x,box.position.y,1,box.size.y)
		bent.blit_rect(frame,column,column.position+Vector2i(2+roundi(side*bend*2),roundi(bend*4)))
	var corner := panel.get_rect().position
	panel.region_enabled = false
	panel.hframes = 1
	panel.vframes = 1
	panel.texture = ImageTexture.create_from_image(bent)
	panel.centered = false
	panel.offset = corner-Vector2(2,0)


static func _scatter_branches(prop: StaticBody2D, panel: Sprite2D, origin: Vector2, travel: Vector2, animate: bool) -> void:
	var frame := _frame(panel)
	var box := frame.get_used_rect()
	if not box.has_area():
		return
	var start := origin+panel.position+panel.get_rect().position
	var vertical: bool = prop.piece == 1
	var branch_count := 2 if box.size.x < 20 else 3
	var spread := Vector2.DOWN if vertical else Vector2.RIGHT
	var ground := Image.create_empty(32,20,false,Image.FORMAT_RGBA8)
	for i in branch_count:
		var fraction := float(i+.5)/branch_count
		var root: Vector2 = spread*(fraction-.5)*(17 if vertical else box.size.x*.85)
		var stump := Vector2i(Vector2(16,10)+root)
		for j in 4:
			ground.set_pixelv(stump+Vector2i(j/2,-j),Color("#796449"))
			ground.set_pixelv(stump+Vector2i(-j/2,1-j/2),Color("#675c43"))
		ground.set_pixelv(stump+Vector2i(1,-3),Color("#b09168"))
		var centre := Vector2(box.position)+Vector2(box.size)*Vector2(fraction,.39+.09*(i%2))
		var radius := Vector2(maxf(3.0,box.size.x*.24),maxf(3.0,box.size.y*.37))
		var cut := Image.create_empty(frame.get_width(),frame.get_height(),false,Image.FORMAT_RGBA8)
		for y in range(box.position.y,box.end.y):
			for x in range(box.position.x,box.end.x):
				var pixel := Vector2(x,y)
				var uv := (pixel-centre)/radius
				var fringe := .92+.15*sin(uv.angle()*5+i)+.07*sin(uv.angle()*9)
				if uv.length()<=fringe:
					cut.set_pixel(x,y,frame.get_pixel(x,y))
				elif uv.y>0 and uv.y<1.45 and absf(uv.x-.14*sin(uv.y*3))<.16:
					cut.set_pixel(x,y,Color("#886f50"))
		var used := cut.get_used_rect()
		if not used.has_area():
			continue
		var branch := Sprite2D.new()
		branch.texture = ImageTexture.create_from_image(cut.get_region(used))
		var from := start+Vector2(used.position)+Vector2(used.size)*.5
		var to: Vector2 = origin+root+travel*(.34+.18*i)+Vector2(i-1,i%2)
		var angle := (-1 if i%2==0 else 1)*(.8+.22*i)
		prop.add_child(branch)
		var pose := func(t: float):
			branch.position = (from.lerp(to,1-pow(1-t,2))-Vector2(0,sin(t*PI)*3)).round()
			branch.rotation = angle*smoothstep(0,1,t)
			if t>.7:
				branch.z_as_relative = false
				branch.z_index = 1
		pose.call(0)
		if animate:
			prop.create_tween().tween_method(pose,0.0,1.0,.42+.05*i)
		else:
			pose.call(1)
	var stubs := Sprite2D.new()
	stubs.texture = ImageTexture.create_from_image(ground)
	stubs.position = origin
	prop.add_child(stubs)
