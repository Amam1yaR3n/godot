extends RefCounted

const PAINT := preload("res://vehicles/traffic_paint.gdshader")
# Skip charcoal (the first neutral paint) on models with a fixed light roof.
const LIGHT_ROOF_FIRST_NEUTRAL := 1
# Scene, weight, optional bodywork inks, and optional first neutral paint index.
# Windows, wheels, wood trim, lamps and service markings retain their own inks.
const MODELS := [
	[preload("res://vehicles/compact_sedan/CompactSedan.tscn"), 20, "52636d 677e89 8b9ea7 acbabe"],
	[preload("res://vehicles/fullsize_sedan/FullsizeSedan.tscn"), 12, "694942 845755 a26961 bd8474", LIGHT_ROOF_FIRST_NEUTRAL],
	[preload("res://vehicles/station_wagon/StationWagon.tscn"), 12, "5b624e 83866a a3a88b c2c5a3"],
	[preload("res://vehicles/family_minivan/FamilyMinivan.tscn"), 12, "4b6460 5d8581 83a59b a9c2ac"],
	[preload("res://vehicles/retro_microcar/RetroMicrocar.tscn"), 9, "835f40 bd8953 e0ad68 f1c681", LIGHT_ROOF_FIRST_NEUTRAL],
	[preload("res://vehicles/surf_van/SurfVan.tscn"), 5, "48695f 608a80 83a99a a5c5ae", LIGHT_ROOF_FIRST_NEUTRAL],
	[preload("res://vehicles/muscle_coupe/MuscleCoupe.tscn"), 5, "354555 404e67 586b86 788aa0"],
	[preload("res://vehicles/delivery_van/DeliveryVan.tscn"), 3, "76654f b6a284 dbc49d edd9b8"],
	[preload("res://vehicles/island_taxi/IslandTaxi.tscn"), 2, "775736 ad783e dba653 f3c76e"],
	[preload("res://vehicles/executive_sedan/ExecutiveSedan.tscn"), 1, "453f4c 524e5b 706673 8c818e"],
	[preload("res://vehicles/luxury_suv/LuxurySUV.tscn"), 1, "32483e 3e594e 58745d 799474"],
	[preload("res://vehicles/sheriff_cruiser/SheriffCruiser.tscn"), 1],
	[preload("res://vehicles/box_ambulance/BoxAmbulance.tscn"), 1, "777466 b9b8a7 dfdbca f0eada"],
	[preload("res://vehicles/sport_motorcycle/SportMotorcycle.tscn"), 10],
	[preload("res://vehicles/cruiser_motorcycle/CruiserMotorcycle.tscn"), 6],
	[preload("res://vehicles/beach_cruiser/BeachCruiser.tscn"), 10],
	[preload("res://vehicles/cargo_bicycle/CargoBicycle.tscn"), 6],
]
const COLORS := [
	"292c30 373a3e 4a4d51 616569", "706e69 bcbab3 dbd9d1 f0eee5",
	"4a4e50 707679 94999a b3b6b3", "533e3b 865750 ae7064 c78c78",
	"384854 516879 7592a0 9fb5bd", "394d42 526c59 759275 9aaa8c",
	"635641 958366 bba786 d6c5a4",
]

static func _inks(values: String) -> PackedColorArray:
	var inks := PackedColorArray()
	for value in values.split(" "):
		inks.append(Color(value))
	return inks


static func create_car(rng: RandomNumberGenerator) -> CharacterBody2D:
	var weights := PackedFloat32Array()
	for model: Array in MODELS:
		weights.append(model[1])
	var model: Array = MODELS[rng.rand_weighted(weights)]
	var car: CharacterBody2D = model[0].instantiate()
	if model.size() == 2:
		return car
	var first_neutral: int = model[3] if model.size() > 3 else 0
	var color := rng.randi_range(first_neutral, 2) if rng.randf() < 0.80 else rng.randi_range(3, COLORS.size() - 1)
	var material := ShaderMaterial.new()
	material.shader = PAINT
	material.set_shader_parameter("original", _inks(model[2]))
	material.set_shader_parameter("paint", _inks(COLORS[color]))
	car.get_node("Sprite").material = material
	return car
