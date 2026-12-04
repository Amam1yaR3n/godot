extends RefCounted

# Minimum head-on speed for a passenger car, in world pixels per second.
# Use scene paths so generated street layouts and independently placed props
# share the same behavior, regardless of instance name or existing art script.
const Conditional := preload("res://street_props/conditional_impact.gd")
const Loose := preload("res://street_props/loose_prop_impact.gd")
const Fixture := preload("res://street_props/fixture_impact.gd")
const Structural := preload("res://street_props/structural_impact.gd")
const Tether := preload("res://street_props/tether_impact.gd")
const WoodFence := preload("res://street_props/wood_fence_impact.gd")
const WHEELIE_BIN := "res://street_props/residential/WheelieBin.tscn"
const DRUM := "res://street_props/old_street/ConstructionDrum.tscn"
const HOSE := "res://street_props/front_yard/WallHoseReel.tscn"
const COFFEE_CART := "res://street_props/nightlife/CafecitoCart.tscn"
const MAILBOXES := [
	"res://street_props/residential/PostMailbox.tscn",
	"res://street_props/front_yard/TwinMailboxes.tscn",
]
const BREAK_SPEED := {
	"res://street_props/removable_bollards/RemovablePost.tscn": 88,
	"res://vegetation/topiary/CushionTopiary.tscn": 58,
	"res://vegetation/topiary/GlobeTopiary.tscn": 58,
	"res://vegetation/topiary/DoubleGlobeTopiary.tscn": 58,
	DRUM: 34.0,
	HOSE: 52.0,
	"res://street_props/nightlife/NeonArrow.tscn": 72.0,
	"res://vegetation/topiary/CubeTopiary.tscn": 56.0,
	"res://street_props/bridge/IslandWelcome.tscn": 108.0,
	"res://street_props/neighborhood_utilities/ClusterMailboxes.tscn": 110.0,
	"res://street_props/verge_bollards/ReflectivePost.tscn": 42.0,
	"res://street_props/verge_bollards/TimberBollard.tscn": 78.0,
	"res://street_props/residential/PostMailbox.tscn": 48.0,
	"res://street_props/front_yard/TwinMailboxes.tscn": 56.0,
	"res://street_props/traffic/StopSign.tscn": 65.0,
	"res://street_props/traffic/CurveSign.tscn": 65.0,
	"res://street_props/traffic/StreetNames.tscn": 70.0,
	"res://street_props/parking/AccessibleParkingSign.tscn": 55.0,
	"res://street_props/parking/BayNumberSign.tscn": 45.0,
	"res://street_props/parking/BusStop.tscn": 70.0,
	"res://street_props/bus_stop_flag/BusStopFlag.tscn": 65.0,
	"res://street_props/bus_stop_flag/NarrowBaseStop.tscn": 65.0,
	"res://street_props/harbor_fingerpost/HarborFingerpost.tscn": 75.0,
	"res://street_props/bridge/HazardMarker.tscn": 55.0,
	"res://street_props/bridge/OppositeHazardMarker.tscn": 55.0,
	"res://street_props/bridge/SpeedLimit.tscn": 65.0,
	"res://street_props/beach/BeachEntry.tscn": 85.0,
	"res://street_props/commercial/PickupSign.tscn": 60.0,
	"res://street_props/StreetLamp.tscn": 75.0,
	"res://street_props/avenue_lamps/EastArmLamp.tscn": 87.0,
	"res://street_props/avenue_lamps/WestArmLamp.tscn": 87.0,
	"res://street_props/avenue_lamps/MedianTwinLamp.tscn": 96.0,
	"res://street_props/globe_lamp/GlobeLamp.tscn": 69.0,
	"res://street_props/gooseneck_lamp/GooseneckLamp.tscn": 72.0,
	"res://street_props/low_lamps/CourtyardLamp.tscn": 54.0,
	"res://street_props/low_lamps/PathLight.tscn": 36.0,
	"res://street_props/neighborhood_lights/ResidentialShortArm.tscn": 72.0,
	"res://street_props/neighborhood_lights/ShieldedWalkLight.tscn": 51.0,
	"res://street_props/commercial/SunBannerLamp.tscn": 75.0,
	"res://street_props/commercial/WaveBannerLamp.tscn": 75.0,
	"res://vegetation/street_tree/YoungStreetTree.tscn": 85.0,
	"res://vegetation/street_tree/LawnSapling.tscn": 85.0,
	"res://vegetation/street_tree/MidAgeStreetTree.tscn": 145.0,
	"res://vegetation/street_tree/NarrowStreetTree.tscn": 150.0,
}


static func reacts_to(prop: Node) -> bool:
	return Conditional.PROFILES.has(prop.scene_file_path) or Structural.PROFILES.has(prop.scene_file_path) or Tether.SPEED.has(prop.scene_file_path) or prop.scene_file_path == Loose.BENCH or Loose.PROFILES.has(prop.scene_file_path) or Fixture.SPEED.has(prop.scene_file_path) or BREAK_SPEED.has(prop.scene_file_path) or WoodFence.SPEED.has(prop.scene_file_path) or prop.scene_file_path == WHEELIE_BIN


# For route surveys, only count props that give way across the vehicle's path.
# A damaged cabinet or planter can still have a solid base.
static func traffic_break_strength(body: Object, direction: Vector2) -> float:
	if not body is StaticBody2D:
		return INF
	var asset: String = body.scene_file_path
	if Loose.PROFILES.has(asset):
		var profile: Array = Loose.PROFILES[asset]
		if profile[0] in [Loose.PLANTER, Loose.NET]:
			return INF
		return Loose._tip_speed(body, profile, Loose._facing(body), direction)
	if asset == WHEELIE_BIN:
		return preload("res://street_props/residential/wheelie_bin.gd").TIP_SPEED
	if asset in [Fixture.RACK, Fixture.TIRE, Fixture.WALL_LIGHT, Fixture.STEP_LIGHT]:
		return Fixture.SPEED[asset]
	return BREAK_SPEED.get(asset, WoodFence.SPEED.get(asset, INF))


# Negative means the contact still needs the solid-wall response.
static func try_break(prop: Node2D, incoming: Vector2, closing: float, mass: float,
		hit: KinematicCollision2D, point: Vector2) -> float:
	if not prop is StaticBody2D or prop.collision_layer == 0:
		return -1.0
	if Conditional.PROFILES.has(prop.scene_file_path):
		if Conditional.hit(prop,incoming,closing*sqrt(mass),point,hit.get_collider_shape()):
			remember(prop,prop.get_meta(Conditional.STATE))
			if Conditional.PROFILES[prop.scene_file_path][0]==Conditional.ENCLOSURE:
				return minf(closing*.18,12)
		# The remaining anchored cabinet, pier or pipe base still stops the car.
		return -1.0
	if Tether.SPEED.has(prop.scene_file_path):
		var members: Array[Node] = []
		var loss := Tether.hit(prop, incoming, closing * sqrt(mass), point, _remember_connected.bind(members))
		if loss >= 0:
			_remember_connected(prop, prop.get_meta(Tether.STATE), members)
		return loss
	if Structural.PROFILES.has(prop.scene_file_path):
		var speed := closing * sqrt(mass)
		var loss := Structural.hit(prop, incoming, speed, point, hit.get_collider_shape())
		if prop.has_meta(&"structural_damage"):
			remember(prop, prop.get_meta(&"structural_damage"))
		return loss
	if prop.scene_file_path == Loose.BENCH or Loose.PROFILES.has(prop.scene_file_path):
		var save := remember
		if prop.scene_file_path == Loose.BENCH or Loose.PROFILES[prop.scene_file_path][0] == Loose.POST:
			var members: Array[Node] = []
			save = _remember_connected.bind(members)
		return Loose.hit(prop, incoming, closing * sqrt(mass), point, save, hit.get_local_shape().get_parent().get_instance_id())
	if Fixture.SPEED.has(prop.scene_file_path):
		var loss := Fixture.hit(prop, incoming, closing, mass, hit, point)
		if prop.has_meta(&"fixture_damage"):
			remember(prop, prop.get_meta(&"fixture_damage"))
		return loss
	if prop.scene_file_path == WHEELIE_BIN:
		var motion := prop.get_node("BinMotion")
		var loss: float = motion.vehicle_push(incoming, hit.get_normal(), mass)
		if loss > 0:
			remember(prop, motion.impact_state)
		return loss

	var fence := WoodFence.SPEED.has(prop.scene_file_path)
	var threshold: float = WoodFence.SPEED[prop.scene_file_path] if fence else BREAK_SPEED.get(prop.scene_file_path, INF)
	if closing * sqrt(mass) < threshold:
		return -1.0
	var direction := prop.to_local(prop.global_position + incoming).normalized()
	var throw_distance := clampf(closing * 0.16 - threshold * 0.10, 8.0, 36.0)
	var throw_offset := direction * throw_distance
	if fence:
		var index := WoodFence.hit_module(prop, point, hit.get_collider_shape())
		var panels: Dictionary = prop.get_meta(&"broken_panels", {})
		if panels.has(index):
			return -1.0
		panels[index] = throw_offset
		prop.set_meta(&"broken_panels", panels)
		WoodFence.knock_out(prop, index, throw_offset, true)
		remember(prop, panels)
	else:
		apply_fall(prop, throw_offset, true)
		remember(prop, throw_offset)
	return minf(closing * 0.35, threshold * 0.23 / sqrt(mass))


static func _placement(prop: Node) -> Node:
	while prop and not prop.has_meta(&"placement_order"):
		prop = prop.get_parent()
	return prop


static func remember(prop: Node2D, state: Variant) -> void:
	var placement := _placement(prop)
	if not placement:
		return
	var block := placement.get_parent()
	var broken: Dictionary = block.get_meta(&"broken_placements", {})
	var parts: Dictionary = broken.get(placement.name, {})
	parts[placement.get_path_to(prop)] = state
	broken[placement.name] = parts
	block.set_meta(&"broken_placements", broken)


# Only group placements that actually changed in the same hit. A light blow
# can dislodge a tray while leaving its supporting bench intact.
static func _remember_connected(prop: Node2D, state: Variant, affected: Array[Node]) -> void:
	remember(prop, state)
	var placement := _placement(prop)
	if not placement or placement in affected:
		return
	affected.append(placement)
	if affected.size() == 1:
		return
	var origin := affected[0]
	var block := placement.get_parent()
	if origin.get_parent() != block:
		return
	var links: Dictionary = block.get_meta(&"repair_links", {})
	# Each member points to the same set. Streaming fills in its region on unload.
	var members: Dictionary = links.get(origin.name, {origin.name: null})
	if members.has(placement.name):
		return
	members.merge(links.get(placement.name, {placement.name: null}))
	for member: StringName in members:
		links[member] = members
	block.set_meta(&"repair_links", links)


static func repair_space_clear(placement: Node, parts: Dictionary) -> bool:
	for path: NodePath in parts:
		var target := placement.get_node(path)
		var bodies := target.find_children("*", "CollisionObject2D", true, false)
		if target is CollisionObject2D:
			bodies.append(target)
		for body: CollisionObject2D in bodies:
			var space := body.get_world_2d().direct_space_state
			var query := PhysicsShapeQueryParameters2D.new()
			query.exclude = [body.get_rid()]
			for id in body.get_shape_owners():
				if body.is_shape_owner_disabled(id):
					continue
				query.transform = body.global_transform * body.shape_owner_get_transform(id)
				for i in body.shape_owner_get_shape_count(id):
					query.shape = body.shape_owner_get_shape(id, i)
					var hits := space.intersect_shape(query, 32)
					# Vehicles and scenery share a layer. A truncated result is inconclusive.
					if hits.size() == 32:
						return false
					for hit in hits:
						if hit.collider is CharacterBody2D or hit.collider is RigidBody2D:
							return false
	return true


static func restore(placement: Node, broken: Dictionary) -> void:
	if broken.has(placement.name):
		var parts: Dictionary = broken[placement.name]
		for path: NodePath in parts:
			var target := placement.get_node(path)
			if Conditional.PROFILES.has(target.scene_file_path):
				for index: int in parts[path]:
					Conditional.apply(target,index,parts[path][index],false)
				continue
			if target.has_method("restore_tracks"):
				target.restore_tracks(parts[path])
				continue
			if Structural.PROFILES.has(target.scene_file_path) or Tether.SPEED.has(target.scene_file_path):
				for index: int in parts[path]:
					if Tether.SPEED.has(target.scene_file_path):
						Tether.apply(target,index,parts[path][index],false)
					else:
						Structural.apply(target,index,parts[path][index],false)
				continue
			var prop := target as StaticBody2D
			if Loose.PROFILES.has(prop.scene_file_path) and parts[path] is Dictionary:
				Loose.apply(prop,parts[path],false)
				continue
			if Fixture.SPEED.has(prop.scene_file_path):
				for part: int in parts[path]:
					Fixture.apply(prop,part,parts[path][part],false)
				continue
			if prop.scene_file_path == WHEELIE_BIN:
				prop.get_node("BinMotion").restore_impact(parts[path])
			elif WoodFence.SPEED.has(prop.scene_file_path):
				var panels: Dictionary = parts[path]
				prop.set_meta(&"broken_panels", panels)
				for index: int in panels:
					WoodFence.knock_out(prop, index, panels[index], false)
			else:
				apply_fall(prop, parts[path], false)


# Split the current painted frame at the break. The upper shaft, attached face
# and lettering can then travel together without stretching their pixels.
static func _split_art(texture: Texture2D, region: Rect2, origin: Vector2, cut_y: float,
		stump: Node2D, debris: Node2D, flipped := false) -> void:
	var rows := clampf(cut_y - origin.y, 0, region.size.y)
	for upper: bool in [true, false]:
		var offset := 0.0 if upper else rows
		var height := rows if upper else region.size.y - rows
		if height <= 0:
			continue
		var piece := Sprite2D.new()
		piece.texture = texture
		piece.region_enabled = true
		piece.region_rect = Rect2(region.position + Vector2(0, offset), Vector2(region.size.x, height))
		piece.region_filter_clip_enabled = true
		piece.centered = false
		piece.flip_h = flipped
		if upper:
			piece.position = origin - Vector2(0, cut_y)
			debris.add_child(piece)
		else:
			piece.position = origin + Vector2(0, rows)
			stump.add_child(piece)
			if rows > 0:
				# Reuse the opaque pixels along the sheared edge for its one-pixel lip.
				var lip := piece.duplicate(0) as Sprite2D
				lip.region_rect.size.y = 1
				lip.self_modulate = Color(0.62, 0.62, 0.60)
				stump.add_child(lip)


static func apply_fall(prop: StaticBody2D, throw_offset: Vector2, animate: bool) -> void:
	prop.collision_layer = 0
	prop.collision_mask = 0
	var loose := prop.scene_file_path in [DRUM, COFFEE_CART, HOSE]
	var is_tree := prop.has_node("Mulch") or prop.has_node("Well")
	var is_lamp := prop.has_node("Pool") or prop.has_node("Lamp")
	var mailbox := prop.scene_file_path in MAILBOXES
	var cut_y := -9.0 if mailbox else (-5.0 if is_tree else -7.0)
	if "large" in prop and "Topiary" in prop.scene_file_path:
		cut_y = -3.0
	var stump := Node2D.new()
	stump.name = &"BrokenBase"
	var debris := Node2D.new()
	debris.name = &"BrokenTop"
	for child in prop.get_children():
		if child is PointLight2D:
			child.set_strength(0.0)
			child.hide()
			child.emission = null
			if child.is_in_group(&"street_service"):
				child.remove_from_group(&"street_service")
			if child.is_in_group(&"street_beacons"):
				child.remove_from_group(&"street_beacons")
		elif child.name in [&"SunShadow", &"Shade", &"Glow"]:
			child.hide()
		elif child is Sprite2D and child.visible and child.z_index >= 0 and child.name != &"Stakes":
			var region: Rect2 = child.region_rect if child.region_enabled else Rect2(Vector2.ZERO, child.texture.get_size())
			region.size /= Vector2(child.hframes, child.vframes)
			region.position += Vector2(child.frame_coords) * region.size
			if loose:
				var piece := child.duplicate(0) as Sprite2D
				piece.z_index = 0
				debris.add_child(piece)
			else:
				_split_art(child.texture, region, child.position + child.get_rect().position, cut_y, stump, debris, child.flip_h)
			child.hide()
		elif child is TileMapLayer:
			for cell: Vector2i in child.get_used_cells():
				var atlas: TileSetAtlasSource = child.tile_set.get_source(child.get_cell_source_id(cell))
				var region := Rect2(atlas.get_tile_texture_region(child.get_cell_atlas_coords(cell)))
				var origin: Vector2 = child.position + child.map_to_local(cell) - region.size * 0.5
				origin -= Vector2(child.get_cell_tile_data(cell).texture_origin)
				_split_art(atlas.texture, region, origin, cut_y, stump, debris)
			child.hide()
	if prop.has_node("Socket"):
		prop.set_meta(&"post_displaced", true)
		prop.installed = false
	prop.add_child(stump)
	var shadow := debris.duplicate(0) as Node2D
	shadow.name = &"DebrisShadow"
	shadow.modulate = Color(0.18, 0.16, 0.14, 0.23)
	shadow.z_as_relative = false
	shadow.z_index = 1
	shadow.hide()
	prop.add_child(shadow)
	prop.add_child(debris)

	var direction := throw_offset.normalized()
	# A shaft hit low rolls onto one side. Keep some lateral cant for a
	# north/south hit so both the fracture and the length read in this view.
	var side := signf(direction.x)
	if is_zero_approx(side):
		side = 1.0 if hash(prop.name) % 2 == 0 else -1.0
	if loose:
		_topple_loose(prop, debris, shadow, throw_offset, side, animate)
		return
	if mailbox:
		_roll_mailbox(prop, debris, shadow, throw_offset, cut_y, side, animate)
		return
	var lay := Vector2(side * maxf(absf(direction.x), 0.70), direction.y * 0.6)
	var rest_angle := Vector2.UP.angle_to(lay)
	var flight := 0.46 if is_lamp else (0.40 if is_tree else 0.31)
	var skid := 0.27 if not (is_tree or is_lamp) else 0.15
	var travel := throw_offset * (0.50 if is_tree else 1.0)
	var pose := func(elapsed: float):
		var air := minf(elapsed / flight, 1.0)
		var slide := clampf((elapsed - flight) / skid, 0.0, 1.0)
		# The snapped end is kicked clear of its footing, then drops under
		# gravity. Ground friction slows its remaining travel after contact.
		var ground := travel * (0.72 * air + 0.28 * (1.0 - pow(1.0 - slide, 2)))
		var lift := -cut_y * (1.0 - air * air) + travel.length() * 0.4 * air * (1.0 - air)
		var bounce := sin(PI * slide) * (1.0 - slide)
		debris.position = (ground + Vector2.UP * (lift + 3.0 * bounce)).round()
		debris.rotation = rest_angle * (air * (0.55 + 0.45 * air) - 0.055 * bounce)
		shadow.visible = air > 0.65
		shadow.modulate.a = 0.23 * smoothstep(0.65, 1.0, air)
		shadow.position = ground.round() + Vector2(1, 1)
		shadow.rotation = debris.rotation
		if air >= 1.0:
			debris.z_as_relative = false
			debris.z_index = 1
	debris.position = Vector2(0, cut_y)
	if animate:
		prop.create_tween().tween_method(pose, 0.0, flight + skid, flight + skid)
	else:
		pose.call(flight + skid)

static func _topple_loose(prop: Node2D, debris: Node2D, shadow: Node2D, throw_offset: Vector2,
		side: float, animate: bool) -> void:
	var drum := prop.scene_file_path == DRUM
	var pivot := Vector2(0, -8 if prop.scene_file_path == HOSE else (-11 if drum else -16))
	for layer in [debris, shadow]:
		for piece: Node2D in layer.get_children():
			piece.position -= pivot
	var pose_loose := func(t: float):
		var travel := throw_offset * (2.0 if drum else 1.15) * (1.0 - (1.0 - t) ** 2)
		var tip := smoothstep(0.0, 0.80, t)
		var center := pivot + travel
		center.y += (4.0 if drum else 1.0) * tip
		shadow.position = center.round() + Vector2(2, 4)
		shadow.rotation = side * (TAU + 1.4 if drum else 1.45) * tip
		shadow.visible = t > 0.15
		debris.position = (center + Vector2.UP * sin(t * PI) * (5.0 if drum else 2.0)).round()
		debris.rotation = shadow.rotation
		debris.z_as_relative = false
		debris.z_index = 1
	pose_loose.call(0.0)
	if animate:
		prop.create_tween().tween_method(pose_loose, 0.0, 1.0, 0.65)
	else:
		pose_loose.call(1.0)


# Shift the rotation origin into the box so the detached head tumbles around
# its weight, leaving the splintered post at the original mounting point.
static func _roll_mailbox(prop: Node2D, box: Node2D, shadow: Node2D, throw_offset: Vector2,
		cut: float, side: float, animate: bool) -> void:
	var center_y := -20.0 if prop.scene_file_path == MAILBOXES[1] else -24.0
	for layer in [box, shadow]:
		for piece: Node2D in layer.get_children():
			piece.position.y -= center_y - cut
	var travel := throw_offset * 1.65
	var pose := func(t: float):
		var slide := 1.0 - (1.0 - t) ** 2
		var ground := travel * slide
		var hop := absf(sin(PI * 2.5 * t)) * (1.0 - t) * 9.0
		box.position = (ground + Vector2(0, lerpf(center_y, -4.0, slide) - hop)).round()
		box.rotation = side * (TAU + 1.40) * slide
		shadow.show()
		shadow.position = ground.round() + Vector2(1, 1)
		shadow.rotation = box.rotation
		shadow.modulate.a = 0.22 * slide
		if t > 0.48:
			box.z_as_relative = false
			box.z_index = 1
	pose.call(0.0)
	if animate:
		prop.create_tween().tween_method(pose, 0.0, 1.0, 0.82)
	else:
		pose.call(1.0)
