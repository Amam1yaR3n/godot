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


func wall(at: Vector2, size: Vector2) -> void:
	var body := StaticBody2D.new()
	var shape := RectangleShape2D.new()
	shape.size = size
	var collider := CollisionShape2D.new()
	collider.shape = shape
	body.add_child(collider)
	body.position = at
	scene.add_child(body)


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


func run() -> void:
	root.add_child(scene)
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
	var start_health := npc.health
	for i in 50:
		await physics_frame
		car.drive(Vector2.RIGHT * 0.5, BOUNDS, DT)
	check(npc.rig.position.x > 65 and not npc.fallen(), "Slow contact pushes a standing pedestrian")
	check(start_health - npc.health in range(3, 11), "Sustained contact deals speed-based damage once")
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
	before = rear.health
	for i in 100:
		await physics_frame
		tow.drive(Vector2.LEFT, BOUNDS, DT, true)
	check(rear.rig.position.x < -760 and rear.health < before, "Reversing trailer pushes pedestrians without blocking the hitch")
	for heading in 8:
		for offset: float in [-3.0, 0.0, 3.0]:
			await check_launch_lane(heading, offset)
	if not failed:
		print("Vehicle impact checks passed.")
	quit(int(failed))
