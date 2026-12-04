extends SceneTree
## Rebuild after moving fittings or changing ceiling lamps: godot --headless --script res://shadows/bake_shop_shadows.gd

# Native floor pixels inside the skirting and the cutaway front wall.
const FLOORS := {
	"community_clinic/east/CivicEast": [Vector2(22, 82), Vector2(375, 82), Vector2(375, 174), Vector2(306, 174), Vector2(306, 235), Vector2(22, 235)],
	"bayview_hospital/interior/HospitalPharmacy": [Vector2(39, 80), Vector2(359, 80), Vector2(389, 108), Vector2(389, 186), Vector2(347, 231), Vector2(50, 231), Vector2(11, 188), Vector2(11, 109)],
	"palm_rx/beach/BeachPalmRx": [Vector2(32, 83), Vector2(354, 83), Vector2(379, 110), Vector2(379, 182), Vector2(326, 233), Vector2(79, 233), Vector2(20, 182), Vector2(20, 106)],
	"community_clinic/west/CivicWest": [Vector2(25, 80), Vector2(372, 80), Vector2(372, 175), Vector2(242, 175), Vector2(242, 239), Vector2(146, 239), Vector2(146, 175), Vector2(25, 175)],
	"walkup_coffee/interior/esplanade/PromenadeCopper": [Vector2(39,105), Vector2(361,105), Vector2(361,208), Vector2(39,208)],
	"gull_burger/interior/windward/WindwardGull": [Vector2(25,70), Vector2(374,70), Vector2(374,217), Vector2(25,217)],
	"produce_market/interior/citrus_road/CitrusRoadGrove": [Vector2(25,68), Vector2(374,68), Vector2(374,219), Vector2(152,219), Vector2(152,224), Vector2(25,224)],
	"produce_market/interior/wholesale/WholesaleGrove": [Vector2(25,68), Vector2(374,68), Vector2(374,219), Vector2(152,219), Vector2(152,224), Vector2(25,224)],
	"walkup_coffee/interior/garden/GardenCopper": [Vector2(39,105), Vector2(361,105), Vector2(361,208), Vector2(39,208)],
	"palm_press/interior/dunes/DunePalm": [Vector2(17,112), Vector2(68,66), Vector2(329,66), Vector2(382,112), Vector2(382,230), Vector2(17,230)],
	"sloop_tavern/interior/inlet/InletSloop": [Vector2(20,84), Vector2(285,84), Vector2(330,99), Vector2(373,129), Vector2(358,158), Vector2(331,190), Vector2(302,215), Vector2(278,225), Vector2(20,225)],
	"marlin_liquors/interior/market/MarketMarlin": [Vector2(19,85), Vector2(382,85), Vector2(382,224), Vector2(19,224)],
	"cuban_bakery/interior/exchange/ExchangeBakery": [Vector2(26,63), Vector2(287,63), Vector2(371,91), Vector2(371,174), Vector2(293,238), Vector2(26,238)],
	"diner/interior/market/MarketDiner": [Vector2(17,78), Vector2(24,69), Vector2(311,69), Vector2(340,78), Vector2(368,101), Vector2(380,125), Vector2(380,175), Vector2(367,196), Vector2(342,213), Vector2(312,223), Vector2(17,223)],
	"tide_terrace/interior/esplanade/EsplanadeTerrace": [Vector2(17,77), Vector2(382,77), Vector2(382,149), Vector2(306,225), Vector2(17,225)],
	"gull_burger/interior/highway/HighwayGull": [Vector2(25,70), Vector2(374,70), Vector2(374,217), Vector2(25,217)],
	"red_roost/interior/boardwalk/BoardwalkRoost": [Vector2(24,65), Vector2(375,65), Vector2(375,217), Vector2(98,217), Vector2(98,224), Vector2(24,224)],
	"red_roost/interior/college/CollegeRoost": [Vector2(20,64), Vector2(379,64), Vector2(379,178), Vector2(263,178), Vector2(263,232), Vector2(136,232), Vector2(136,178), Vector2(20,178)],
	"bay_pantry/interior/south_bank/SouthBankPantry": [Vector2(43,72), Vector2(356,72), Vector2(356,224), Vector2(43,224)],
	"corner_mart/interior/exchange/ExchangeMart": [Vector2(8,60), Vector2(391,60), Vector2(391,217), Vector2(352,231), Vector2(47,231), Vector2(8,217)],
	"bay_pantry/interior/highway/HighwayPantry": [Vector2(43,72), Vector2(356,72), Vector2(356,224), Vector2(43,224)],
	"bay_pantry/interior/beach/BeachPantry": [Vector2(43,72), Vector2(356,72), Vector2(356,224), Vector2(43,224)],
	"bay_pantry/interior/garden/GardenPantry": [Vector2(19,149), Vector2(76,119), Vector2(76,76), Vector2(376,76), Vector2(376,191), Vector2(344,226), Vector2(54,226), Vector2(19,194)],
	"bay_pantry/interior/college/CollegePantry": [Vector2(43,72), Vector2(356,72), Vector2(356,224), Vector2(43,224)],
	"bay_pantry/interior/harbor/HarborPantry": [Vector2(18,74), Vector2(381,74), Vector2(381,226), Vector2(154,226), Vector2(154,174), Vector2(18,174)],
	"concha_bakery/interior/ConchaInterior": [Vector2(29,89), Vector2(369,89), Vector2(369,226), Vector2(29,226)],
	"ibis_club/interior/IbisInterior": [Vector2(16,82), Vector2(383,82), Vector2(383,231), Vector2(16,231)],
	"sloop_tavern/interior/SloopInterior": [Vector2(20,84), Vector2(285,84), Vector2(330,99), Vector2(373,129), Vector2(358,158), Vector2(331,190), Vector2(302,215), Vector2(278,225), Vector2(20,225)],
	"palm_rx/interior/PalmRxInterior": [Vector2(19,85), Vector2(381,85), Vector2(381,224), Vector2(19,224)],
	"marlin_liquors/interior/MarlinInterior": [Vector2(19,85), Vector2(382,85), Vector2(382,224), Vector2(19,224)],
	"palm_press/interior/PalmPressInterior": [Vector2(17,84), Vector2(382,84), Vector2(382,232), Vector2(17,232)],
	"walkup_coffee/interior/CopperCupInterior": [Vector2(39,105), Vector2(361,105), Vector2(361,208), Vector2(39,208)],
	"tide_terrace/interior/TideTerraceInterior": [Vector2(17,106), Vector2(79,80), Vector2(317,80), Vector2(383,106), Vector2(383,225), Vector2(17,225)],
	"diner/interior/EggRyeInterior": [Vector2(17,78), Vector2(24,69), Vector2(311,69), Vector2(340,78), Vector2(368,101), Vector2(380,125), Vector2(380,175), Vector2(367,196), Vector2(342,213), Vector2(312,223), Vector2(17,223)],
	"fresh_supermarket/interior/FreshMarketInterior": [Vector2(11,97), Vector2(35,68), Vector2(389,68), Vector2(389,224), Vector2(11,224)],
	"bay_pantry/interior/BayPantryInterior": [Vector2(43,72), Vector2(356,72), Vector2(356,224), Vector2(43,224)],
	"citrus_market/interior/CitrusMarketInterior": [Vector2(17, 67), Vector2(382, 67), Vector2(382, 217), Vector2(17, 217)],
	"gull_burger/interior/GullBurgerInterior": [Vector2(25,70), Vector2(374,70), Vector2(374,217), Vector2(25,217)],
	"corner_mart/interior/SunmartInterior": [Vector2(8,60), Vector2(391,60), Vector2(391,217), Vector2(352,231), Vector2(47,231), Vector2(8,217)],
	"cuban_bakery/interior/LaMigaInterior": [Vector2(26,63), Vector2(287,63), Vector2(371,91), Vector2(371,174), Vector2(293,238), Vector2(26,238)],
	"red_roost/interior/RedRoostInterior": [Vector2(24,65), Vector2(375,65), Vector2(375,217), Vector2(98,217), Vector2(98,224), Vector2(24,224)],
	"produce_market/interior/GroveInterior": [Vector2(25,68), Vector2(374,68), Vector2(374,219), Vector2(152,219), Vector2(152,224), Vector2(25,224)],
}
const Interior := preload("res://buildings/corner_mart/interior/sunmart_interior.gd")
# Sample different parts of the ceiling diffuser to soften the cast.
const DIFFUSER := [Vector2(-0.065, -0.032), Vector2(0.0, 0.06), Vector2(0.065, -0.032)]
const INK := Color("#514552")
var images: Dictionary[String, Image] = {}


func _initialize() -> void:
	if not bake_person_shadow():
		quit(1)
		return
	for shop: String in FLOORS:
		var path := "res://buildings/" + shop + ".tscn"
		var scene: PackedScene = load(path)
		if not scene or not bake(scene, PackedVector2Array(FLOORS[shop]), path.get_base_dir()):
			quit(1)
			return
	quit()


func bake(scene: PackedScene, floor_outline: PackedVector2Array, directory: String) -> bool:
	var shop := scene.instantiate() as Interior
	var room := shop.get_node("Room") as Node2D
	var shell: Sprite2D = room.get_node("Shell")
	var size := Vector2i(shell.texture.get_size())
	var receivers := Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	var samples := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGB8)
	var result := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
	var lighting := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
	for y in size.y:
		for x in size.x:
			if Geometry2D.is_point_in_polygon(Vector2(x, y), floor_outline):
				receivers.set_pixel(x, y, Color.WHITE)
	for child in room.get_children():
		var fixture := child as Sprite2D
		if not fixture or fixture == shell or fixture.name == &"FittingShadows":
			continue
		var wall_mounted := (fixture.scene_file_path.contains("/walls/") and not fixture.has_node("Footprint")) or fixture.name in [&"MenuBoard", &"TwinFryer", &"GroveSign"]
		var depth := clampi(roundi(fixture.get_rect().size.y * 0.20), 3, 14)
		var feet := fixture.get_node_or_null("Footprint/Feet") as CollisionShape2D
		if feet and feet.shape is RectangleShape2D:
			depth = ceili((feet.shape as RectangleShape2D).size.y)
		var sprites := fixture.find_children("*", "Sprite2D", true, false)
		sprites.append(fixture)
		for sprite: Sprite2D in sprites:
			project_sprite(sprite, room, shop, fixture.position.y, depth, wall_mounted, receivers, samples)
	var shell_pixels := source_image(shell)
	for y in size.y:
		for x in size.x:
			var hits := samples.get_pixel(x, y)
			var alpha := 0.105 * (hits.r + hits.g + hits.b)
			if shell_pixels.get_pixel(x, y).a == 0:
				continue
			if alpha > 0:
				result.set_pixel(x, y, Color(INK, alpha))
			lighting.set_pixel(x, y, lamp_wash(shop, Vector2(x, y)))
	shop.free()
	return result.save_png(directory.path_join("fitting_shadows.png")) == OK and lighting.save_png(directory.path_join("ceiling_light.png")) == OK


func lamp_wash(shop: Interior, point: Vector2) -> Color:
	# Diffuse pools overlap gently. Warm highlights are confined to the cores.
	var unlit := 1.0
	for lamp in shop.ceiling_lamps:
		var falloff := (point - lamp) / shop.lamp_spread
		unlit *= 1.0 - exp(-1.25 * falloff.length_squared())
	# Reflected ceiling light fills the gaps between lamps and reaches the walls.
	var illumination := 0.35 + 0.65 * (1.0 - unlit)
	if illumination > 0.60:
		return Color(shop.lamp_color.lerp(Color.WHITE, 0.20), 0.16 * smoothstep(0.60, 1.0, illumination))
	var ambient := Color("#514953")
	return Color(ambient, 0.21 * (1.0 - smoothstep(0.0, 0.60, illumination)))


func bake_person_shadow() -> bool:
	# A compact contact pool under a ceiling light, in world pixels at normal rig scale.
	var result := Image.create_empty(28, 16, false, Image.FORMAT_RGBA8)
	for y in result.get_height():
		for x in result.get_width():
			var radius := ((Vector2(x + 0.5, y + 0.5) - Vector2(14, 8)) / Vector2(12.5, 6.4)).length()
			var alpha := 0.33 * (1.0 - smoothstep(0.28, 1.0, radius))
			result.set_pixel(x, y, Color(INK, alpha))
	return result.save_png("res://shadows/indoor_person.png") == OK



func source_image(sprite: Sprite2D) -> Image:
	var path := sprite.texture.resource_path
	if not images.has(path):
		images[path] = sprite.texture.get_image()
	return images[path]


func project_sprite(sprite: Sprite2D, room: Node2D, shop: Interior, feet_y: float, depth: int, wall_mounted: bool, receivers: Image, samples: Image) -> void:
	if not sprite.texture or not sprite.visible:
		return
	var pixels := source_image(sprite)
	var region := Rect2i(sprite.region_rect) if sprite.region_enabled else Rect2i(Vector2i.ZERO, pixels.get_size())
	# Sprite2D only draws the selected frame, including inside an atlas region.
	var frame_size := Vector2i(region.size.x / sprite.hframes, region.size.y / sprite.vframes)
	region = Rect2i(region.position + sprite.frame_coords * frame_size, frame_size)
	var origin := sprite.get_rect().position
	var pose := room.global_transform.affine_inverse() * sprite.global_transform
	var bounds := Rect2i(Vector2i.ZERO, samples.get_size())
	for y in region.size.y:
		for x in region.size.x:
			if pixels.get_pixelv(region.position + Vector2i(x, y)).a < 0.5:
				continue
			var point := pose * (origin + Vector2(x, y))
			var height := maxf(0, feet_y - point.y)
			var slope := shop.shadow_slope(Vector2(point.x, feet_y - depth * 0.5))
			for i in DIFFUSER.size():
				var target := Vector2(point.x, feet_y) + (slope + Vector2(DIFFUSER[i])) * height
				if wall_mounted:
					target = point + Vector2(slope.x * 9.0 + i - 1, 1 + i)
				# The top surface also shades the floor between the supports.
				var reach_back := 0 if wall_mounted else mini(roundi(height), depth)
				for back in range(reach_back + 1):
					var at := Vector2i(target.round()) - Vector2i(0, back)
					if not bounds.has_point(at) or (not wall_mounted and receivers.get_pixelv(at).r == 0):
						continue
					# Each ray contributes once even where silhouettes overlap.
					var hits := samples.get_pixelv(at)
					hits[i] = 1.0
					samples.set_pixelv(at, hits)
