extends SceneTree

# Measured on the bare room art, in Room coordinates. The first row is below
# the wall cap. The second is the first row of floor across the doorway.
const WALL_ROWS := {
	"BayPantryInterior": Vector2i(22,72), "BeachPantry": Vector2i(18,74),
	"CollegePantry": Vector2i(15,73), "GardenPantry": Vector2i(23,76),
	"HarborPantry": Vector2i(22,75), "HighwayPantry": Vector2i(18,75),
	"SouthBankPantry": Vector2i(15,74), "HospitalPharmacy": Vector2i(26,80),
	"CitrusMarketInterior": Vector2i(16,66), "CivicEast": Vector2i(28,82),
	"CivicWest": Vector2i(26,80), "ConchaInterior": Vector2i(23,90),
	"SunmartInterior": Vector2i(8,59), "ExchangeMart": Vector2i(7,63),
	"LaMigaInterior": Vector2i(19,62), "ExchangeBakery": Vector2i(12,69),
	"EggRyeInterior": Vector2i(25,72), "MarketDiner": Vector2i(15,76),
	"FreshMarketInterior": Vector2i(25,69), "GullBurgerInterior": Vector2i(17,70),
	"HighwayGull": Vector2i(17,70), "WindwardGull": Vector2i(9,69),
	"MagpieInterior": Vector2i(8,58), "MorrowInterior": Vector2i(9,59),
	"OrlaInterior": Vector2i(9,51), "NacreInterior": Vector2i(9,59),
	"TavenInterior": Vector2i(9,55), "MarlinInterior": Vector2i(27,86),
	"MarketMarlin": Vector2i(17,85), "BeachPalmRx": Vector2i(29,83),
	"PalmRxInterior": Vector2i(25,84), "GroveInterior": Vector2i(17,68),
	"CitrusRoadGrove": Vector2i(11,71), "WholesaleGrove": Vector2i(8,65),
	"RedRoostInterior": Vector2i(18,65), "BoardwalkRoost": Vector2i(9,67),
	"CollegeRoost": Vector2i(16,63), "RidgeArmsInterior": Vector2i(30,93),
	"SloopInterior": Vector2i(28,86), "CopperCupInterior": Vector2i(46,106),
	"GardenCopper": Vector2i(33,101),
}
const OPEN_PLANS := ["IbisInterior", "PalmPressInterior", "DunePalm", "BeachInterior",
	"CentralInterior", "HarborInterior", "InletSloop", "TideTerraceInterior", "EsplanadeTerrace", "PromenadeCopper"]
const DOOR_NAMES := [&"LockedDoor", &"StockDoor", &"StaffDoor", &"KitchenDoor"]
const ShopShadows := preload("res://shadows/bake_shop_shadows.gd")


func _initialize() -> void:
	var checked := 0
	for key: String in ShopShadows.FLOORS:
		var layout := key.get_file()
		if not WALL_ROWS.has(layout) and layout not in OPEN_PLANS:
			continue
		var scene: PackedScene = load("res://buildings/" + key + ".tscn")
		var shop := scene.instantiate()
		var room := shop.get_node("Room")
		var count := 0
		for child in room.get_children():
			if child.name not in DOOR_NAMES or not child.visible:
				continue
			count += 1
			var door := child as Sprite2D
			if not door or not door.texture or door.region_enabled or not WALL_ROWS.has(layout):
				push_error("Unexpected interior door in " + layout)
				shop.free()
				quit(1)
				return
			var rect := door.transform * door.get_rect()
			var wall: Vector2i = WALL_ROWS[layout]
			# Rect2.end is exclusive. The last opaque sill pixel belongs on
			# the last wall row, immediately before the first floor pixel.
			var pixels := door.texture.get_image()
			var sill := Vector2i(pixels.get_width() / 2, pixels.get_height() - 1)
			if rect.position.y < wall.x or rect.end.y != wall.y or pixels.get_pixelv(sill).a8 != 255:
				push_error("%s door %s does not meet the painted wall/floor seam %s" % [layout, rect, wall])
				shop.free()
				quit(1)
				return
			if door.has_method("toggle"):
				push_error("Unexpected interactive interior door in " + layout)
				shop.free()
				quit(1)
				return
		shop.free()
		if count != int(WALL_ROWS.has(layout)):
			push_error("Incorrect interior door count in " + layout)
			quit(1)
			return
		checked += 1
	var expected := WALL_ROWS.size() + OPEN_PLANS.size()
	print("Verified ", checked, " of ", expected, " shop door layouts")
	quit(0 if checked == expected else 1)
