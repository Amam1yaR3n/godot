extends RefCounted

const PLAIN := preload("res://vehicles/body_paint.gdshader")
const ROLLING := preload("res://vehicles/painted_rolling.gdshader")
const WHEELS := preload("res://vehicles/rolling_tiles.gdshader")
const NAMES := ["炭黑", "珍珠白", "钛银", "珊瑚红", "海蓝", "松绿", "香槟金"]
const COLORS := [
	"292c30 373a3e 4a4d51 616569", "706e69 bcbab3 dbd9d1 f0eee5",
	"4a4e50 707679 94999a b3b6b3", "533e3b 865750 ae7064 c78c78",
	"384854 516879 7592a0 9fb5bd", "394d42 526c59 759275 9aaa8c",
	"635641 958366 bba786 d6c5a4",
]

# Each group describes the outline, shadow, midtone and highlight in the native art.
const INKS := {
	"armored_cruiser": "303b33 47574a 63745e 829079",
	"YardCompactSedan": "48564e 707e71 99a389 bcc3a3",
	"YardCoralSedan": "70564e 946f62 ad8270 d4ad8c",
	"batmobile_1989": "242934 272b34 373d49 4c5360 242934 303440 444a57 555d6b",
	"beach_atv": "b4634c b4634c d17b58 e6986e",
	"beach_cruiser": "42665c 56877e 84aea0 b1cabe",
	"box_ambulance": "777466 b9b8a7 dfdbca f0eada",
	"broadcast_van": "405f6d 4b7488 60869a 859fa7",
	"bucket_truck": "445e51 526e60 6a8877 8ca18d",
	"bumblebee": "805a32 ad742f df9d39 f4be59 805a32 b47a31 eaaa43 f7c666",
	"cabover_camper": "7a6c5e baa998 dfcfb8 eee2ca",
	"cargo_bicycle": "67433f 805652 a76b5e c98a74",
	"compact_sedan": "52636d 677e89 8b9ea7 acbabe",
	"cruiser_motorcycle": "30484e 36575c 4d7376 72928c",
	"delivery_scooter": "7f705a baa689 dbc4a1 f2dfba",
	"delivery_van": "76654f b6a284 dbc49d edd9b8",
	"dirt_bike": "38545c 416c73 5d8790 83a5a4",
	"dune_buggy": "936c3c b88240 dbac55 f1c26c",
	"electric_forklift": "8b5e39 af7445 d49450 e6ad65",
	"executive_sedan": "453f4c 524e5b 706673 8c818e",
	"family_minivan": "4b6460 5d8581 83a59b a9c2ac",
	"ferrari_f40": "783c3b 9b4240 cb5450 eb7063 783c3b a74743 d75c54 f1816e",
	"flatbed_tow": "775434 ae7841 d69b4f eabb6a",
	"fullsize_sedan": "694942 845755 a26961 bd8474",
	"golf_cart": "435644 526a52 69815e 8da379",
	"harbor_tug": "824e3e a25f48 c17c59 dd9870",
	"hell_cycle": "36373e 464951 66656a 918b87",
	"ice_cream_van": "978876 c6b5a0 e3d2b6 f2e4c9",
	"island_bus": "334c45 3c5c52 547468 709078",
	"island_fire_engine": "663f39 92564c b66856 cf8068",
	"island_taxi": "775736 ad783e dba653 f3c76e",
	"lamborghini_countach": "696a6b a4a09c d4cfc4 efe9d9 696a6b 8d8c8c bcb9b3 d9d5cb",
	"lifeguard_pickup": "927746 ba9658 dbb66e ebcd91",
	"lowrider": "603d40 744449 994f54 b7686b",
	"luxury_suv": "32483e 3e594e 58745d 799474",
	"marina_cart": "465f59 688e87 86aaa0 aac6b7",
	"market_cargo_bicycle": "67433f 805652 a76b5e c98a74",
	"mercedes_300_sl": "666566 89898a bab7ae d9d3c5 666566 95938f c5c0b4 e5dfd2",
	"mercedes_g63_6x6": "6d5747 916c4e bd9668 dfbc88 43494b 595859 767472 97958b",
	"midengine_supercar": "784936 a95832 d57b3e f5ab61 784936 8e4a31 b76036 dc8546 784936 b9693c e4924e ffc47b",
	"muscle_coupe": "354555 404e67 586b86 788aa0",
	"nursery_tractor": "5d6a51 78876a 96a37e b3be97",
	"optimus_prime": "793c3c 9b3e40 c34e49 e27160",
	"pedicab": "424f42 50644e 708161 8fa183",
	"pickup": "538078 538078 73998b 97b5a0",
	"porsche_911_turbo": "51575b 767b80 a1a4a4 c1c2bd 51575b 626972 8e959a b2b7b7",
	"postal_step_van": "8e806b bba98d d9c6a5 eddec0",
	"reefer_truck": "52665f 658f92 8bb1ac b0cdc3",
	"refuse_truck": "49523d 616c50 83906a a4ad83",
	"retro_microcar": "835f40 bd8953 e0ad68 f1c681",
	"roadster": "814e4a aa5e58 cd7969 e89780",
	"rolls_royce_phantom": "27292e 303136 44464a 585b60",
	"sheriff_cruiser": "191b20 24262a 34373b 484b50",
	"short_jeep": "724b41 945a4e b97460 d79076",
	"sidecar_motorcycle": "35493e 40584c 58715c 78917a",
	"sport_motorcycle": "354e58 385a6c 547f90 7d9eaa",
	"station_wagon": "5b624e 83866a a3a88b c2c5a3",
	"street_sweeper": "897d68 b8ab91 d6c7ab ede0c3",
	"stretch_limo": "776a5a b4a18b d3c1aa ebdac1",
	"surf_van": "48695f 608a80 83a99a a5c5ae",
	"tipper_truck": "40596d 526c85 6f8ea5 93adc0",
	"wooden_trolley": "365448 42695a 5e8170 819e88",
}


static func colors_from_hex(values: String) -> PackedColorArray:
	var colors := PackedColorArray()
	for value in values.split(" "):
		colors.append(Color(value))
	return colors


static func body_key(vehicle: VehicleChassis) -> String:
	var path := vehicle.sprite.texture.resource_path
	if path.get_base_dir().ends_with("/yard_life"):
		return path.get_file().get_basename()
	return path.get_base_dir().get_file()


static func apply(vehicle: VehicleChassis, color: int) -> void:
	var inks := colors_from_hex(INKS[body_key(vehicle)])
	var count := inks.size()
	inks.resize(12)
	var paint := colors_from_hex(COLORS[color])
	var body := vehicle.sprite
	var previous := body.material as ShaderMaterial
	var material := ShaderMaterial.new()
	var tiled := previous and previous.shader in [WHEELS, ROLLING]
	material.shader = ROLLING if tiled else PLAIN
	if tiled:
		for key in [&"wheel_map", &"wheel_tiles"]:
			material.set_shader_parameter(key, previous.get_shader_parameter(key))
	material.set_shader_parameter("source_inks", inks)
	material.set_shader_parameter("ink_count", count)
	material.set_shader_parameter("finish", paint)
	body.material = material
	# Only these rider covers include painted metal in front of the driver.
	if body_key(vehicle) in ["postal_step_van", "nursery_tractor", "roadster"]:
		vehicle.driver_view.set_body_paint(material)
	vehicle.set_meta(&"paint_color", color)
