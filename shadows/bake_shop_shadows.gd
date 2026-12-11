extends SceneTree
## Rebuild after moving fittings or changing ceiling lamps: godot --headless --script res://shadows/bake_shop_shadows.gd

# Native floor pixels inside the skirting and the cutaway front wall.
const FLOORS := {
	"ridge_arms/interior/RidgeArmsInterior": [Vector2(60, 93), Vector2(339, 93), Vector2(339, 216), Vector2(60, 216)],
	"ridge_arms/branches/central/CentralInterior": [Vector2(118, 70), Vector2(282, 70), Vector2(282, 229), Vector2(118, 229)],
	"ridge_arms/branches/harbor/HarborInterior": [Vector2(23, 93), Vector2(377, 93), Vector2(377, 217), Vector2(136, 217), Vector2(136, 171), Vector2(23, 171)],
	"ridge_arms/branches/beach/BeachInterior": [Vector2(39, 91), Vector2(361, 91), Vector2(361, 177), Vector2(261, 177), Vector2(261, 224), Vector2(153, 224), Vector2(153, 177), Vector2(39, 177)],
	"magpie_silver/interior/MagpieInterior": [Vector2(10, 59), Vector2(320, 59), Vector2(320, 206), Vector2(10, 206)],
	"morrow_trinkets/interior/MorrowInterior": [Vector2(10, 59), Vector2(352, 59), Vector2(352, 212), Vector2(10, 212)],
	"orla_gold/interior/OrlaInterior": [Vector2(10, 59), Vector2(392, 59), Vector2(392, 249), Vector2(10, 249)],
	"shell_gallery/interior/NacreInterior": [Vector2(10, 59), Vector2(319, 59), Vector2(319, 287), Vector2(10, 287)],
	"taven/interior/TavenInterior": [Vector2(10, 59), Vector2(530, 59), Vector2(530, 314), Vector2(10, 314)],
	"community_clinic/east/CivicEast": [Vector2(22, 82), Vector2(375, 82), Vector2(375, 174), Vector2(306, 174), Vector2(306, 235), Vector2(22, 235)],
	"bayview_hospital/interior/HospitalPharmacy": [Vector2(39, 80), Vector2(359, 80), Vector2(389, 108), Vector2(389, 186), Vector2(347, 231), Vector2(50, 231), Vector2(11, 188), Vector2(11, 109)],
	"palm_rx/beach/BeachPalmRx": [Vector2(32, 83), Vector2(354, 83), Vector2(379, 110), Vector2(379, 182), Vector2(326, 233), Vector2(79, 233), Vector2(20, 182), Vector2(20, 106)],
	"community_clinic/west/CivicWest": [Vector2(25, 80), Vector2(372, 80), Vector2(372, 175), Vector2(242, 175), Vector2(242, 239), Vector2(146, 239), Vector2(146, 175), Vector2(25, 175)],
	"walkup_coffee/interior/esplanade/PromenadeCopper": [Vector2(33, 103), Vector2(362, 103), Vector2(378, 119), Vector2(378, 178), Vector2(353, 196), Vector2(353, 212), Vector2(331, 212), Vector2(318, 228), Vector2(318, 233), Vector2(261, 233), Vector2(261, 228), Vector2(249, 214), Vector2(47, 214), Vector2(47, 182), Vector2(17, 166), Vector2(12, 145), Vector2(12, 124)],
	"gull_burger/interior/windward/WindwardGull": [Vector2(24, 69), Vector2(378, 69), Vector2(378, 158), Vector2(364, 158), Vector2(364, 226), Vector2(299, 226), Vector2(289, 237), Vector2(289, 242), Vector2(235, 242), Vector2(235, 237), Vector2(225, 219), Vector2(42, 219), Vector2(22, 203), Vector2(22, 141), Vector2(9, 131), Vector2(9, 91)],
	"produce_market/interior/citrus_road/CitrusRoadGrove": [Vector2(29, 71), Vector2(379, 71), Vector2(379, 188), Vector2(356, 188), Vector2(356, 226), Vector2(130, 226), Vector2(117, 237), Vector2(117, 242), Vector2(65, 242), Vector2(65, 237), Vector2(54, 226), Vector2(14, 226), Vector2(8, 213), Vector2(8, 158), Vector2(24, 148), Vector2(24, 90)],
	"produce_market/interior/wholesale/WholesaleGrove": [Vector2(37, 65), Vector2(376, 65), Vector2(376, 81), Vector2(392, 81), Vector2(392, 194), Vector2(362, 194), Vector2(362, 227), Vector2(235, 227), Vector2(229, 239), Vector2(203, 239), Vector2(203, 244), Vector2(142, 244), Vector2(142, 239), Vector2(132, 223), Vector2(21, 223), Vector2(21, 182), Vector2(9, 182), Vector2(9, 99), Vector2(37, 99)],
	"walkup_coffee/interior/garden/GardenCopper": [Vector2(39, 101), Vector2(352, 101), Vector2(388, 129), Vector2(388, 178), Vector2(359, 200), Vector2(345, 200), Vector2(345, 216), Vector2(320, 229), Vector2(320, 234), Vector2(270, 234), Vector2(270, 229), Vector2(255, 214), Vector2(39, 214)],
	"palm_press/interior/dunes/DunePalm": [Vector2(17,112), Vector2(68,66), Vector2(329,66), Vector2(382,112), Vector2(382,230), Vector2(17,230)],
	"sloop_tavern/interior/inlet/InletSloop": [Vector2(20, 84), Vector2(368, 84), Vector2(380, 98), Vector2(380, 141), Vector2(343, 141), Vector2(343, 173), Vector2(303, 201), Vector2(242, 217), Vector2(152, 217), Vector2(138, 234), Vector2(107, 234), Vector2(107, 239), Vector2(52, 239), Vector2(52, 234), Vector2(28, 216), Vector2(28, 174), Vector2(13, 166), Vector2(13, 104)],
	"marlin_liquors/interior/market/MarketMarlin": [Vector2(20, 85), Vector2(380, 85), Vector2(380, 185), Vector2(350, 211), Vector2(335, 211), Vector2(335, 238), Vector2(320, 238), Vector2(320, 243), Vector2(262, 243), Vector2(262, 238), Vector2(248, 238), Vector2(248, 219), Vector2(85, 219), Vector2(67, 199), Vector2(20, 199)],
	"cuban_bakery/interior/exchange/ExchangeBakery": [Vector2(18, 69), Vector2(358, 69), Vector2(380, 91), Vector2(380, 163), Vector2(352, 185), Vector2(352, 227), Vector2(338, 236), Vector2(338, 241), Vector2(278, 241), Vector2(278, 236), Vector2(265, 223), Vector2(84, 223), Vector2(84, 207), Vector2(30, 207), Vector2(30, 142), Vector2(12, 142), Vector2(12, 91)],
	"diner/interior/market/MarketDiner": [Vector2(19, 76), Vector2(350, 76), Vector2(350, 144), Vector2(380, 144), Vector2(388, 156), Vector2(388, 191), Vector2(370, 209), Vector2(310, 209), Vector2(310, 219), Vector2(138, 219), Vector2(126, 231), Vector2(102, 231), Vector2(102, 236), Vector2(51, 236), Vector2(51, 231), Vector2(19, 231), Vector2(19, 188), Vector2(10, 188), Vector2(10, 94), Vector2(19, 94)],
	"tide_terrace/interior/esplanade/EsplanadeTerrace": [Vector2(17,77), Vector2(382,77), Vector2(382,149), Vector2(306,225), Vector2(17,225)],
	"gull_burger/interior/highway/HighwayGull": [Vector2(25,70), Vector2(374,70), Vector2(374,217), Vector2(25,217)],
	"red_roost/interior/boardwalk/BoardwalkRoost": [Vector2(21, 67), Vector2(378, 67), Vector2(378, 174), Vector2(367, 174), Vector2(367, 215), Vector2(233, 215), Vector2(213, 225), Vector2(117, 225), Vector2(105, 237), Vector2(105, 242), Vector2(51, 242), Vector2(51, 237), Vector2(42, 226), Vector2(18, 226), Vector2(18, 156), Vector2(8, 146), Vector2(8, 96), Vector2(21, 84)],
	"red_roost/interior/college/CollegeRoost": [Vector2(20,64), Vector2(379,64), Vector2(379,178), Vector2(263,178), Vector2(263,232), Vector2(136,232), Vector2(136,178), Vector2(20,178)],
	"bay_pantry/interior/south_bank/SouthBankPantry": [Vector2(26, 74), Vector2(355, 74), Vector2(355, 157), Vector2(385, 157), Vector2(385, 217), Vector2(348, 217), Vector2(348, 235), Vector2(297, 235), Vector2(297, 240), Vector2(248, 240), Vector2(248, 235), Vector2(193, 235), Vector2(193, 226), Vector2(26, 226)],
	"corner_mart/interior/exchange/ExchangeMart": [Vector2(8, 63), Vector2(391, 63), Vector2(391, 199), Vector2(370, 199), Vector2(370, 234), Vector2(253, 234), Vector2(244, 247), Vector2(224, 247), Vector2(224, 252), Vector2(172, 252), Vector2(172, 247), Vector2(146, 247), Vector2(135, 234), Vector2(31, 234), Vector2(31, 209), Vector2(8, 209)],
	"bay_pantry/interior/highway/HighwayPantry": [Vector2(51, 75), Vector2(378, 75), Vector2(378, 190), Vector2(355, 190), Vector2(355, 229), Vector2(301, 229), Vector2(301, 234), Vector2(245, 234), Vector2(245, 229), Vector2(44, 229), Vector2(44, 182), Vector2(10, 182), Vector2(10, 115), Vector2(51, 115)],
	"bay_pantry/interior/beach/BeachPantry": [Vector2(49, 74), Vector2(349, 74), Vector2(377, 95), Vector2(377, 189), Vector2(350, 226), Vector2(308, 226), Vector2(308, 231), Vector2(259, 231), Vector2(259, 226), Vector2(53, 226), Vector2(23, 203), Vector2(23, 103)],
	"bay_pantry/interior/garden/GardenPantry": [Vector2(19,149), Vector2(76,119), Vector2(76,76), Vector2(376,76), Vector2(376,191), Vector2(344,226), Vector2(54,226), Vector2(19,194)],
	"bay_pantry/interior/college/CollegePantry": [Vector2(46, 73), Vector2(368, 73), Vector2(368, 221), Vector2(317, 221), Vector2(317, 237), Vector2(304, 237), Vector2(304, 242), Vector2(252, 242), Vector2(252, 237), Vector2(242, 237), Vector2(242, 224), Vector2(43, 224), Vector2(22, 211), Vector2(22, 160), Vector2(46, 146)],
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
	var contact := Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	var samples := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGB8)
	var result := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
	var lighting := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
	for y in size.y:
		for x in size.x:
			if Geometry2D.is_point_in_polygon(Vector2(x, y), floor_outline):
				receivers.set_pixel(x, y, Color.WHITE)
	for child in room.get_children():
		var fixture := child as Sprite2D
		if not fixture or not fixture.visible or fixture == shell or fixture.name == &"FittingShadows":
			continue
		var wall_mounted := (fixture.scene_file_path.contains("/walls/") and not fixture.has_node("Footprint")) or fixture.name in [&"LockedDoor", &"MenuBoard", &"TwinFryer", &"GroveSign", &"RidgeLandscape", &"LongGunBoard"]
		var depth := clampi(roundi(fixture.get_rect().size.y * 0.20), 3, 14)
		var feet := fixture.get_node_or_null("Footprint/Feet") as CollisionShape2D
		if feet and feet.shape is RectangleShape2D:
			depth = ceili((feet.shape as RectangleShape2D).size.y)
		var sprites := fixture.find_children("*", "Sprite2D", true, false)
		sprites.append(fixture)
		for sprite: Sprite2D in sprites:
			project_sprite(sprite, room, shop, fixture, depth, wall_mounted, receivers, samples, contact)
	var shell_pixels := source_image(shell)
	var has_ceiling_light := shop.has_node("CeilingLight")
	for y in size.y:
		for x in size.x:
			var hits := samples.get_pixel(x, y)
			var cast := 0.105 * (hits.r + hits.g + hits.b)
			var alpha := maxf(cast, contact.get_pixel(x, y).r)
			if shell_pixels.get_pixel(x, y).a == 0:
				continue
			if alpha > 0:
				result.set_pixel(x, y, Color(INK, alpha))
			if has_ceiling_light:
				lighting.set_pixel(x, y, lamp_wash(shop, Vector2(x, y)))
	shop.free()
	if result.save_png(directory.path_join("fitting_shadows.png")) != OK:
		return false
	return not has_ceiling_light or lighting.save_png(directory.path_join("ceiling_light.png")) == OK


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


func project_sprite(sprite: Sprite2D, room: Node2D, shop: Interior, fixture: Sprite2D, depth: int, wall_mounted: bool, receivers: Image, samples: Image, contact: Image) -> void:
	if not sprite.texture:
		return
	var part: Node = sprite
	while part and part != room:
		if part is CanvasItem and not (part as CanvasItem).visible:
			return
		part = part.get_parent()
	var pixels := source_image(sprite)
	var region := Rect2i(sprite.region_rect) if sprite.region_enabled else Rect2i(Vector2i.ZERO, pixels.get_size())
	# Sprite2D only draws the selected frame, including inside an atlas region.
	var frame_size := Vector2i(region.size.x / sprite.hframes, region.size.y / sprite.vframes)
	region = Rect2i(region.position + sprite.frame_coords * frame_size, frame_size)
	# A looted display retains the cabinet but loses its merchandise.
	if sprite.is_in_group(&"jewelry_fixtures") and sprite.get_meta(&"kind") == 0:
		region.position.x += (2 - sprite.frame_coords.x) * frame_size.x
	var recessed_door := fixture.name in [&"LockedDoor", &"StockDoor", &"StaffDoor", &"KitchenDoor"]
	var origin := sprite.get_rect().position
	var pose := room.global_transform.affine_inverse() * sprite.global_transform
	var bounds := Rect2i(Vector2i.ZERO, samples.get_size())
	var footline: PackedVector2Array = fixture.get_meta(&"shadow_footline", PackedVector2Array())
	for x in region.size.x:
		var base_y := fixture.position.y
		if footline.size() == 2:
			var column := (pose * (origin + Vector2(x, 0))).x - fixture.position.x
			var t := clampf(inverse_lerp(footline[0].x, footline[1].x, column), 0.0, 1.0)
			base_y += lerpf(footline[0].y, footline[1].y, t)
		# Locate the visible feet or plinth in this column of the native sprite.
		# Rear chair legs in a combined table setting stand farther up the floor.
		if sprite == fixture and not wall_mounted:
			for y in range(region.size.y - 1, -1, -1):
				if pixels.get_pixelv(region.position + Vector2i(x, y)).a < 0.5:
					continue
				var sole := pose * (origin + Vector2(x, y))
				if absf(sole.y - base_y) <= 4.0:
					mark_contact(Vector2i(sole.round()), receivers, contact)
				break
		for y in region.size.y:
			if pixels.get_pixelv(region.position + Vector2i(x, y)).a < 0.5:
				continue
			var point := pose * (origin + Vector2(x, y))
			var height := maxf(0, base_y - point.y)
			var slope := shop.shadow_slope(Vector2(point.x, base_y - depth * 0.5))
			for i in DIFFUSER.size():
				var target := Vector2(point.x, base_y) + (slope + Vector2(DIFFUSER[i])) * height
				if wall_mounted:
					target = point + Vector2(slope.x * 9.0 + i - 1, 1 + i)
				# The top surface also shades the floor between the supports.
				var reach_back := 0 if wall_mounted else mini(roundi(height), depth)
				for back in range(reach_back + 1):
					var at := Vector2i(target.round()) - Vector2i(0, back)
					if recessed_door and at.y >= base_y:
						continue
					if not bounds.has_point(at) or (not wall_mounted and receivers.get_pixelv(at).r == 0):
						continue
					# Each ray contributes once even where silhouettes overlap.
					var hits := samples.get_pixelv(at)
					hits[i] = 1.0
					samples.set_pixelv(at, hits)


# Ambient contact stays attached to supports even directly beneath a ceiling lamp.
func mark_contact(sole: Vector2i, receivers: Image, contact: Image) -> void:
	var bounds := Rect2i(Vector2i.ZERO, receivers.get_size())
	for dy in range(-2, 4):
		for dx in range(-3, 4):
			var at := sole + Vector2i(dx, dy)
			if not bounds.has_point(at) or receivers.get_pixelv(at).r == 0:
				continue
			var distance := Vector2(dx / 3.2, (dy - 0.5) / 3.0).length()
			var opacity := 0.40 * (1.0 - smoothstep(0.0, 1.0, distance))
			if opacity > contact.get_pixelv(at).r:
				contact.set_pixelv(at, Color(opacity, opacity, opacity))
