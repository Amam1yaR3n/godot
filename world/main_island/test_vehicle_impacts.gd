extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_vehicle_impacts.gd.

const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const BoatTow := preload("res://vehicles/boat_tow/BoatTow.tscn")
const Resident := preload("res://characters/crowd/Resident.tscn")
const Combat := preload("res://characters/npc_combat.gd")
const BOUNDS := Rect2(-1500, -1500, 3000, 3000)
const DT := 1.0 / 60.0
var failed := false
var scene := Node2D.new()


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func resident(at: Vector2) -> Combat:
	var actor := Resident.instantiate()
	actor.position = at
	scene.add_child(actor)
	return actor.get_node("Combat")


func wall(at: Vector2, size: Vector2) -> StaticBody2D:
	var body := StaticBody2D.new()
	var shape := RectangleShape2D.new()
	shape.size = size
	var collider := CollisionShape2D.new()
	collider.shape = shape
	body.add_child(collider)
	body.position = at
	scene.add_child(body)
	return body


func check_launch_lane(heading: int, offset: float) -> void:
	var car := Sedan.instantiate()
	car.heading = heading
	car.drive_speed = 210.0
	car.position = Vector2(0, -800)
	scene.add_child(car)
	var forward := Vector2.from_angle(heading * PI / 4.0)
	var side := forward.orthogonal()
	var start: Vector2 = car.position
	var npc := resident(start + forward * 65 + side * offset)
	npc.health = 100
	var impact_health := -1
	car.velocity = forward * car.drive_speed
	for i in 88:
		await physics_frame
		car.drive(forward, BOUNDS, DT, true)
		if impact_health < 0 and npc.fallen():
			impact_health = npc.health
	var landing := (npc.rig.position - start).dot(side)
	var half_width := 0.0
	for point: Vector2 in car.get_node("Footprint").polygon:
		half_width = maxf(half_width, absf(point.dot(side)))
	var label := " (heading %d, offset %.1f)" % [heading, offset]
	check(impact_health > 0 and npc.health == impact_health, "A straight pass only hits the launched NPC once" + label)
	check(absf(landing) > half_width and (offset == 0 or signf(landing) == signf(offset)),
			"Landing clears the vehicle on the struck side" + label)
	check((car.position - npc.rig.position).dot(forward) > 35, "Car has passed the landing site" + label)
	if heading == 0 and offset == 0:
		# A later pass aimed directly at the landing site can still run the NPC over.
		car.heading = 4
		car.position.y = npc.rig.position.y
		car.velocity = Vector2.LEFT * car.drive_speed
		for i in 65:
			await physics_frame
			car.drive(Vector2.LEFT, BOUNDS, DT, true)
		check(car.position.x < npc.rig.position.x and npc.health < impact_health, "A separate pass can run over the prone NPC")
	npc.rig.free()
	car.free()


func parked_impact(target_scene: PackedScene, offset: float, speed: float) -> float:
	var striker: VehicleChassis = Sedan.instantiate()
	var target: VehicleChassis = target_scene.instantiate()
	striker.heading = 0
	target.heading = 0
	striker.position = Vector2(-175, -1100)
	target.position = Vector2(0, -1100 + offset)
	scene.add_child(striker)
	scene.add_child(target)
	var start := target.position
	var contact_x := -INF
	var signals := [0, 0]
	striker.hard_impact.connect(func(_direction, _strength): signals[0] += 1)
	target.hard_impact.connect(func(_direction, _strength): signals[1] += 1)
	striker.velocity = Vector2.RIGHT * speed
	for tick in 520:
		await physics_frame
		var throttle := speed / striker.drive_speed if contact_x == -INF else 0.0
		striker.drive(Vector2.RIGHT * throttle, BOUNDS, DT, true)
		if contact_x == -INF and striker.get_slide_collision_count() > 0:
			contact_x = striker.position.x
		if is_finite(contact_x) and target.velocity.is_zero_approx() and striker.velocity.is_zero_approx():
			break
	var distance := target.position.distance_to(start)
	check(is_finite(contact_x), "Bumpers made contact")
	if speed > 100:
		for car: VehicleChassis in [striker, target]:
			check(car.condition.health < car.condition.max_health and car.condition.health >= car.condition.max_health*0.96,
					"Both cars take a small amount of impact damage")
	if speed > 100.0:
		check(signals == [1, 1] and striker.position.x > contact_x,
				"Both cars receive one impact and the striking car carries momentum")
		if offset != 0.0:
			check(target.heading != 0 and striker.heading != 0, "An offset impact turns both bodies")
		else:
			check(target.heading == 0 and striker.heading == 0, "A flat bumper hit stays centered")
	else:
		check(distance < 1.0 and signals == [0, 0], "Parking contact stays gentle and gives no camera kick")
	striker.free()
	target.free()
	return distance


func check_head_on_impact() -> void:
	var left: VehicleChassis = Sedan.instantiate()
	var right: VehicleChassis = Sedan.instantiate()
	left.heading = 0
	right.heading = 4
	left.position = Vector2(-65, -1100)
	right.position = Vector2(65, -1100)
	scene.add_child(left)
	scene.add_child(right)
	left.velocity = Vector2.RIGHT * left.drive_speed
	right.velocity = Vector2.LEFT * right.drive_speed
	var feedback: Array[Vector2] = []
	left.hard_impact.connect(func(direction, _strength): feedback.append(direction))
	right.hard_impact.connect(func(direction, _strength): feedback.append(direction))
	var contact_gap := 0.0
	for tick in 50:
		await physics_frame
		left.drive(Vector2.RIGHT if feedback.is_empty() else Vector2.ZERO, BOUNDS, DT, true)
		right.drive(Vector2.LEFT if feedback.is_empty() else Vector2.ZERO, BOUNDS, DT, true)
		if not feedback.is_empty() and contact_gap == 0.0:
			contact_gap = right.position.x - left.position.x
	check(feedback.size() == 2 and feedback[0].dot(feedback[1]) < -0.99,
			"Head-on drivers feel opposite impacts exactly once")
	check(contact_gap > 0.0 and right.position.x - left.position.x > contact_gap + 6.0,
			"Both driven cars rebound apart after a head-on crash")
	left.free()
	right.free()


func check_truck_pushes_sedan() -> void:
	var truck: VehicleChassis = preload("res://vehicles/tipper_truck/TipperTruck.tscn").instantiate()
	var sedan: VehicleChassis = Sedan.instantiate()
	truck.heading = 0
	sedan.heading = 0
	truck.position.x = -110
	scene.add_child(truck)
	scene.add_child(sedan)
	var approach_speed := 150.0
	var throttle := Vector2.RIGHT * (approach_speed / truck.drive_speed)
	truck.velocity = Vector2.RIGHT * approach_speed
	var exit_speed := 0.0
	for tick in 150:
		await physics_frame
		truck.drive(throttle, BOUNDS, DT, true)
		if not throttle.is_zero_approx() and truck.get_slide_collision_count() > 0:
			exit_speed = truck.velocity.x
			check(is_equal_approx(truck.zoom_speed(), approach_speed) and is_zero_approx(sedan.zoom_speed()),
					"A collision preserves the approach framing for both drivers")
			throttle = Vector2.ZERO
	check(exit_speed > 0.75 * approach_speed and exit_speed < approach_speed,
			"A truck retains most of its speed when it rear-ends a parked sedan")
	check(sedan.position.x > 40.0 and sedan.velocity.is_zero_approx(),
			"The lighter sedan rolls clear after the truck releases the throttle")
	truck.free()
	sedan.free()


func check_solid_impacts() -> void:
	await check_head_on_impact()
	await check_truck_pushes_sedan()
	var sedan_travel := await parked_impact(Sedan, 0, 246)
	var heavy_travel := await parked_impact(preload("res://vehicles/refuse_truck/RefuseTruck.tscn"), 0, 246)
	check(sedan_travel > 30 and sedan_travel < 55 and heavy_travel < sedan_travel * 0.6,
			"A parked sedan rolls about half a car length and a heavy truck resists the same impact")
	await parked_impact(Sedan, 12, 246)
	await parked_impact(Sedan, 0, 25)
	check(await parked_impact(BoatTow, 0, 246) > 6, "A hit on the trailer moves its towing vehicle")

	var car: VehicleChassis = Sedan.instantiate()
	car.heading = 0
	car.position = Vector2(-100, -1000)
	scene.add_child(car)
	var barrier := wall(Vector2(0, -1000), Vector2(4, 80))
	var impact_tick := -1
	var forward_tick := -1
	var contact_x := 0.0
	var retreat := 0.0
	var signals := [0]
	car.hard_impact.connect(func(_direction, _strength): signals[0] += 1)
	car.velocity = Vector2.RIGHT * car.drive_speed
	var camera := preload("res://world/follow_camera.gd").new()
	car.add_child(camera)
	camera.vehicle = car
	camera.set_process(false)
	car.hard_impact.connect(camera.impact_kick)
	var approach_zoom := camera.target_zoom()
	camera.zoom = Vector2.ONE * approach_zoom
	var closest_zoom := approach_zoom
	for tick in 135:
		await physics_frame
		car.drive(Vector2.RIGHT, BOUNDS, DT, true)
		camera._process(DT)
		closest_zoom = maxf(closest_zoom, camera.zoom.x)
		if impact_tick < 0 and car.velocity.x < 0:
			impact_tick = tick
			contact_x = car.position.x
		if impact_tick >= 0:
			retreat = maxf(retreat, contact_x - car.position.x)
			if forward_tick < 0 and car.velocity.x > 0:
				forward_tick = tick
	var recovery := (forward_tick - impact_tick) * DT
	check(retreat > 15 and retreat < 27 and recovery > 0.39 and recovery < 0.61,
			"A hard wall hit throws the body back and briefly limits held throttle")
	check(signals == [1] and car.heading == 0, "Holding against a flat wall gives one kick without spinning")
	check(is_equal_approx(closest_zoom, approach_zoom), "Impact and rebound do not pull the lens in")
	for tick in 150:
		await physics_frame
		car.drive(Vector2.ZERO, BOUNDS, DT, true)
		camera._process(DT)
	check(is_equal_approx(camera.zoom.x, camera.PARKED_ZOOM), "Releasing throttle restores stopped framing")
	barrier.free()
	car.free()


func lamp_speed_loss(vehicle: PackedScene, approach_speed := 150.0) -> float:
	var car: VehicleChassis = vehicle.instantiate()
	var lamp := preload("res://street_props/StreetLamp.tscn").instantiate()
	car.heading = 0
	car.position.x = -100
	scene.add_child(car)
	scene.add_child(lamp)
	car.velocity = Vector2.RIGHT * approach_speed
	var kicks: Array[Vector2] = []
	car.hard_impact.connect(func(direction, _strength): kicks.append(direction))
	for tick in 90:
		await physics_frame
		car.drive(Vector2.RIGHT * (approach_speed / car.drive_speed), BOUNDS, DT, true)
		if lamp.collision_layer == 0:
			break
	var loss := approach_speed - car.velocity.x
	check(is_equal_approx(car.zoom_speed(), approach_speed), "Breaking through a prop preserves the approach framing")
	if approach_speed <= VehicleChassis.HARD_IMPACT_SPEED:
		check(kicks.is_empty(), "A low-speed lamp break stays below the hard impact threshold")
	elif vehicle == Sedan:
		check(kicks.size() == 1 and kicks[0].x < 0.0, "Breaking the lamp gives the sedan a single impact kick")
	check(lamp.collision_layer == 0 and car.velocity.x > 0.0, "Vehicle breaks through the lamp")
	lamp.free()
	car.free()
	return loss


func check_breakable_props() -> void:
	await lamp_speed_loss(Sedan, 85.0)
	var sedan_loss := await lamp_speed_loss(Sedan)
	var truck_loss := await lamp_speed_loss(preload("res://vehicles/tipper_truck/TipperTruck.tscn"))
	check(truck_loss > 0.0 and truck_loss < sedan_loss * 0.65,
			"The truck loses substantially less speed than the sedan through the same lamp")
	var car: VehicleChassis = Sedan.instantiate()
	car.heading = 0
	scene.add_child(car)
	for asset: PackedScene in [preload("res://street_props/traffic/StopSign.tscn"),
			preload("res://street_props/StreetLamp.tscn"),
			preload("res://vegetation/street_tree/LawnSapling.tscn"),
			preload("res://street_props/residential/PostMailbox.tscn"),
			preload("res://street_props/front_yard/TwinMailboxes.tscn"),
			preload("res://street_props/bridge/IslandWelcome.tscn"),
			preload("res://street_props/neighborhood_utilities/ClusterMailboxes.tscn"),
			preload("res://street_props/verge_bollards/TimberBollard.tscn"),
			preload("res://street_props/verge_bollards/ReflectivePost.tscn"),
			preload("res://street_props/nightlife/CafecitoCart.tscn"),
			preload("res://street_props/old_street/ConstructionDrum.tscn")]:
		var prop: StaticBody2D = asset.instantiate()
		prop.position = Vector2(0, -1200)
		scene.add_child(prop)
		car.position = prop.position + Vector2(-65, 0)
		car.park()
		for i in 100:
			await physics_frame
			car.drive(Vector2.RIGHT * 0.1, BOUNDS, DT, true)
		check(car.condition.health == car.condition.max_health, "Contact with an intact breakable prop is harmless to the car")
		check(prop.collision_layer != 0 and car.position.x < 0, "Parking contact leaves %s standing" % prop.name)
		car.position = prop.position + Vector2(-70, 0)
		car.velocity = Vector2.RIGHT * car.drive_speed
		var loss := 0.0
		var last_angle := 0.0
		var spin := 0.0
		for i in 75:
			await physics_frame
			var speed := car.velocity.x
			car.drive(Vector2.RIGHT, BOUNDS, DT, true)
			loss = maxf(loss, speed - car.velocity.x)
			var section := prop.get_node_or_null("BrokenTop") as Node2D
			if section:
				spin += absf(angle_difference(last_angle, section.rotation))
				last_angle = section.rotation
		check(car.condition.health == car.condition.max_health, "Breaking a prop is harmless to the car")
		if prop.scene_file_path in VehicleChassis.PropBreakage.MAILBOXES or prop.scene_file_path == VehicleChassis.PropBreakage.DRUM:
			check(spin > TAU, "%s tumbles through a full rotation" % prop.name)
		check(prop.collision_layer == 0 and car.position.x > 90 and loss > car.drive_speed * 0.10 and loss < car.drive_speed * 0.35,
				"A direct hit breaks %s and carries through with a noticeable speed drop" % prop.name)
		if prop.scene_file_path == VehicleChassis.PropBreakage.COFFEE_CART:
			var pose := prop.get_node("ImpactPose") as Sprite2D
			check(pose.position.x > 4 and pose.frame_coords.x == 5 and pose.z_index == prop.z_index,
					"The cart and its loose countertop equipment settle in street depth order")
			check(not prop.get_node("Lamp").enabled and not prop.get_node("AwningBounce").enabled,
					"The overturned cart's lights go out")
			prop.free()
			continue
		var top := prop.get_node("BrokenTop") as Node2D
		var base := prop.get_node("BrokenBase") as Node2D
		if prop.scene_file_path == VehicleChassis.PropBreakage.DRUM:
			check(base.get_child_count() == 0 and top.position.x > 4, "%s topples whole" % prop.name)
		else:
			check(base.get_child_count() > 0 and base.position == Vector2.ZERO and top.position.x > 4,
					"The detached section of %s separates from its fixed stump" % prop.name)
		check(top.scale.is_equal_approx(Vector2.ONE) and absf(top.rotation) > 1.0 and top.z_index < car.z_index,
				"The fallen section keeps its size and lies beneath passing cars")
		if prop.has_node("Pool"):
			check(not prop.get_node("Pool").enabled and not prop.get_node("Glow").visible,
					"A fallen street lamp goes dark")
		if prop.has_node("Mulch"):
			check(prop.get_node("Mulch").transform == Transform2D.IDENTITY, "The tree bed stays in place")
		prop.free()
	car.free()


func check_yard_props() -> void:
	var car: VehicleChassis = Sedan.instantiate()
	car.heading = 0
	scene.add_child(car)
	var bin := preload("res://street_props/residential/WheelieBin.tscn").instantiate()
	bin.position = Vector2(0, -1200)
	scene.add_child(bin)
	car.position = bin.position - Vector2(68, 0)
	for i in 120:
		await physics_frame
		car.drive(Vector2.RIGHT * 0.14, BOUNDS, DT, true)
	check(bin.position.x > 16 and bin.collision_layer != 0 and bin.get_node("Art").visible,
			"A gentle push moves the upright bin and its collider")
	# A reloaded upright bin has its new footprint and can still be tipped.
	var state: Dictionary = bin.get_node("BinMotion").impact_state
	var pushed_to: Vector2 = bin.position
	bin.free()
	bin = preload("res://street_props/residential/WheelieBin.tscn").instantiate()
	scene.add_child(bin)
	VehicleChassis.PropBreakage.restore(bin, {bin.name: {NodePath("."): state}})
	check(bin.position.is_equal_approx(pushed_to) and bin.collision_layer != 0, "Restore the rolled bin")
	car.position = bin.position - Vector2(100, 0)
	car.velocity = Vector2.RIGHT * car.drive_speed
	for i in 100:
		await physics_frame
		car.drive(Vector2.RIGHT, BOUNDS, DT, true)
	var tipped := bin.get_node_or_null("TippedBin") as Sprite2D
	check(tipped != null and tipped.frame_coords.y > 5 and absf(tipped.rotation) > 1.0 and bin.collision_layer == 0,
			"A second, hard impact tips the bin and swings the hinged lid open")
	bin.free()
	var fence := preload("res://street_props/boundaries/PicketPanel.tscn").instantiate()
	fence.position = Vector2(0, -1050)
	fence.run_modules = 7
	scene.add_child(fence)
	car.heading = 2
	car.position = fence.position + Vector2(96, -80)
	car.velocity = Vector2.DOWN * car.drive_speed
	for i in 80:
		await physics_frame
		car.drive(Vector2.DOWN, BOUNDS, DT, true)
	var panels: Dictionary = fence.get_meta(&"broken_panels", {})
	check(panels.has(3) and not panels.has(1) and not panels.has(5) and car.position.y > fence.position.y + 60,
			"The car crosses the struck span of a long fence")
	for index in [1, 3, 5]:
		var query := PhysicsPointQueryParameters2D.new()
		query.position = fence.position + Vector2(index * 32, 0)
		var hits := car.get_world_2d().direct_space_state.intersect_point(query)
		var solid := hits.any(func(hit): return hit.collider == fence)
		check(solid == (index != 3), "Fence collision follows the local opening")
		check((fence.get_node("RunArt").get_cell_source_id(Vector2i(index, 0)) >= 0) == solid,
				"Fence paint agrees with remaining collision")
	fence.free()
	var vertical := preload("res://street_props/boundaries/TimberFence.tscn").instantiate()
	vertical.position = Vector2(-100, -1150)
	vertical.piece = 1
	vertical.run_modules = 6
	scene.add_child(vertical)
	var missing := {0: Vector2.LEFT * 15, 3: Vector2.RIGHT * 18, 5: Vector2.LEFT * 20}
	VehicleChassis.PropBreakage.restore(vertical, {vertical.name: {NodePath("."): missing}})
	await physics_frame
	for i in 6:
		var foot := vertical.get_node("ModuleFoot%d" % i) as CollisionPolygon2D
		var painted: bool = vertical.get_node("Art").visible if i == 0 else vertical.get_node("RunArt").get_cell_source_id(Vector2i(0, i)) >= 0
		check(foot.disabled == missing.has(i) and painted != foot.disabled,
				"Restore independent end and middle gaps in a north-south fence")
	vertical.free()
	car.free()


func check_motorcycle_wall_sound(obstacle: PackedScene, start_x: float, speed: float, level: int) -> void:
	var wall_scene: Node2D = obstacle.instantiate()
	wall_scene.position = Vector2(0, -1300)
	scene.add_child(wall_scene)
	var bike: VehicleChassis = preload("res://vehicles/dirt_bike/DirtBike.tscn").instantiate()
	bike.heading = 0
	bike.position = wall_scene.position + Vector2(start_x, -2)
	scene.add_child(bike)
	bike.player_driven = true
	bike.velocity = Vector2.RIGHT * speed
	var heard := false
	for i in 90:
		await physics_frame
		bike.drive(Vector2.RIGHT * speed / bike.drive_speed, BOUNDS, DT, true)
		for child in bike.get_children():
			if child is AudioStreamPlayer2D and child.playing and child.stream == VehicleChassis.CAR_CRASH[level]:
				heard = true
		if heard:
			break
	check(not bike.condition.wrecked and not bike.condition.smoke, "A motorcycle wall impact leaves its frame intact")
	check(heard, "Motorcycle collision plays the expected wall impact for " + obstacle.resource_path)
	bike.free()
	wall_scene.free()


func check_deferred_drive() -> void:
	var car: VehicleChassis = Sedan.instantiate()
	car.heading = 0
	scene.add_child(car)
	await physics_frame
	car.velocity = Vector2.RIGHT * car.drive_speed
	car.drive(Vector2.RIGHT, BOUNDS, 2.0 * DT, true)
	check(is_equal_approx(car.position.x, car.drive_speed * 2.0 * DT),
			"A staggered driver completes both steps of the surveyed motion")
	check(car.is_in_group(VehicleChassis.ACTIVE_TRAFFIC), "A moving car enters the approach scan")
	car.park()
	check(not car.is_in_group(VehicleChassis.ACTIVE_TRAFFIC), "Parking retires a car from the approach scan")
	car._receive_push(Vector2.RIGHT * 65.0, BOUNDS)
	check(car.is_in_group(VehicleChassis.ACTIVE_TRAFFIC), "A pushed parked car re-enters the approach scan")
	car.free()


func run() -> void:
	root.add_child(scene)
	await check_deferred_drive()
	await check_motorcycle_wall_sound(preload("res://street_props/breeze_wall/BreezeWall.tscn"), -85, 85, 1)
	await check_motorcycle_wall_sound(preload("res://buildings/corner_offices/CornerOfficesFront.tscn"), -220, 220, 2)
	await check_breakable_props()
	await check_yard_props()
	await check_solid_impacts()
	var car := Sedan.instantiate()
	scene.add_child(car)
	car.heading = 0
	car.position = Vector2(0, -400)
	car.velocity = Vector2.RIGHT * car.drive_speed * car.cruise_speed_ratio
	wall(Vector2(64, -400), Vector2(4, 100))
	var contact_x := -INF
	var retreat := 0.0
	var drove_forward_again := false
	for i in 40:
		await physics_frame
		car.drive(Vector2.RIGHT, BOUNDS, DT)
		if contact_x == -INF and car.velocity.x < 0:
			contact_x = car.position.x
		if contact_x != -INF:
			retreat = maxf(retreat, contact_x - car.position.x)
			drove_forward_again = drove_forward_again or car.velocity.x > 0
	check(retreat > 3.0 and drove_forward_again, "Held throttle allows a visible rebound and then accelerates again")
	car.park()
	car.position = Vector2.ZERO
	var npc := resident(Vector2(46, 0))
	var hit_gains: Array[float] = []
	var record_vehicle_hit := func(node: Node):
		if node is AudioStreamPlayer2D and node.stream == Combat.VEHICLE_HIT:
			hit_gains.append(node.volume_db)
	node_added.connect(record_vehicle_hit)
	var start_health := npc.health
	for i in 50:
		await physics_frame
		car.drive(Vector2.RIGHT * 0.5, BOUNDS, DT)
	check(npc.rig.position.x > 65 and not npc.fallen(), "Slow contact pushes a standing pedestrian")
	var lost_health := start_health - npc.health
	check(lost_health == floorf(lost_health) and lost_health >= 3 and lost_health <= 10, "Sustained contact deals speed-based damage once")
	check(hit_gains.size() == 1, "Pushing a pedestrian plays one impact sound")
	check(car.velocity.x > 0 and absf(car.velocity.y) < 0.1, "Pushing preserves the vehicle trajectory")

	car.park()
	car.position = Vector2(0, 200)
	car.velocity = Vector2(220, 0)
	var fast := resident(Vector2(40, 200))
	var before := fast.health
	wall(Vector2(125, 200), Vector2(4, 150))
	var flew := false
	var rebounded := false
	for i in 90:
		await physics_frame
		car.drive(Vector2.RIGHT, BOUNDS, DT, true)
		flew = flew or (fast.rig.body.position.y < -3 and fast.rig.velocity.x > 0)
		rebounded = rebounded or car.velocity.x < -20
	check(flew and fast.fallen() and fast.rig.position.x > 75, "High-speed impact carries the falling pose in an arc")
	check(fast.rig.body.position.y == 0 and fast.rig.position.x < 123, "Landing stays on the near side of a wall")
	check(before - fast.health > start_health - npc.health, "Faster contact does greater damage")
	check(hit_gains.size() == 2 and hit_gains[0] < hit_gains[1], "A fast hit plays once at a higher gain")
	check(rebounded and car.position.x < 92, "A head-on wall impact rebounds and remains outside")

	car.park()
	car.heading = 1
	car.position = Vector2(-44, 470)
	car.velocity = Vector2(145, 145)
	wall(Vector2(30, 530), Vector2(4, 250))
	var scraped := false
	for i in 42:
		await physics_frame
		car.drive(Vector2.ONE.normalized(), BOUNDS, DT, true)
		scraped = scraped or (car.velocity.x < -5 and car.velocity.y > 50)
	check(scraped and car.position.y > 535, "Oblique wall impact retains tangential motion")

	car.park()
	car.heading = 0
	car.position = Vector2(0, 740)
	var prone := resident(Vector2(45, 741))
	prone._knock_out(true)
	before = prone.health
	for i in 60:
		await physics_frame
		car.drive(Vector2.RIGHT, BOUNDS, DT, true)
	check(car.position.x > 110 and prone.rig.position == Vector2(45, 741), "Car crosses a settled pedestrian")
	check(prone.health < before and prone.rig.z_index < car.z_index, "Prone pedestrian takes run-over damage beneath the vehicle")

	car.park()
	car.position = Vector2(0, 1000)
	car.velocity = Vector2(245, 0)
	var corner := resident(Vector2(40, 1010))
	for i in 18:
		await physics_frame
		car.drive(Vector2.RIGHT, BOUNDS, DT, true)
	check(corner.rig.position.x > 55 and corner.rig.position.y > 1020, "A bumper corner transfers momentum outward")

	var tow := BoatTow.instantiate()
	tow.heading = 0
	tow.position = Vector2(-600, 0)
	scene.add_child(tow)
	var rear := resident(tow.trailer.global_position + Vector2(-45, 0))
	var sounds_before_trailer := hit_gains.size()
	before = rear.health
	for i in 100:
		await physics_frame
		tow.drive(Vector2.LEFT, BOUNDS, DT, true)
	check(rear.rig.position.x < -760 and rear.health < before, "Reversing trailer pushes pedestrians without blocking the hitch")
	check(hit_gains.size() == sounds_before_trailer + 1, "Reversing trailer plays one pedestrian impact")
	node_added.disconnect(record_vehicle_hit)
	for heading in 8:
		for offset: float in [-3.0, 0.0, 3.0]:
			await check_launch_lane(heading, offset)
	if not failed:
		print("Vehicle impact checks passed.")
	quit(int(failed))
