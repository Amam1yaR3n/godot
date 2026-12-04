extends RefCounted

enum { SEAT, BRANCH, GATE, RAIL, SCREEN, SWING, SLIDE, DOCK, HAMMOCK, RACK }

# Breakable sections in paint order and minimum closing speed.
const PROFILES := {
	"res://street_props/StreetBench.tscn": [SEAT, 2, 84],
	"res://street_props/park_furniture/BackedBenchEast.tscn": [SEAT, 2, 84],
	"res://street_props/park_furniture/BackedBenchWest.tscn": [SEAT, 2, 84],
	"res://street_props/park_furniture/ShortBench.tscn": [SEAT, 2, 84],
	"res://street_props/park_furniture/PicnicTable.tscn": [SEAT, 2, 84],
	"res://street_props/perforated_bench/PerforatedBench.tscn": [SEAT, 2, 84],
	"res://street_props/park_furniture/TreeArcBench.tscn": [SEAT, 3, 84],
	"res://vegetation/kumquat/Kumquat.tscn": [BRANCH, 2, 43],
	"res://vegetation/frangipani/Frangipani.tscn": [BRANCH, 2, 43],
	"res://vegetation/hibiscus/Hibiscus.tscn": [BRANCH, 2, 43],
	"res://vegetation/saw_palmetto/SawPalmetto.tscn": [BRANCH, 2, 43],
	"res://vegetation/salt_scrub/BroadSaltScrub.tscn": [BRANCH, 2, 43],
	"res://vegetation/salt_scrub/CompactSaltScrub.tscn": [BRANCH, 2, 43],
	"res://vegetation/salt_scrub/CreepingSaltScrub.tscn": [BRANCH, 2, 43],
	"res://vegetation/salt_scrub/HalfDrySaltScrub.tscn": [BRANCH, 2, 43],
	"res://vegetation/salt_scrub/JoinedSaltScrub.tscn": [BRANCH, 2, 43],
	"res://vegetation/salt_scrub/WindsweptShrub.tscn": [BRANCH, 2, 43],
	"res://street_props/garden_fence/GardenGate.tscn": [GATE, 1, 64],
	"res://street_props/cross_brace_rail/CrossBraceRail.tscn": [RAIL, 2, 100],
	"res://street_props/commercial/WindbreakStraight.tscn": [SCREEN, 1, 76],
	"res://street_props/commercial/WindbreakCorner.tscn": [SCREEN, 2, 76],
	"res://street_props/commercial/WindbreakEnd.tscn": [SCREEN, 1, 76],
	"res://street_props/community_life/DoubleSwing.tscn": [SWING, 2, 91],
	"res://street_props/community_life/YardSlide.tscn": [SLIDE, 2, 99],
	"res://street_props/commercial/DockWithBike.tscn": [DOCK, 1, 107],
	"res://street_props/commercial/EmptyCycleDock.tscn": [DOCK, 1, 107],
	"res://street_props/community_life/YardHammock.tscn": [HAMMOCK, 1, 52],
	"res://street_props/parking/BikeRack.tscn": [RACK, 3, 98],
	"res://street_props/hoop_racks/TripleHoopRack.tscn": [RACK, 3, 98],
	"res://street_props/hoop_racks/SingleOccupiedHoopRack.tscn": [RACK, 3, 98],
	"res://street_props/hoop_racks/DoubleOccupiedHoopRack.tscn": [RACK, 3, 98],
	"res://street_props/pedestrian_rail/PedestrianRail.tscn": [RAIL, 4, 100],
}

const STATE := &"structural_damage"
const ARMS := [&"West", &"East", &"North", &"South"]
static var layer_cache := {}


static func _axis(prop: Node2D) -> Vector2:
	if "HoopRack" in prop.scene_file_path:
		return Vector2.DOWN
	if "facing" in prop:
		return [Vector2.RIGHT,Vector2.LEFT,Vector2.DOWN,Vector2.UP][prop.facing]
	return Vector2.RIGHT


static func _polygon(foot: Node2D) -> PackedVector2Array:
	var points := PackedVector2Array()
	if foot is CollisionPolygon2D:
		points = foot.polygon
	elif foot is CollisionShape2D and foot.shape is CircleShape2D:
		for i in 16:
			points.append(Vector2.RIGHT.rotated(TAU*i/16.0) * foot.shape.radius)
	elif foot is CollisionShape2D and foot.shape:
		var rect: Rect2 = foot.shape.get_rect()
		points = PackedVector2Array([rect.position, Vector2(rect.end.x,rect.position.y),
				rect.end, Vector2(rect.position.x,rect.end.y)])
	return foot.transform * points


static func _feet(prop: Node2D) -> Array[Node2D]:
	var feet: Array[Node2D] = []
	for child in prop.get_children():
		if (child is CollisionShape2D or child is CollisionPolygon2D) and not child.disabled:
			feet.append(child)
	return feet


static func _bounds(prop: Node2D) -> Vector2:
	var bounds := Vector2(INF,-INF)
	var axis := _axis(prop)
	for foot in _feet(prop):
		for p in _polygon(foot):
			var u := p.dot(axis)
			bounds = Vector2(minf(bounds.x,u),maxf(bounds.y,u))
	return bounds if bounds.x < bounds.y else Vector2(-8,8)


static func _slot(prop: Node2D, point: Vector2, count: int, bounds: Vector2) -> int:
	return clampi(floori(inverse_lerp(bounds.x,bounds.y,point.dot(_axis(prop))) * count),0,count-1)


static func hit(prop: Node2D, incoming: Vector2, speed: float, point: Vector2, shape: Node) -> float:
	var profile: Array = PROFILES[prop.scene_file_path]
	if speed < profile[2] or (shape and shape.has_meta(&"fixed_foot")):
		return -1.0
	var bounds: Vector2 = prop.get_meta(&"section_bounds", Vector2.ZERO)
	if bounds == Vector2.ZERO:
		bounds = _bounds(prop)
		prop.set_meta(&"section_bounds",bounds)
	var local := prop.to_local(point)
	var part := _slot(prop,local,profile[1],bounds)
	var foot := shape.name if shape else &""
	if shape and shape.has_meta(&"part_index"):
		part = shape.get_meta(&"part_index")
	elif profile[0] == GATE and foot != &"Leaf":
		return -1.0
	elif prop.has_node("Slices"):
		part = ARMS.find(foot)
		if part < 0:
			return -1.0
	elif profile[0] == SCREEN and profile[1] == 2:
		part = int(foot == &"Foot1")
	elif profile[0] == SWING:
		part = int(local.x >= 0) if foot not in [&"Foot4",&"Foot5"] else int(foot == &"Foot5")
	elif profile[0] == SLIDE:
		part = int(local.x >= -5)
	elif profile[0] == BRANCH and absf(local.x) < .1:
		part = int(incoming.x <= 0)
	elif profile[0] == BRANCH and prop is Area2D:
		part = int(local.x >= 0)
	var damage: Dictionary = prop.get_meta(STATE,{})
	if damage.has(part):
		return -1.0
	var art := prop.get_node_or_null("Art") as Sprite2D
	var view: int = prop.piece if prop.has_node("Slices") else (art.frame_coords.x if art else 0)
	var travel := prop.to_local(prop.global_position+incoming).normalized() * clampf(speed*.09,5,21)
	apply(prop,part,{"travel":travel,"view":view,"bounds":bounds,"side":signf(local.x)},true)
	return -1.0 if profile[0] == BRANCH and prop.scene_file_path.get_file() in ["Frangipani.tscn","Kumquat.tscn"] else minf(speed*.2,18)


# Crop each native layer once. Its used rectangle sets the rotation centre,
# so a bike falls independently of the steel arch behind it.
static func _layers(prop: Node2D, count: int, view: int) -> Node2D:
	var holder := prop.get_node_or_null("DamageLayers") as Node2D
	if holder:
		return holder
	holder = Node2D.new()
	holder.name = "DamageLayers"
	var name_ := prop.scene_file_path.get_file().get_basename()
	var art := prop.get_node_or_null("Art") as Sprite2D
	if not art:
		art = prop.get_node_or_null("Tree") as Sprite2D
	var views := art.hframes if art else (10 if name_ == "PedestrianRail" else 1)
	var origin := art.position + art.get_rect().position if art else (Vector2(-16,-29) if views == 10 else Vector2(-32,-26))
	var key := "%s_%d" % [name_,view]
	if not layer_cache.has(key):
		var atlas: Texture2D = load("res://street_props/impact_poses/"+name_+"_parts.png")
		var im := atlas.get_image()
		var size := im.get_size()/Vector2i(views,1+count*2)
		var layers := []
		for row in 1+count*2:
			var frame := im.get_region(Rect2i(Vector2i(view,row)*size,size))
			var box := frame.get_used_rect()
			layers.append([ImageTexture.create_from_image(frame.get_region(box)),Vector2(box.position)+Vector2(box.size)*.5] if box.has_area() else [])
		layer_cache[key] = layers
	for child in prop.get_children():
		if child is CanvasItem and not (child is CollisionShape2D or child is CollisionPolygon2D or child is Marker2D):
			child.hide()
	prop.add_child(holder)
	var draw_order := [0]
	for i in count:
		draw_order.append(1+i)
		draw_order.append(1+count+i)
	for row: int in draw_order:
		var slice: Array = layer_cache[key][row]
		if slice.is_empty():
			continue
		var sprite := Sprite2D.new()
		sprite.name = "Layer%d" % row
		sprite.texture = slice[0]
		sprite.position = origin + Vector2(slice[1])
		holder.add_child(sprite)
	return holder


static func _disable(foot: Node2D) -> void:
	foot.disabled = true
	foot.hide()


static func _split_feet(prop: Node2D, count: int, bounds: Vector2) -> void:
	var axis := _axis(prop)
	var across := axis.orthogonal()*500
	for foot in _feet(prop):
		if foot.has_meta(&"fixed_foot"):
			continue
		var footprint := _polygon(foot)
		if footprint.size() < 3:
			continue
		for i in count:
			var a := axis * lerpf(bounds.x,bounds.y,float(i)/count)
			var b := axis * lerpf(bounds.x,bounds.y,float(i+1)/count)
			var strip := PackedVector2Array([a-across,b-across,b+across,a+across])
			for clipped: PackedVector2Array in Geometry2D.intersect_polygons(footprint,strip):
				var segment := CollisionPolygon2D.new()
				segment.polygon = clipped
				segment.set_meta(&"part_index",i)
				prop.add_child(segment)
		_disable(foot)


static func _standing_foot(prop: Node2D, x: float) -> void:
	var end := CollisionShape2D.new()
	var foot := RectangleShape2D.new()
	foot.size = Vector2(3,4)
	end.shape = foot
	end.position.x = x
	end.set_meta(&"fixed_foot",true)
	prop.add_child(end)


static func _contact(prop: Node2D, kind: int, part: int, count: int, bounds: Vector2) -> void:
	if prop is Area2D or kind == HAMMOCK or (kind == BRANCH and prop.scene_file_path.get_file() in ["Kumquat.tscn","Frangipani.tscn"]):
		return
	if kind == DOCK:
		for group in [&"available_cycle_docks",&"occupied_cycle_docks"]:
			if prop.is_in_group(group):
				prop.remove_from_group(group)
	if kind == SCREEN and part == 0 and not prop.scene_file_path.ends_with("/WindbreakEnd.tscn"):
		# The free pane detaches from the anchored end upright.
		_standing_foot(prop,-17)
	if kind == GATE:
		prop.open = true
		_disable(prop.get_node("Leaf"))
	elif prop.has_node("Slices"):
		_disable(prop.get_node(NodePath(ARMS[part])))
	elif kind == SWING or kind == SLIDE or (kind == SCREEN and count==2):
		var foot := 4+part if kind == SWING else (part*2 if kind == SLIDE else part)
		_disable(prop.get_node("Foot%d"%foot))
	else:
		if not prop.has_meta(&"split_feet"):
			_split_feet(prop,count,bounds)
			prop.set_meta(&"split_feet",true)
			if prop.scene_file_path.ends_with("/CrossBraceRail.tscn"):
				for x in [-33,0,33]:
					_standing_foot(prop,x)
		for segment in _feet(prop):
			if segment.get_meta(&"part_index",-1) == part:
				_disable(segment)
		if kind == SEAT:
			# Upright end castings remain solid where the wooden slats tore away.
			if prop.scene_file_path.get_file() in ["BackedBenchEast.tscn","BackedBenchWest.tscn","ShortBench.tscn","PerforatedBench.tscn"]:
				_standing_foot(prop,bounds.x+2 if part==0 else bounds.y-2)
			for seat in prop.get_children():
				if seat.is_in_group(&"planter_seats") and _slot(prop,seat.position,count,bounds)==part:
					seat.remove_from_group(&"planter_seats")


static func apply(prop: Node2D, part: int, state: Dictionary, animate: bool) -> void:
	var damage: Dictionary = prop.get_meta(STATE,{})
	if damage.has(part):
		return
	var profile: Array = PROFILES[prop.scene_file_path]
	var count: int = profile[1]
	var kind: int = profile[0]
	var holder := _layers(prop,count,state.view)
	damage[part] = state
	prop.set_meta(STATE,damage)
	prop.set_meta(&"section_bounds",state.bounds)
	_contact(prop,kind,part,count,state.bounds)
	if prop.scene_file_path.ends_with("/Kumquat.tscn"):
		_fruit(prop,part,state.travel,animate)
	for row in [1+part,1+count+part]:
		var piece := holder.get_node_or_null("Layer%d"%row) as Sprite2D
		if not piece:
			continue
		if kind == SWING and row > count:
			# Replace taut links with loose chains as this seat drops.
			piece.hide()
			continue
		var origin := piece.position
		var travel: Vector2 = state.travel
		var side := signf(travel.x) if absf(travel.x)>.1 else (1.0 if part%2==0 else -1.0)
		var angle := side * (1.25 if kind in [SCREEN,DOCK,RACK] else .62)
		var finish := Vector2(origin.x,maxf(origin.y,-3)) + travel
		if kind == HAMMOCK:
			# Rotate the cloth about the end still tied to the opposite post.
			var anchor := Vector2(-37 if state.side>0 else 36,-30)
			angle = signf(-anchor.x)*.43
			finish = anchor + (origin-anchor).rotated(angle)
		elif kind == BRANCH:
			angle = side*(1.5 if part==1 else 1.13)
			finish = Vector2(origin.x*.7,1) + travel*.65
		elif kind == SWING:
			angle = side*.34
			finish = Vector2(origin.x,0)+travel*.3
		var chains: Array[Line2D] = []
		if kind == SWING:
			for i in 2:
				var chain := Line2D.new()
				chain.width = 1
				chain.default_color = Color("#596a61")
				holder.add_child(chain)
				chains.append(chain)
		if row>count: # The dislodged bike clears its rack.
			finish += travel*.7
			angle = side*1.45
		var pose := func(t: float):
			var slide := 1.0-pow(1.0-t,2)
			piece.position = (origin.lerp(finish,slide)-Vector2(0,3*sin(PI*t))).round()
			piece.rotation = angle*smoothstep(0,1,t)
			for i in chains.size():
				var attachment := piece.position+Vector2(-9 if i==0 else 10,-2).rotated(piece.rotation)
				var hanger := Vector2(origin.x+(-9 if i==0 else 10),-46)
				var tail := attachment+Vector2((5 if i==0 else 8)*side,-7-i*3)
				var loose_end := hanger.lerp(tail,t*t)
				var elbow := attachment.lerp(loose_end,.5)+Vector2(side*(3+i)*t,3*t)
				chains[i].points = PackedVector2Array([attachment.round(),elbow.round(),loose_end.round()])
			if t >= .8 and kind != HAMMOCK:
				piece.z_as_relative = false
				piece.z_index = 2 if kind == SWING else 1
		if animate:
			prop.create_tween().tween_method(pose,0.0,1.0,.45)
		else:
			pose.call(1.0)


static func _fruit(prop: Node2D, part: int, travel: Vector2, animate: bool) -> void:
	# Use the fruit as painted on the tree so the rolling pixels retain their palette.
	var art := prop.get_node("Art") as Sprite2D
	var origins := [Vector2(6,18),Vector2(9,20)] if part==0 else [Vector2(19,22),Vector2(22,20)]
	for i in origins.size():
		var fruit := Sprite2D.new()
		fruit.texture = art.texture
		fruit.region_enabled = true
		fruit.region_rect = Rect2(Vector2(origins[i])-Vector2.ONE,Vector2(4,4))
		fruit.z_as_relative = false
		fruit.z_index = 1
		prop.add_child(fruit)
		var start := art.offset+Vector2(origins[i])
		var end := Vector2(start.x,1)+travel*(.8+i*.36)+Vector2(i*3,3-i)
		var roll := func(t: float):
			fruit.position = (start.lerp(end,1-pow(1-t,2))-Vector2(0,absf(sin(t*TAU))*4*(1-t))).round()
			fruit.rotation = t*(3+i)
		roll.call(0)
		if animate:
			prop.create_tween().tween_method(roll,0.0,1.0,.62+i*.1)
		else:
			roll.call(1)
