extends Area2D

const Breakage := preload("res://street_props/vehicle_breakage.gd")

func _ready() -> void:
	set_physics_process(false)
	body_entered.connect(func(body: Node2D):
		if body is VehicleChassis:
			set_physics_process(true))


func _physics_process(_delta: float) -> void:
	var vehicles := false
	for car in get_overlapping_bodies():
		if car is VehicleChassis:
			vehicles = true
			var speed: float = car.velocity.length()
			if speed > 0 and Breakage.Structural.hit(self,car.velocity,speed,car.global_position,null) >= 0:
				Breakage.remember(self,get_meta(&"structural_damage"))
	if not vehicles or get_meta(&"structural_damage",{}).size()==2:
		set_physics_process(false)
