extends SceneTree

const Breakage := preload("res://street_props/vehicle_breakage.gd")
const Loose := preload("res://street_props/loose_prop_impact.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const BOUNDS := Rect2(-2000,-2000,4000,4000)
var block := Node2D.new()
var car: VehicleChassis
var failures := 0


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, detail: String) -> void:
	if not ok:
		failures += 1
		push_error(detail)


func place(path: String, label := "Prop", at := Vector2.ZERO) -> Node2D:
	var prop: Node2D = load(path).instantiate()
	prop.name = label
	prop.position = at
	prop.set_meta(&"placement_order",0)
	block.add_child(prop)
	return prop


func drive(start: Vector2, direction: Vector2, speed := 210.0, ticks := 76) -> void:
	car.position = start
	car.heading = 6 if direction == Vector2.UP else 0
	for i in ticks:
		await physics_frame
		car.velocity = direction * speed
		car.drive(direction,BOUNDS,1.0/60.0,true)


func run() -> void:
	root.add_child(block)
	car = Sedan.instantiate()
	block.add_child(car)
	for path: String in Loose.PROFILES:
		block.set_meta(&"broken_placements",{})
		var prop := place(path) as StaticBody2D
		if "fabric" in prop:
			prop.fabric = 1
			prop.facing = 3
		if path == Loose.NET_SCENE:
			await drive(Vector2(-69,90),Vector2.UP)
		elif prop.has_node("Support"):
			await drive(prop.get_node("Support").position+Vector2(-120,0),Vector2.RIGHT)
		else:
			await drive(Vector2(-120,0),Vector2.RIGHT)
		var saved: Dictionary = block.get_meta(&"broken_placements")
		var state: Dictionary = prop.get_meta(Loose.STATE,{})
		check(state.get("stage",-1) == 5 and saved.has(prop.name),path + " missed the heavy impact")
		if prop.has_node("ImpactPose"):
			var pose: Sprite2D = prop.get_node("ImpactPose")
			check(pose.frame_coords.x == 5 and pose.texture != null,path + " missing resting frame")
			if "fabric" in prop:
				check(pose.frame_coords.y >= 14, "Beach parasol lost its facing or canopy colour")
		if Loose.PROFILES[path][0] == Loose.PLANTER:
			check(car.position.x < 0 and prop.collision_layer != 0,path + " lost its solid foot")
		prop.free()
		prop = place(path)
		if "fabric" in prop:
			prop.fabric = 1
			prop.facing = 3
		Breakage.restore(prop,saved)
		check(prop.get_meta(Loose.STATE,{}) == state and prop.has_node("ImpactPose"),path + " state failed to restore")
		if path == Loose.NET_SCENE:
			check(prop.get_node("StandingPost").position.x > 60,"The other net post disappeared")
			await drive(Vector2(69,85),Vector2.UP)
			check(prop.collision_layer == 0 and prop.get_meta(Loose.STATE).parts == 3,"The second net post cannot fall")
		if Loose.PROFILES[path][0] == Loose.PLANTER:
			await drive(Vector2(10,70),Vector2.UP)
			check(prop.collision_layer != 0 and prop.get_meta(Loose.STATE).parts == 3,"Opposite boards should spill independently")
		prop.free()
	for name_ in ["CabbagePicked","CabbageRow"]:
		block.set_meta(&"broken_placements",{})
		var path := "res://street_props/community_life/%s.tscn" % name_
		var row := place(path)
		await drive(Vector2(-28,80),Vector2.UP)
		var art: Sprite2D = row.get_node("Art")
		var pixels: Image = art.texture.get_image()
		var untouched: Image = load("res://street_props/community_life/%s.png" % name_).get_image()
		check(not pixels.get_region(Rect2i(0,0,42,24)).get_data() == untouched.get_region(Rect2i(0,0,42,24)).get_data(),name_+" missing tyre contact")
		check(pixels.get_region(Rect2i(47,0,31,24)).get_data() == untouched.get_region(Rect2i(47,0,31,24)).get_data(),name_+" lost untouched heads")
		var saved: Dictionary = block.get_meta(&"broken_placements")
		row.free()
		row = place(path)
		Breakage.restore(row,saved)
		check(row.get_node("Art").texture.get_image().get_data() == pixels.get_data(),name_ + " lost its crop state")
		row.free()
	var dolly := place("res://street_props/service/HandTruck.tscn")
	await drive(Vector2(-49,0),Vector2.RIGHT,32,44)
	check(dolly.position.x > 0 and dolly.collision_layer != 0 and dolly.get_meta(Loose.STATE,{}).get("stage",-1)==0,
			"A light push should roll the hand truck with its collider")
	dolly.free()
	var distances: Array[float] = []
	for path: String in ["res://street_props/commercial/EmptyStockCage.tscn","res://street_props/commercial/LoadedStockCage.tscn"]:
		var cage := place(path)
		await drive(Vector2(-51,0),Vector2.RIGHT,22,54)
		distances.append(cage.position.x)
		cage.free()
	check(distances[0] > 2 and distances[1] < distances[0],"Empty stock cages should roll more readily")
	var sign_ := place("res://street_props/nightlife/ChalkMenu.tscn")
	await drive(Vector2(-52,0),Vector2.RIGHT,36,32)
	check(sign_.get_meta(Loose.STATE,{}).get("stage",0)==2 and sign_.collision_layer != 0,"First tap should fold the sign")
	await drive(Vector2(-62,0),Vector2.RIGHT,60,60)
	check(sign_.collision_layer == 0,"Second pass should break the folded sign")
	sign_.free()
	var bench := place(Loose.BENCH)
	var flat := place(Loose.TRAY,"Tray",Vector2(3,2))
	flat.on_bench = true
	await drive(Vector2(-90,0),Vector2.RIGHT,68,110)
	check(flat.has_node("ImpactPose") and bench.collision_layer != 0,"The mounted seedlings must spill when the bench is struck")
	bench.free()
	flat.free()
	var post := place("res://street_props/commercial/QueuePost.tscn","Post")
	var belt := place(Loose.QUEUE_BELT,"Attached",Vector2(16,0))
	var other := place(Loose.QUEUE_BELT,"Other",Vector2(16,24))
	await drive(Vector2(-80,0),Vector2.RIGHT,180,32)
	check(post.collision_layer==0 and belt.collision_layer==0 and other.collision_layer!=0,"Queue impact affected the wrong belt")
	block.free()
	print("Priority prop impact failures: ",failures)
	quit(int(failures != 0))
