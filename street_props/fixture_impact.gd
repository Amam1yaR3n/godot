extends RefCounted

const CABINET := "res://street_props/old_street/PowerCabinet.tscn"
const VERGE_BOX := "res://street_props/neighborhood_utilities/VergePowerCabinet.tscn"
const BRICKS := "res://street_props/planting_containers/BrickFlowerBed.tscn"
const SEAT := "res://street_props/seat_planter/PlanterModule.tscn"
const ROPE := "res://street_props/rope_rail/RopeRail.tscn"
const CHAIN := "res://street_props/removable_bollards/ChainBollards.tscn"
const WICKET := "res://street_props/garden_fence/PedestrianGate.tscn"
const GATE := "res://street_props/garden_fence/VehicleGate.tscn"
const TIRE := "res://street_props/working_dock/TireFender.tscn"
const HEDGE := "res://street_props/residential/ClippedHedge.tscn"
const RACK := "res://street_props/hoop_racks/HoopRack.tscn"
const WALL_LIGHT := "res://street_props/neighborhood_lights/WallCapLamp.tscn"
const STEP_LIGHT := "res://street_props/neighborhood_lights/RecessedStepLight.tscn"
const SPEED := {CABINET: 94, VERGE_BOX: 90, BRICKS: 75, SEAT: 80, ROPE: 54, CHAIN: 78,
		WICKET: 55, GATE: 85, TIRE: 96, HEDGE: 56, RACK: 73, WALL_LIGHT: 38, STEP_LIGHT: 36}


static func hit(prop: StaticBody2D, incoming: Vector2, closing: float, mass: float,
		contact: KinematicCollision2D, point: Vector2) -> float:
	var asset := prop.scene_file_path
	var speed: float = closing * sqrt(mass)
	if speed < SPEED[asset]:
		if asset == TIRE and speed > 12 and not prop.has_meta("swinging"):
			prop.set_meta("swinging", true)
			var swing := prop.create_tween()
			swing.tween_property(prop.get_node("Art"), "rotation", signf(incoming.x + 0.1) * 0.22, 0.10)
			swing.tween_property(prop.get_node("Art"), "rotation", 0.0, 0.35).set_trans(Tween.TRANS_SINE)
			swing.tween_callback(func(): prop.remove_meta("swinging"))
		return -1
	var x := prop.to_local(point).x
	var part := 0
	match asset:
		GATE, WICKET:
			var shape := contact.get_collider_shape()
			if shape.name not in [&"LeafEast", &"LeafWest"]:
				return -1
			part = int(shape.name == &"LeafEast")
		ROPE, CHAIN:
			var posts := post_positions(asset)
			for i in range(1, posts.size()):
				if absf(x - posts[i]) < absf(x - posts[part]):
					part = i
		CABINET, VERGE_BOX, BRICKS, SEAT, HEDGE:
			part = int(x > 0)
	var damage: Dictionary = prop.get_meta(&"fixture_damage", {})
	if damage.has(part):
		return -1
	var travel := incoming.normalized() * clampf(closing * 0.14, 6, 32)
	apply(prop, part, travel, true)
	# Cabinets and masonry still stop the car after losing a door or coping.
	if asset in [CABINET, VERGE_BOX, BRICKS, SEAT]:
		return -1
	return minf(closing * 0.25, SPEED[asset] * 0.2 / sqrt(mass))


static func apply(prop: StaticBody2D, part: int, travel: Vector2, animate: bool) -> void:
	var damage: Dictionary = prop.get_meta(&"fixture_damage", {})
	damage[part] = travel
	prop.set_meta(&"fixture_damage", damage)
	var asset := prop.scene_file_path
	if asset in [GATE, WICKET]:
		prop.knock_leaf(part, travel, animate)
		return
	var art := prop.get_node("Art") as Sprite2D
	# Take one native-resolution snapshot of the current orientation. Subsequent
	# hits edit the same frame and leave earlier damage in place.
	if not prop.has_meta(&"intact_pixels"):
		var frame_size := Vector2i(art.texture.get_size()) / Vector2i(art.hframes, art.vframes)
		var pixels := art.texture.get_image().get_region(Rect2i(art.frame_coords * frame_size, frame_size))
		prop.set_meta(&"intact_pixels", pixels)
		prop.set_meta(&"damaged_pixels", pixels.duplicate())
		art.set_process(false)
		art.hframes = 1
		art.vframes = 1
	var original: Image = prop.get_meta(&"intact_pixels")
	var image: Image = prop.get_meta(&"damaged_pixels")
	var bits := Rect2i()
	var angle := signf(travel.x + 0.01) * 1.35
	match asset:
		CHAIN, ROPE:
			var posts := post_positions(asset)
			var radius := 5 if asset == CHAIN else 3
			var cx := roundi(posts[part] - art.offset.x)
			bits = Rect2i(cx-radius, 0, 2*radius+1, image.get_height())
			image = rail_pixels(original, art, posts, damage, radius, asset == CHAIN)
			rebuild_rail_feet(prop, posts, damage)
		CABINET, VERGE_BOX:
			if asset == VERGE_BOX:
				bits = Rect2i(3 + part * 13, 6, 12, 23)
			else:
				bits = Rect2i(13 if part == 0 else 30, 25, 14 if part == 0 else 9, 13)
			image.fill_rect(bits, Color("#47534b"))
			travel *= 0.45
			angle *= 0.48
		BRICKS, SEAT:
			var width := image.get_width()
			var x := roundi(width * (0.25 if part == 0 else 0.70))
			var top := 14 if asset == BRICKS else 21
			bits = Rect2i(x, top, 9, 5)
			image.fill_rect(bits, Color("#805f4d"))
			image.fill_rect(Rect2i(x+2,top+3,6,2), Color("#a48166"))
			if asset == SEAT:
				var seat := prop.get_node_or_null("Seats/S")
				if seat and seat.is_in_group(&"planter_seats"):
					seat.remove_from_group(&"planter_seats")
		HEDGE:
			var half := image.get_width() / 2
			var start := part * half
			var leaves := original.get_used_rect()
			bits = Rect2i(start, leaves.position.y, half, leaves.size.y-3)
			image.fill_rect(bits, Color.TRANSPARENT)
			prop.get_node("Foot").disabled = true
			var other := prop.get_node_or_null("RemainingHedge") as CollisionShape2D
			if not other:
				other = CollisionShape2D.new()
				other.name = "RemainingHedge"
				other.shape = RectangleShape2D.new()
				var bounds := Rect2()
				for vertex: Vector2 in prop.get_node("Foot").polygon:
					bounds = bounds.expand(vertex)
				other.shape.size = Vector2(bounds.size.x*0.5,bounds.size.y)
				other.position.x = bounds.size.x * (0.25 if part == 0 else -0.25)
				prop.add_child(other)
			else:
				other.disabled = true
				prop.collision_layer = 0
			angle *= 0.67
		RACK:
			bits = Rect2i(0, 0, image.get_width(), 15)
			image.fill_rect(bits, Color.TRANSPARENT)
			travel *= 0.30
			angle *= 0.55
		WALL_LIGHT, STEP_LIGHT:
			bits = Rect2i(4, 2, 7, 4) if asset == WALL_LIGHT else Rect2i(3, 1, 7, 2)
			image.fill_rect(bits, Color("#554f46"))
			var pool := prop.get_node("Pool")
			pool.set_strength(0)
			pool.remove_from_group(&"street_service")
			pool.hide()
		TIRE:
			bits = Rect2i(0, 9, image.get_width(), image.get_height()-9)
			image.fill_rect(bits, Color.TRANSPARENT)
			angle *= 3.8
	if asset not in [CHAIN, ROPE, HEDGE, CABINET, VERGE_BOX, BRICKS, SEAT]:
		prop.collision_layer = 0
		prop.collision_mask = 0
	if asset in [CHAIN, ROPE, RACK, TIRE, HEDGE]:
		for child in prop.get_children():
			if child.name in [&"Shade", &"SunShadow"]:
				child.hide()
	art.texture = ImageTexture.create_from_image(image)
	var center := Vector2(bits.position) + Vector2(bits.size) * 0.5 + art.offset + art.position
	var chip := Sprite2D.new()
	chip.texture = ImageTexture.create_from_image(original.get_region(bits))
	chip.position = center
	prop.add_child(chip)
	var rest := center + travel
	if asset in [CABINET, VERGE_BOX]:
		# Swing the loosened door around its outside hinge, keeping it attached.
		var hinge := Vector2(bits.size.x * (-0.5 if part == 0 else 0.5),0)
		angle = -0.52 if part == 0 else 0.52
		chip.offset = -hinge
		chip.position = center + hinge
		rest = chip.position
	if asset in [TIRE, ROPE, CHAIN, BRICKS, SEAT, WALL_LIGHT, STEP_LIGHT]:
		rest.y = maxf(rest.y, 3)
	if animate:
		var tween := prop.create_tween().set_parallel().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tween.tween_property(chip, "position", rest.round(), 0.38)
		tween.tween_property(chip, "rotation", angle, 0.38)
	else:
		chip.position = rest.round()
		chip.rotation = angle


static func post_positions(asset: String) -> PackedInt32Array:
	return PackedInt32Array([-38,0,38]) if asset == ROPE else PackedInt32Array([-24,24])


static func rail_pixels(original: Image, art: Sprite2D, posts: PackedInt32Array,
		damage: Dictionary, radius: int, chain: bool) -> Image:
	var image := Image.create_empty(original.get_width(), original.get_height(), false, Image.FORMAT_RGBA8)
	var ground_y := roundi(-art.offset.y)
	for i in posts.size():
		var x := roundi(posts[i] - art.offset.x)
		if not damage.has(i):
			var strip := Rect2i(x-radius, 0, radius*2+1, original.get_height())
			image.blit_rect(original, strip, strip.position)
		if i + 1 == posts.size():
			break
		var span := posts[i+1]-posts[i]
		if not damage.has(i) and not damage.has(i+1):
			var run := Rect2i(x+radius+1,0,span-radius*2-1,original.get_height())
			image.blit_rect(original, run, run.position)
			continue
		for height: int in ([15] if chain else [17, 9]):
			for dx in range(radius, span-radius):
				var t := float(dx)/span
				var y := ground_y - lerpf(0 if damage.has(i) else height, 0 if damage.has(i+1) else height,t)
				var row := mini(ground_y+1,roundi(y+14*t*(1-t)))
				image.set_pixel(x+dx,row,Color("#526056") if chain else Color("#81725e"))
				image.set_pixel(x+dx,row+1,Color("#a7a99a") if chain else Color("#c5ad88"))
	return image


static func rebuild_rail_feet(prop: StaticBody2D, posts: PackedInt32Array, damage: Dictionary) -> void:
	prop.get_node("Foot").disabled = true
	for i in posts.size():
		var foot := prop.get_node_or_null("PostFoot%d" % i) as CollisionShape2D
		if not foot:
			foot = CollisionShape2D.new()
			foot.name = "PostFoot%d" % i
			foot.shape = RectangleShape2D.new()
			prop.add_child(foot)
		foot.disabled = damage.has(i)
		var span := posts[i+1]-posts[i] if i+1 < posts.size() and not damage.has(i+1) else 0
		foot.shape.size = Vector2(span+6,4)
		foot.position.x = posts[i]+span*0.5
	if damage.size() == posts.size():
		prop.collision_layer = 0
