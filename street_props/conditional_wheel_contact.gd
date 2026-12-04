extends Node2D

const Breakage := preload("res://street_props/vehicle_breakage.gd")

var contacts := {}
var region: Rect2


func _ready() -> void:
	var kind: int = Breakage.Conditional.PROFILES[scene_file_path][0]
	match kind:
		Breakage.Conditional.BORDER:
			region = Rect2(-102,-25,204,50)
		Breakage.Conditional.SEEDLING:
			region = Rect2(-7,-7,14,14)
		Breakage.Conditional.BRANCH:
			region = Rect2(-20,-6,43,13)
	var area := Area2D.new()
	var foot := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = region.size
	foot.shape = shape
	foot.position = region.get_center()
	area.collision_layer = 0
	area.monitorable = false
	area.add_child(foot)
	area.body_entered.connect(_enter)
	area.body_exited.connect(_exit)
	add_child(area)
	set_physics_process(false)


func _enter(body: Node2D) -> void:
	if body is VehicleChassis:
		contacts[body] = PackedVector2Array()
		set_physics_process(true)


func _exit(body: Node2D) -> void:
	contacts.erase(body)
	set_physics_process(not contacts.is_empty())


func _physics_process(delta: float) -> void:
	for car: VehicleChassis in contacts:
		var wheels := car.wheel_contacts()
		var previous: PackedVector2Array = contacts[car]
		contacts[car] = wheels
		var speed := car.velocity.length()
		if speed < 1:
			continue
		for i in wheels.size():
			var end := to_local(wheels[i])
			var start := to_local(previous[i]) if previous.size()==4 else to_local(wheels[i]-car.velocity*delta)
			# A 3-pixel side board can fit between two consecutive wheel positions.
			var steps := clampi(ceili(start.distance_to(end)/2.0),1,32)
			for j in range(1,steps+1):
				var point := start.lerp(end,float(j)/steps)
				if region.has_point(point) and Breakage.Conditional.hit(self,car.velocity,speed,to_global(point)):
					Breakage.remember(self,get_meta(Breakage.Conditional.STATE))
