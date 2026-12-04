extends RefCounted

enum { LOOSE, SIGN, FOLD, BIN, PUSH, WHEELS, POST, BELT, PLANTER, NET, SLIDE, WORKTOP }

# Minimum contact speed and heavy-contact speed for a passenger car.
const PROFILES := {
	"res://street_props/service/CommercialDumpster.tscn": [PUSH, 34, 106],
	"res://street_props/community_life/RainBarrel.tscn": [LOOSE, 52, 52],
	"res://street_props/yard_life/KettleGrill.tscn": [LOOSE, 52, 52],
	"res://street_props/community_life/LawnMower.tscn": [WHEELS, 23, 82],
	"res://street_props/yard_life/LowToolCabinet.tscn": [LOOSE, 72, 72],
	"res://street_props/yard_life/PottingBench.tscn": [WORKTOP, 49, 112],
	"res://street_props/yard_life/RepairWorkbench.tscn": [WORKTOP, 49, 112],
	"res://street_props/working_dock/FishCleaningTable.tscn": [WORKTOP, 49, 112],
	"res://street_props/yard_life/NarrowRinseSink.tscn": [WORKTOP, 49, 112],
	"res://street_props/beach_sports/PaddleboardRack.tscn": [LOOSE, 75, 75],
	"res://street_props/yard_life/LowKayakRack.tscn": [LOOSE, 75, 75],
	"res://street_props/yard_life/PaddleStand.tscn": [LOOSE, 75, 75],
	"res://street_props/community_life/CornholeBoard.tscn": [LOOSE, 42, 42],
	"res://street_props/community_life/CornholeReturn.tscn": [LOOSE, 42, 42],
	"res://street_props/community_life/SeahorseRider.tscn": [FOLD, 33, 90],
	"res://street_props/beach_sports/LifeguardChair.tscn": [LOOSE, 110, 110],
	"res://street_props/yard_life/CarportHoop.tscn": [LOOSE, 110, 110],
	"res://street_props/commercial/DeliveryScooterEast.tscn": [LOOSE, 62, 62],
	"res://street_props/commercial/DeliveryScooterSouth.tscn": [LOOSE, 62, 62],
	"res://street_props/parking/EmptyBoatTrailer.tscn": [SLIDE, 55, 55],
	"res://street_props/service/BaggedIceFreezer.tscn": [WORKTOP, 109, 156],
	"res://street_props/service/DrinkVendingMachine.tscn": [WORKTOP, 109, 156],
	"res://street_props/commercial/IslandWayfinder.tscn": [LOOSE, 66, 66],
	"res://street_props/commercial/DuplexLightbox.tscn": [LOOSE, 66, 66],
	"res://street_props/nightlife/CafecitoCart.tscn": [PUSH, 35, 83],
	"res://street_props/nightlife/ChalkMenu.tscn": [SIGN, 19, 68],
	"res://street_props/cycle_a_frame/CycleAFrame.tscn": [SIGN, 19, 68],
	"res://street_props/residential/FoldingPatioChair.tscn": [FOLD, 22, 74],
	"res://street_props/beach/FoldingLounger.tscn": [FOLD, 22, 74],
	"res://street_props/litter_bin/StreetLitterBin.tscn": [BIN, 35, 96],
	"res://street_props/commercial/DualStreamBin.tscn": [BIN, 35, 96],
	"res://street_props/press/NewspaperBox.tscn": [LOOSE, 42, 42],
	"res://street_props/press/PeriodicalRack.tscn": [LOOSE, 42, 42],
	"res://street_props/service/DrinkCrates.tscn": [PUSH, 22, 63],
	"res://street_props/commercial/DrinkDisplayRack.tscn": [PUSH, 22, 63],
	"res://street_props/commercial/BeachDisplayRack.tscn": [PUSH, 22, 63],
	"res://street_props/service/HandTruck.tscn": [WHEELS, 13, 72],
	"res://street_props/yard_life/GardenWheelbarrow.tscn": [WHEELS, 13, 72],
	"res://street_props/commercial/EmptyStockCage.tscn": [PUSH, 12, 65],
	"res://street_props/commercial/LoadedStockCage.tscn": [PUSH, 29, 98],
	"res://street_props/commercial/GelatoCart.tscn": [PUSH, 19, 86],
	"res://street_props/commercial/QueuePost.tscn": [POST, 35, 35],
	"res://street_props/commercial/QueueBelt.tscn": [BELT, 25, 25],
	"res://street_props/commercial/QueueReturn.tscn": [BELT, 25, 25],
	"res://street_props/commercial/OpenCafeTable.tscn": [LOOSE, 48, 48],
	"res://street_props/nightlife/PatioTable.tscn": [LOOSE, 48, 48],
	"res://street_props/yard_life/FamilyPatioTable.tscn": [LOOSE, 48, 48],
	"res://street_props/beach/BeachUmbrella.tscn": [LOOSE, 47, 47],
	"res://street_props/commercial/ClayTerraceParasol.tscn": [LOOSE, 47, 47],
	"res://street_props/commercial/LinenTerraceParasol.tscn": [LOOSE, 47, 47],
	"res://street_props/yard_life/FoldingDryingRack.tscn": [FOLD, 22, 64],
	"res://street_props/yard_life/ShortClothesline.tscn": [LOOSE, 42, 42],
	"res://street_props/beach/TowelRail.tscn": [LOOSE, 42, 42],
	"res://street_props/yard_life/LaundryBasket.tscn": [LOOSE, 20, 20],
	"res://street_props/yard_life/SeedlingFlat.tscn": [LOOSE, 20, 20],
	"res://street_props/yard_life/OpenSoilSack.tscn": [LOOSE, 20, 20],
	"res://street_props/yard_life/UprightSpareTire.tscn": [LOOSE, 26, 26],
	"res://street_props/yard_life/ChildTricycle.tscn": [WHEELS, 14, 48],
	"res://street_props/planting_containers/TimberFlowerBox.tscn": [PLANTER, 69, 69],
	"res://street_props/community_life/CompostBays.tscn": [PLANTER, 69, 69],
	"res://street_props/community_life/BeanTrellis.tscn": [LOOSE, 47, 47],
	"res://street_props/community_life/BeanTrellisShort.tscn": [LOOSE, 47, 47],
	"res://street_props/beach/RescueFlag.tscn": [LOOSE, 59, 59],
	"res://street_props/community_life/HarborWindsock.tscn": [LOOSE, 59, 59],
	"res://street_props/beach/LifebuoyStand.tscn": [LOOSE, 59, 59],
	"res://street_props/beach_sports/BeachGearWagon.tscn": [WHEELS, 17, 73],
	"res://street_props/beach_sports/RescueBoard.tscn": [SLIDE, 14, 14],
	"res://street_props/beach_sports/VolleyballNet.tscn": [NET, 52, 52],
	"res://street_props/working_dock/BaitBucket.tscn": [LOOSE, 21, 21],
	"res://street_props/bridge/FishingRodBucket.tscn": [LOOSE, 21, 21],
	"res://street_props/working_dock/PortableCooler.tscn": [LOOSE, 21, 21],
	"res://street_props/working_dock/CrabPot.tscn": [LOOSE, 36, 36],
	"res://street_props/working_dock/StackedCrabPots.tscn": [LOOSE, 36, 36],
}

const BENCH := "res://street_props/yard_life/PottingBench.tscn"
const TRAY := "res://street_props/yard_life/SeedlingFlat.tscn"
const NET_SCENE := "res://street_props/beach_sports/VolleyballNet.tscn"
const QUEUE_BELT := "res://street_props/commercial/QueueBelt.tscn"
const QUEUE_RETURN := "res://street_props/commercial/QueueReturn.tscn"
const IMPACT_DIR := "res://street_props/impact_poses/"
const STATE := &"loose_impact"
const FRAMES := 6


static func hit(prop: StaticBody2D, incoming: Vector2, speed: float, point: Vector2, remember: Callable, vehicle_id: int) -> float:
	if prop.scene_file_path == BENCH:
		if speed < PROFILES[TRAY][1]:
			return -1.0
		for item in prop.get_tree().get_nodes_in_group(&"mounted_seedling_trays"):
			if item.get_parent() == prop.get_parent() and item.position.distance_to(prop.position) < 12:
				if not item.has_meta(STATE):
					hit(item, incoming, speed, point, remember, vehicle_id)
	var profile: Array = PROFILES[prop.scene_file_path]
	var kind: int = profile[0]
	if speed < profile[1]:
		return -1.0
	var previous: Dictionary = prop.get_meta(STATE, {})
	var direction := incoming.normalized()
	var side := 1 if direction.x >= 0 else -1
	var local_point := prop.to_local(point)
	var facing := _facing(prop)
	var offset: Vector2 = previous.get("offset", Vector2.ZERO)
	var stage := FRAMES - 1
	var parts := 0
	var travel := direction * clampf(speed * 0.11, 4, 26)
	if kind in [WHEELS, PUSH] and speed < _tip_speed(prop, profile, facing, direction):
		var motion := prop.get_node_or_null("RollingMotion") as RollingMotion
		if not motion:
			motion = RollingMotion.new()
			motion.name = "RollingMotion"
			prop.add_child(motion)
		var mobility := 0.64 if profile[1] >= 25 else 1.32
		if not motion.push(direction * speed * mobility, remember):
			return -1.0
		return minf(incoming.length()*0.2, float(profile[1])*0.3)
	elif kind in [SIGN, FOLD, BIN, WORKTOP] and speed < profile[2]:
		if previous.get("stage", 0) == 2:
			var still_touching := vehicle_id == int(prop.get_meta(&"last_vehicle",0)) and (
				Engine.get_physics_frames() - int(prop.get_meta(&"last_prop_hit",0)) <= 2)
			prop.set_meta(&"last_prop_hit", Engine.get_physics_frames())
			if still_touching:
				return -1.0
			if prop.scene_file_path.ends_with("/SeahorseRider.tscn"):
				stage = 2
			elif kind != SIGN:
				return -1.0
		else:
			stage = 2
			prop.set_meta(&"last_prop_hit", Engine.get_physics_frames())
			prop.set_meta(&"last_vehicle", vehicle_id)
	elif kind in [PLANTER, NET]:
		if kind == NET:
			# Asset-space left and right project onto Y for the two end-on views.
			var axis: Vector2 = [Vector2.RIGHT, Vector2.LEFT, Vector2.DOWN, Vector2.UP][facing]
			side = -1 if local_point.dot(axis) < 0 else 1
		else:
			side = -1 if local_point.x < 0 else 1
		parts = int(previous.get("parts", 0)) | (1 if side < 0 else 2)
		if parts == previous.get("parts", 0):
			return -1.0
		travel = Vector2.ZERO
	elif kind == BELT:
		var along := local_point.y if prop.scene_file_path == QUEUE_RETURN else local_point.x
		side = -1 if along < 0 else 1
		travel = Vector2.ZERO
	elif kind == SLIDE:
		travel *= 2.4
	if kind in [SIGN, FOLD, BIN, WORKTOP] and stage == 2:
		# The first blow leaves a hittable prop. A fixed bin stays on its footing.
		travel = Vector2.ZERO
	if not previous.is_empty() and previous.get("stage",0) == 2:
		side = previous.side
	# A stall struck in front of a shop must come to rest on the accessible side of its wall.
	if not travel.is_zero_approx():
		var obstruction := KinematicCollision2D.new()
		if prop.test_move(prop.global_transform, travel, obstruction):
			travel = obstruction.get_travel()
	if prop.scene_file_path.get_file() in ["SeahorseRider.tscn", "IslandWayfinder.tscn", "DuplexLightbox.tscn"]:
		travel = Vector2.ZERO
	if kind == POST:
		_release_belts(prop, incoming, speed, remember, vehicle_id)
	var state := {"stage":stage, "offset":offset, "side":side, "parts":parts, "travel":travel}
	apply(prop, state, true)
	remember.call(prop, state)
	if kind == PLANTER or (kind in [BIN, WORKTOP] and stage == 2):
		return -1.0
	return minf(incoming.length()*0.28, float(profile[1])*0.26)


static func _release_belts(post: StaticBody2D, incoming: Vector2, speed: float, remember: Callable, vehicle_id: int) -> void:
	for neighbor in post.get_parent().get_children():
		var vertical := neighbor.scene_file_path == QUEUE_RETURN
		if not vertical and neighbor.scene_file_path != QUEUE_BELT:
			continue
		var delta: Vector2 = neighbor.position - post.position
		var along := absf(delta.y if vertical else delta.x)
		var across := absf(delta.x if vertical else delta.y)
		if across <= 2 and absf(along - (12 if vertical else 16)) <= 2 and neighbor.collision_layer:
			hit(neighbor, incoming, speed, post.global_position, remember, vehicle_id)


static func _facing(prop: StaticBody2D) -> int:
	return int(prop.facing) if "facing" in prop else 0


static func _tip_speed(prop: StaticBody2D, profile: Array, facing: int, direction: Vector2) -> float:
	if profile[0] != WHEELS:
		return profile[2]
	var along_x := prop.scene_file_path.get_file() in ["GardenWheelbarrow.tscn","ChildTricycle.tscn"]
	if facing >= 2:
		along_x = not along_x
	return float(profile[2]) * lerpf(0.75, 1.3, absf(direction.x if along_x else direction.y))


static func apply(prop: StaticBody2D, state: Dictionary, animate: bool) -> void:
	var previous: Dictionary = prop.get_meta(STATE, {})
	prop.position += Vector2(state.offset) - Vector2(previous.get("offset",Vector2.ZERO))
	prop.set_meta(STATE,state)
	var stage: int = state.stage
	if stage == 0:
		return
	var motion := prop.get_node_or_null("RollingMotion")
	if motion:
		motion.set_physics_process(false)
	var profile: Array = PROFILES[prop.scene_file_path]
	var kind: int = profile[0]
	var facing := _facing(prop)
	var name := prop.scene_file_path.get_file().get_basename()
	var partial := kind == NET or kind == PLANTER
	var directions := 4 if partial else 2
	var pose := prop.get_node_or_null("ImpactPose") as Sprite2D
	if not pose:
		pose = Sprite2D.new()
		pose.name = "ImpactPose"
		pose.texture = load(IMPACT_DIR + name + ".png")
		pose.hframes = FRAMES
		var views := 4 if "facing" in prop else 1
		if "fabric" in prop or "angle_along_shore" in prop:
			views *= 2
		if "face" in prop:
			views = 2
		pose.vframes = directions * views
		for child in prop.get_children():
			if child is PointLight2D:
				child.set_strength(0)
				for group in [&"street_beacons", &"street_service"]:
					if child.is_in_group(group):
						child.remove_from_group(group)
			if child is CanvasItem and not child is CollisionShape2D and not child is CollisionPolygon2D:
				child.hide()
		prop.add_child(pose)
		var condition := prop.get_node_or_null("Condition") as Area2D
		if condition:
			# The loose scooter or trailer carries its shot hull and smoke as it slides.
			condition.show()
			pose.modulate = prop.get_node("Art").modulate
			var follow := RemoteTransform2D.new()
			pose.add_child(follow)
			follow.remote_path = follow.get_path_to(condition)
			follow.update_scale = false
			follow.update_rotation = false
	var row := facing
	if "fabric" in prop:
		row += 4 * int(prop.fabric)
	if "angle_along_shore" in prop and prop.angle_along_shore:
		row += 4
	if "face" in prop:
		row = prop.face
	row *= directions
	row += int(state.side > 0) + (2 if state.parts == 3 else 0)
	if kind == NET:
		_net_collision(prop,facing,state.parts)
	elif kind != PLANTER and stage == FRAMES - 1:
		prop.collision_layer = 0
		prop.collision_mask = 0
	var prior_tween := prop.get_meta(&"pose_tween", null) as Tween if prop.has_meta(&"pose_tween") else null
	if prior_tween:
		prior_tween.kill()
	var spring := name == "SeahorseRider"
	var first := 0 if partial or spring else int(previous.get("stage",0))
	var start := pose.position
	if name == "SeedlingFlat" and prop.on_bench:
		start = Vector2(0,-16)
	var finish: Vector2 = state.travel
	if name == "CarportHoop":
		finish += Vector2(0,48)
	var frame_at := func(value: float):
		pose.frame_coords = Vector2i(clampi(roundi(value),0,FRAMES-1),row)
	if animate:
		var tween := prop.create_tween().set_parallel()
		prop.set_meta(&"pose_tween",tween)
		var duration := 0.28 if stage == 2 else 0.52
		frame_at.call(first)
		pose.position = start
		tween.tween_method(frame_at,float(first),float(stage),duration)
		tween.tween_property(pose,"position",finish.round(),duration).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		if spring and stage==2:
			tween.chain().tween_method(frame_at,2.0,0.0,.18)
			tween.chain().tween_method(func(t: float):
				pose.frame_coords = Vector2i(roundi(sin(t*PI)),row^1),0.0,1.0,.16)
	else:
		frame_at.call(0 if spring and stage==2 else stage)
		pose.position = finish.round()
	if stage == FRAMES - 1 and not partial:
		# An overturned cart or freight cage still stands above the pavement.
		# Sort that volume with the storefront; flat debris goes under wheels.
		var tall := name in ["CafecitoCart","GelatoCart","EmptyStockCage","LoadedStockCage","BeachGearWagon"]
		prop.y_sort_enabled = tall
		pose.z_as_relative = false
		pose.z_index = prop.z_index if tall else (2 if name=="CarportHoop" else 1)


static func _net_collision(prop: StaticBody2D, facing: int, parts: int) -> void:
	prop.get_node("Foot").disabled = true
	var foot := prop.get_node_or_null("StandingPost") as CollisionShape2D
	if parts == 3:
		prop.collision_layer = 0
		if foot:
			foot.disabled = true
		return
	if not foot:
		foot = CollisionShape2D.new()
		foot.name = "StandingPost"
		var circle := CircleShape2D.new()
		circle.radius = 3
		foot.shape = circle
		prop.add_child(foot)
	var axis: Vector2 = [Vector2.RIGHT,Vector2.LEFT,Vector2(0,0.6),Vector2(0,-0.6)][facing]
	foot.position = axis * (69 if parts == 1 else -69)


class RollingMotion extends Node:
	var velocity := Vector2.ZERO
	var save_state: Callable

	func push(kick: Vector2, remember: Callable) -> bool:
		save_state = remember
		velocity = kick.limit_length(125)
		set_physics_process(true)
		return advance(1.0 / Engine.physics_ticks_per_second)

	func _physics_process(delta: float) -> void:
		advance(delta)

	func advance(delta: float) -> bool:
		var prop := get_parent() as StaticBody2D
		var travel := velocity * delta
		var hit := KinematicCollision2D.new()
		if prop.test_move(prop.global_transform,travel,hit):
			travel = hit.get_travel()
			velocity = Vector2.ZERO
		else:
			velocity = velocity.move_toward(Vector2.ZERO,112.0*delta)
		if velocity.length_squared() < 1.0:
			set_physics_process(false)
		if travel.length_squared() < 0.0001:
			return false
		var state: Dictionary = prop.get_meta(STATE,{"stage":0,"side":1,"parts":0,"travel":Vector2.ZERO,"offset":Vector2.ZERO})
		prop.position += travel
		state.offset += travel
		prop.set_meta(STATE,state)
		save_state.call(prop,state)
		return true
