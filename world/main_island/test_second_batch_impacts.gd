extends SceneTree

const Breakage := preload("res://street_props/vehicle_breakage.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const DOC := "res://street_props/可撞坏资产清单.md"
const BOUNDS := Rect2(-2000,-2000,4000,4000)
var block := Node2D.new()
var failures := 0
var car: VehicleChassis


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, detail: String) -> void:
	if not ok:
		failures += 1
		push_error(detail)


func scenarios() -> PackedStringArray:
	var paths := PackedStringArray()
	var list := FileAccess.get_file_as_string(DOC).split("（73 个资源）")[1].split("## ")[0]
	var pattern := RegEx.create_from_string("\\]\\(([^)]+\\.tscn)\\) ×")
	for match_ in pattern.search_all(list):
		paths.append(DOC.get_base_dir().path_join(match_.get_string(1)).simplify_path())
	return paths


func place(path: String) -> Node2D:
	var prop: Node2D = load(path).instantiate()
	prop.name = "Subject"
	prop.set_meta(&"placement_order",0)
	if "run_modules" in prop:
		prop.run_modules = 5
	if "length_variant" in prop:
		prop.length_variant = 1
	block.add_child(prop)
	return prop


func aim(prop: Node2D) -> Vector2:
	if "run_modules" in prop:
		return Vector2(64,0)
	if "length_variant" in prop:
		return Vector2(32,0)
	if prop.has_node("Hinge"):
		return Vector2(25,0)
	if prop.has_node("Slices"):
		return Vector2(-12,0)
	if prop.has_node("Support"):
		return prop.get_node("Support").position
	if prop.scene_file_path.ends_with("/DoubleSwing.tscn"):
		return prop.get_node("Foot4").position
	if prop.scene_file_path.ends_with("/YardSlide.tscn"):
		return prop.get_node("Foot2").position
	if prop.has_node("Foot0"):
		return prop.get_node("Foot0").position
	return Vector2(-4,0)


func drive(target: Vector2, direction := Vector2.UP, speed := 218.0) -> void:
	car.position = target-direction*69
	car.heading = 6 if direction == Vector2.UP else 0
	for i in (85 if speed < 100 else 45):
		await physics_frame
		car.velocity = direction*speed
		car.drive(direction,BOUNDS,1.0/60.0,true)


func run() -> void:
	root.add_child(block)
	car = Sedan.instantiate()
	block.add_child(car)
	var resources := scenarios()
	check(resources.size()==73,"Second batch count changed")
	for path in resources:
		block.set_meta(&"broken_placements",{})
		var prop := place(path)
		check(Breakage.reacts_to(prop),path+" missing registration")
		await drive(aim(prop))
		var saved: Dictionary = block.get_meta(&"broken_placements")
		if saved.is_empty():
			await drive(aim(prop),Vector2.RIGHT)
		check(saved.has(prop.name),path+" missed real vehicle contact")
		if saved.is_empty():
			prop.free()
			continue
		var state = saved[prop.name][NodePath(".")]
		prop.free()
		prop = place(path)
		Breakage.restore(prop,saved)
		if Breakage.Structural.PROFILES.has(path) or Breakage.Tether.SPEED.has(path):
			check(prop.get_meta(&"structural_damage",{})==state,path+" failed to restore")
		elif Breakage.WoodFence.SPEED.has(path):
			check(prop.get_meta(&"broken_panels",{})==state,path+" failed to restore")
			check(prop.get_node("ModuleFoot2").disabled and not prop.get_node("ModuleFoot0").disabled,path+" damaged another bay")
		elif Breakage.Loose.PROFILES.has(path):
			check(prop.get_meta(Breakage.Loose.STATE,{})==state and prop.get_node("ImpactPose").frame_coords.x==5,path+" lost its resting pose")
		else:
			check(prop.has_node("BrokenTop") and prop.collision_layer==0,path+" lost its broken top")
		if path.ends_with("CycleDock.tscn") or path.ends_with("DockWithBike.tscn"):
			check(not prop.is_in_group(&"available_cycle_docks") and not prop.is_in_group(&"occupied_cycle_docks"),"Broken cycle dock is still usable")
		if prop.has_node("Hinge"):
			prop.open = false
			check(prop.open and prop.get_node("Leaf").disabled and not prop.get_node("Hinge").disabled,"Gate hinge or latch state")
		if prop.has_node("FallingPosts") and prop.has_node("Lamp"):
			check(not prop.get_node("Glow").visible and not prop.get_node("Lamp").is_in_group(&"street_beacons"),"Festoon still lit")
		if prop.has_node("Socket"):
			prop.installed = true
			check(prop.get_node("Socket").visible and not prop.installed,"Displaced post must expose socket")
		if prop.scene_file_path.ends_with("/DoubleSwing.tscn"):
			check(prop.get_node("Foot4").disabled and not prop.get_node("Foot5").disabled,"Swing lost adjacent seat")
		prop.free()
	await exercise_second_contacts()
	block.free()
	print("Second batch: ",resources.size()," vehicle scenarios, ",failures," failures")
	quit(int(failures!=0))


func exercise_second_contacts() -> void:
	var quay := "res://street_props/boundaries/QuayRopePanel.tscn"
	var first := place(quay)
	var next := place(quay)
	first.run_modules = 1
	next.run_modules = 1
	next.position.x = 32
	await drive(Vector2.ZERO)
	var peer: Dictionary = next.get_meta(&"structural_damage",{})
	check(peer.size()==1 and not peer.has(0),"Shared rope join did not drop independently of the next post")
	first.free()
	next.free()
	var worktop := place("res://street_props/yard_life/RepairWorkbench.tscn")
	await drive(Vector2.ZERO,Vector2.UP,73)
	check(worktop.get_meta(Breakage.Loose.STATE,{}).get("stage",0)==2 and worktop.collision_layer!=0,"Light blow should spill tools while the bench stands")
	await drive(Vector2.ZERO)
	check(worktop.collision_layer==0,"Hard blow should collapse the damaged bench")
	worktop.free()
	var festoon := place("res://street_props/commercial/LongFestoon.tscn")
	await drive(Vector2(65,0))
	check(not festoon.has_meta(&"structural_damage"),"Driving underneath the wire should leave it lit")
	festoon.free()
