extends RefCounted

const VehicleCondition := preload("res://vehicles/damage/vehicle_condition.gd")
const BodyPaint := preload("res://vehicles/body_paint.gd")
const PAINT := preload("res://vehicles/traffic_paint.gdshader")
# Skip charcoal (the first neutral paint) on models with a fixed light roof.
const LIGHT_ROOF_FIRST_NEUTRAL := 1
# Scene, weight, optional bodywork inks, and optional first neutral paint index.
# Windows, wheels, wood trim, lamps and service markings retain their own inks.
const MODELS := [
	[preload("res://vehicles/compact_sedan/CompactSedan.tscn"), 10, BodyPaint.INKS["compact_sedan"]],
	[preload("res://vehicles/optimus_prime/OptimusPrime.tscn"), 1],
	[preload("res://vehicles/bumblebee/Bumblebee.tscn"), 1],
	[preload("res://vehicles/hell_cycle/HellCycle.tscn"), 1],
	[preload("res://vehicles/batmobile_1989/Batmobile1989.tscn"), 1],
	# These have dedicated parking placements. They may also appear in moving traffic.
	[preload("res://vehicles/optimus_prime/OptimusConvoy.tscn"), 0],
	[preload("res://vehicles/red_hare/RedHare.tscn"), 0],
	[preload("res://vehicles/chocobo/Chocobo.tscn"), 0],
	[preload("res://vehicles/flying_nimbus/FlyingNimbus.tscn"), 0],
	[preload("res://vehicles/magic_carpet/MagicCarpet.tscn"), 0],
	[preload("res://vehicles/witch_broom/WitchBroom.tscn"), 0],
	[preload("res://vehicles/rolls_royce_phantom/RollsRoycePhantom.tscn"), 1],
	[preload("res://vehicles/porsche_911_turbo/Porsche911Turbo.tscn"), 1],
	[preload("res://vehicles/lamborghini_countach/LamborghiniCountach.tscn"), 1],
	[preload("res://vehicles/ferrari_f40/FerrariF40.tscn"), 1],
	[preload("res://vehicles/mercedes_300_sl/Mercedes300SL.tscn"), 1],
	[preload("res://vehicles/mercedes_g63_6x6/MercedesG636x6.tscn"), 1],
	[preload("res://vehicles/fullsize_sedan/FullsizeSedan.tscn"), 12, BodyPaint.INKS["fullsize_sedan"], LIGHT_ROOF_FIRST_NEUTRAL],
	[preload("res://vehicles/station_wagon/StationWagon.tscn"), 12, BodyPaint.INKS["station_wagon"]],
	[preload("res://vehicles/family_minivan/FamilyMinivan.tscn"), 12, BodyPaint.INKS["family_minivan"]],
	[preload("res://vehicles/retro_microcar/RetroMicrocar.tscn"), 9, BodyPaint.INKS["retro_microcar"], LIGHT_ROOF_FIRST_NEUTRAL],
	[preload("res://vehicles/surf_van/SurfVan.tscn"), 5, BodyPaint.INKS["surf_van"], LIGHT_ROOF_FIRST_NEUTRAL],
	[preload("res://vehicles/muscle_coupe/MuscleCoupe.tscn"), 5, BodyPaint.INKS["muscle_coupe"]],
	[preload("res://vehicles/delivery_van/DeliveryVan.tscn"), 3, BodyPaint.INKS["delivery_van"]],
	[preload("res://vehicles/island_taxi/IslandTaxi.tscn"), 2, BodyPaint.INKS["island_taxi"]],
	[preload("res://vehicles/executive_sedan/ExecutiveSedan.tscn"), 1, BodyPaint.INKS["executive_sedan"]],
	[preload("res://vehicles/luxury_suv/LuxurySUV.tscn"), 1, BodyPaint.INKS["luxury_suv"]],
	[preload("res://vehicles/sheriff_cruiser/SheriffCruiser.tscn"), 1],
	[preload("res://vehicles/box_ambulance/BoxAmbulance.tscn"), 1, BodyPaint.INKS["box_ambulance"]],
	[preload("res://vehicles/sport_motorcycle/SportMotorcycle.tscn"), 10],
	[preload("res://vehicles/cruiser_motorcycle/CruiserMotorcycle.tscn"), 6],
	[preload("res://vehicles/beach_cruiser/BeachCruiser.tscn"), 10],
	[preload("res://vehicles/cargo_bicycle/CargoBicycle.tscn"), 6],
]
const SPECIAL_TRAFFIC_WEIGHT := 0.05
static var _traffic_weights := _weights(false)
static var _parking_weights := _weights(true)


static func _weights(parked: bool) -> PackedFloat32Array:
	var weights := PackedFloat32Array()
	for model: Array in MODELS:
		var special := not parked and VehicleCondition.is_special(model[0].resource_path)
		weights.append(SPECIAL_TRAFFIC_WEIGHT if special else model[1])
	return weights


static func create_car(rng: RandomNumberGenerator, parked := false) -> CharacterBody2D:
	var weights := _parking_weights if parked else _traffic_weights
	var model: Array = MODELS[rng.rand_weighted(weights)]
	var car: CharacterBody2D = model[0].instantiate()
	if model.size() == 2:
		return car
	var first_neutral: int = model[3] if model.size() > 3 else 0
	var color := rng.randi_range(first_neutral, 2) if rng.randf() < 0.80 else rng.randi_range(3, BodyPaint.COLORS.size() - 1)
	var material := ShaderMaterial.new()
	material.shader = PAINT
	material.set_shader_parameter("original", BodyPaint.colors_from_hex(model[2]))
	material.set_shader_parameter("paint", BodyPaint.colors_from_hex(BodyPaint.COLORS[color]))
	car.get_node("Sprite").material = material
	car.set_meta(&"paint_color", color)
	return car
