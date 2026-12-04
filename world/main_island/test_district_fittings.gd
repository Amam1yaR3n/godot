extends SceneTree

const Impact := preload("res://street_props/vehicle_breakage.gd")
const Fixture := preload("res://street_props/fixture_impact.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const BOUNDS := Rect2(-1000,-1000,2000,2000)
var yard := Node2D.new()
var failures := 0


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)


func drive(car: VehicleChassis, start: Vector2, direction: Vector2, ticks := 65) -> void:
	car.position = start
	car.heading = 0 if direction == Vector2.RIGHT else 6
	car.velocity = direction * car.drive_speed
	for i in ticks:
		await physics_frame
		car.drive(direction,BOUNDS,1.0/60.0,true)


func place(path: String) -> Node2D:
	var prop: Node2D = load(path).instantiate()
	prop.name = "Placement"
	prop.set_meta("placement_order", 0)
	yard.add_child(prop)
	return prop


func run() -> void:
	root.add_child(yard)
	var car: VehicleChassis = Sedan.instantiate()
	yard.add_child(car)
	var paths := Fixture.SPEED.keys()
	paths.append_array([Impact.HOSE, "res://street_props/nightlife/NeonArrow.tscn",
		"res://vegetation/topiary/CubeTopiary.tscn"])
	for path: String in paths:
		yard.set_meta("broken_placements", {})
		var prop := place(path) as StaticBody2D
		if path == Fixture.GATE or path == Fixture.WICKET:
			await drive(car,Vector2(13,85),Vector2.UP)
		elif path in [Fixture.ROPE,Fixture.CHAIN,Fixture.HEDGE]:
			await drive(car,Vector2(-25,85),Vector2.UP)
		else:
			await drive(car,Vector2(-95,0),Vector2.RIGHT)
		var states: Dictionary = yard.get_meta("broken_placements")
		check(states.has(prop.name), path + " missing impact")
		if path in [Fixture.BRICKS,Fixture.SEAT,Fixture.CABINET,Fixture.VERGE_BOX]:
			check(prop.collision_layer != 0 and car.position.x < 0,path + " lost its solid base")
		if path in [Fixture.ROPE,Fixture.CHAIN,Fixture.HEDGE]:
			check(prop.collision_layer != 0 and prop.get_meta("fixture_damage",{}).size() == 1,
					path + " lost its neighbouring section")
		if path == Fixture.GATE:
			check(prop.get_node("LeafWest").disabled and not prop.get_node("LeafEast").disabled,
					"The impact must leave the opposite leaf intact")
		prop.free()
		prop = place(path)
		Impact.restore(prop,states)
		if Fixture.SPEED.has(path):
			check(prop.has_meta("fixture_damage"),path + " failed to restore")
		if path in [Fixture.WALL_LIGHT, Fixture.STEP_LIGHT]:
			check(not prop.get_node("Pool").enabled and not prop.get_node("Pool").is_in_group("street_service"),
					"The damaged fitting must stay dark after streaming")
		if path == Fixture.GATE:
			prop.set("open",true)
			check(prop.get_node("LeafWest").disabled and prop.get_node("StandingLeaf").visible,
					"Opening a damaged gate must preserve its other leaf")
		prop.free()

	for flower: String in ["FlowerBorder","InsideFlowerCorner","OutsideFlowerCorner","RoundFlowerEnd"]:
		yard.set_meta("broken_placements", {})
		var path := "res://vegetation/flower_border/%s.tscn" % flower
		var bed := place(path)
		await drive(car,Vector2(-100,2),Vector2.RIGHT)
		var states: Dictionary = yard.get_meta("broken_placements")
		check(car.position.x > 80 and states.has(bed.name),flower+" must admit the car and keep the wheel marks")
		bed.free()
		bed = place(path)
		Impact.restore(bed,states)
		check(bed.get("pixels") != null and not bed.get("tracks").is_empty(), flower+" lost its wheel marks")
		bed.free()
	yard.free()
	print("District fitting impact failures: ",failures)
	quit(int(failures != 0))
