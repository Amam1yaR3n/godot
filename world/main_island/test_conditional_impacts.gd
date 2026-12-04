extends SceneTree

const Breakage := preload("res://street_props/vehicle_breakage.gd")
const Damage := Breakage.Conditional
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const DOC := "res://street_props/可撞坏资产清单.md"
const MAST := "res://street_props/traffic/MastArmSignal.tscn"
const CONTROLLER := "res://street_props/commercial/PedestrianSignal.tscn"
const LIMITS := Rect2(-800,-800,1600,1600)
var block := Node2D.new()
var car: VehicleChassis
var failures := 0


func _initialize() -> void:
	call_deferred("exercise")


func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)


func listed() -> PackedStringArray:
	var result := PackedStringArray()
	var section := FileAccess.get_file_as_string(DOC).split("（30 个资源）")[1].split("## ")[0]
	var pattern := RegEx.create_from_string("\\]\\(([^)]+\\.tscn)\\) ×")
	for entry in pattern.search_all(section):
		result.append(DOC.get_base_dir().path_join(entry.get_string(1)).simplify_path())
	return result


func install(path: String, walk := false) -> Node2D:
	var is_face: bool = Damage.PROFILES[path][0]==Damage.DISPLAY
	var prop: Node2D = load(MAST if is_face else path).instantiate()
	if "facing" in prop:
		prop.facing = 2
	if is_face:
		var display: Node2D = load(CONTROLLER).instantiate()
		display.walk = walk
		display.cycle = false
		prop.add_child(display)
	prop.name = "Fixture"
	prop.set_meta(&"placement_order",0)
	block.add_child(prop)
	return prop


func drive(target: Vector2, speed := 212.0, direction := Vector2.UP) -> void:
	car.position = target-direction*65
	car.heading = 0 if direction==Vector2.RIGHT else 6
	for i in ceili(110.0/speed*60)+3:
		await physics_frame
		car.velocity = direction*speed
		car.drive(direction,LIMITS,1.0/60.0,true)
	car.velocity = Vector2.ZERO


func exercise() -> void:
	root.add_child(block)
	car = Sedan.instantiate()
	block.add_child(car)
	var paths := listed()
	check(paths.size()==30 and Damage.PROFILES.size()==30,"Conditional list count")
	for path in paths:
		block.set_meta(&"broken_placements",{})
		var walk := path.ends_with("/WalkSignal.tscn")
		var prop := install(path,walk)
		var kind: int = Damage.PROFILES[path][0]
		var target := Vector2.ZERO
		if kind==Damage.BORDER:
			target.x = -68
		if kind==Damage.SEEDLING:
			target.x = 10  # Align a tyre with the stem, not the chassis centreline.
		if kind==Damage.ENCLOSURE:
			await drive(Vector2.ZERO,212,Vector2.RIGHT)
		else:
			await drive(target)
		var saved: Dictionary = block.get_meta(&"broken_placements")
		check(saved.has(prop.name),path+" failed vehicle contact")
		if saved.is_empty():
			prop.free()
			continue
		var damage: Dictionary = prop.get_meta(Damage.STATE)
		if kind==Damage.DISPLAY:
			var controller := prop.get_node("PedestrianSignal")
			var face := controller.get_node("Walk" if walk else "Stop")
			check(not controller.operational and not controller.is_processing() and face.has_node("DamagedBody"),path+" lost mounted display")
			controller.walk = not walk
			check(controller.walk==walk,path+" changed phase while broken")
		else:
			check(prop.has_node("DamagedBody"),path+" did not change the original fitting")
		if prop is StaticBody2D:
			check(prop.collision_layer!=0 and (car.position.x<0 if kind==Damage.ENCLOSURE else car.position.y>=-8),path+" lost fixed footing")
		if kind==Damage.WATER:
			check(prop.has_node("WaterJet"),path+" missing water discharge")
		if prop.has_node("Lamp"):
			check(not prop.get_node("Lamp").enabled and not prop.get_node("Glow").visible,path+" screen still lit")
		if path.ends_with("/BocceLane.tscn"):
			check(damage.size()<5 and not damage.has(3),path+" unrelated boundary boards broke")
		if kind==Damage.ENCLOSURE:
			check(prop.get_node("WestWall").disabled and not prop.get_node("EastWall").disabled and not prop.get_node("BinBody").disabled,"Wrong enclosure face or bin removed")
		if kind==Damage.DOOR:
			check(damage.size()==1,path+" damaged unrelated doors")
		var expected_pixels: PackedByteArray = prop.get_node("DamagedBody").texture.get_image().get_data()
		prop.free()
		prop=install(path,not walk)
		Breakage.restore(prop,saved)
		check(prop.get_meta(Damage.STATE,{})==damage,path+" failed restore")
		check(expected_pixels==prop.get_node("DamagedBody").texture.get_image().get_data(),path+" missing restored pixels")
		if kind==Damage.DISPLAY:
			check(prop.get_node("PedestrianSignal").walk==walk,path+" lost damaged display phase")
		prop.free()
	await limits()
	await shoreline()
	block.free()
	print("Conditional impact resources: ",paths.size(),", failures: ",failures)
	quit(int(failures!=0))


func limits() -> void:
	var pole := install(MAST)
	await drive(Vector2.ZERO,42)
	check(not pole.has_meta(Damage.STATE),"Low-speed contact bent a signal mast")
	pole.facing=0
	await drive(Vector2(102,0))
	check(not pole.has_meta(Damage.STATE),"Overhead signal stopped a passing car")
	pole.free()
	var tennis := install("res://street_props/community_life/ParkTableTennis.tscn")
	await drive(Vector2(-31,0))
	check(not tennis.has_meta(Damage.STATE),"Hitting a table corner tore out the centre net")
	tennis.free()
	var water := install("res://street_props/traffic/Hydrant.tscn")
	await drive(Vector2.ZERO)
	var expired: Dictionary = block.get_meta(&"broken_placements").duplicate(true)
	expired[water.name][NodePath(".")][0].water_until = Time.get_ticks_msec()-1
	water.free()
	water=install("res://street_props/traffic/Hydrant.tscn")
	Breakage.restore(water,expired)
	check(not water.has_node("WaterJet"),"An expired leak restarted after reload")
	water.free()


func shoreline() -> void:
	# A shore section separates two otherwise identical swept vehicle contacts.
	var city := Node2D.new()
	city.name = "City"
	block.add_child(city)
	var coast := StaticBody2D.new()
	coast.name = "Waterline"
	coast.collision_layer = 0
	city.add_child(coast)
	var shape := CollisionPolygon2D.new()
	shape.polygon = PackedVector2Array([Vector2(-500,-500),Vector2(0,-500),Vector2(0,500),Vector2(-500,500)])
	coast.add_child(shape)
	current_scene = block
	for path in ["res://vegetation/red_mangrove/MangroveSeedling.tscn","res://street_props/tidal_details/PelicanPerch.tscn"]:
		var prop := install(path)
		prop.position.x=60
		await drive(prop.position+Vector2(10 if prop.has_node("Tree") else 0,0))
		check(not prop.has_meta(Damage.STATE),path+" triggered outside the shore")
		prop.position.x=-60
		await drive(prop.position+Vector2(10 if prop.has_node("Tree") else 0,0))
		check(prop.has_meta(Damage.STATE),path+" missed reachable placement")
		prop.free()
	current_scene = null
	city.free()
