extends SceneTree
## Rebuild the native review frames with Godot --script res://buildings/shop_fittings/review.gd.

const BASE := "res://buildings/shop_fittings/"
const INTERIOR := preload("res://buildings/corner_mart/interior/SunmartInterior.tscn")
var paths := {}
var reviewed := {}
var room: Node2D
var furniture: Node2D
var errors := 0


func _initialize() -> void:
	call_deferred("run")


func put(key: String, at: Vector2, parent: Node = null) -> Node2D:
	var scene := load(paths[key]) as PackedScene
	var prop := scene.instantiate() as Node2D
	prop.position = at
	(parent if parent else furniture).add_child(prop)
	reviewed[key] = true
	return prop


func on(prop: Node, socket: String, key: String, x := 0) -> void:
	put(key, Vector2(x, 0), prop.get_node(socket))


func at_row(names: Array, x: int, y: int, spacing: int) -> void:
	for i in names.size():
		put(names[i], Vector2(x + i * spacing, y))


func frame(file: String) -> void:
	await process_frame
	RenderingServer.force_draw(false)
	var image := root.get_texture().get_image()
	var native := Vector2i(ProjectSettings.get_setting("display/window/size/window_width_override"),
			ProjectSettings.get_setting("display/window/size/window_height_override"))
	if image.get_size() != native or image.save_png(BASE + "art/" + file + "_in_game.png") != OK:
		push_error("Failed to save native frame " + file)
		errors += 1
	for node in furniture.get_children():
		node.free()


func gallery_furniture() -> void:
	var shelf := put("WallShelfSingle", Vector2(45, 84))
	on(shelf, "Upper1", "PacketsFull")
	on(shelf, "Middle1", "ToiletriesPicked")
	on(shelf, "Lower1", "CartonsFull")
	put("WallShelfDouble", Vector2(152, 89))
	put("RetailPegboard", Vector2(305, 65))
	put("StaffDoor", Vector2(365, 62))
	var glass := put("GlassCase", Vector2(52, 154))
	on(glass, "TrayLeft", "KeyringCard")
	on(glass, "TrayRight", "GiftBox")
	var table := put("DisplayTable", Vector2(145, 154))
	on(table, "Top", "TextilesFull")
	at_row(["WireBinSnacks","WireBinBoxes"], 236, 154, 66)
	at_row(["SlopedRack","MagazineRack","NewBooksRack","RecordRack","PostcardRack"], 50, 213, 68)
	await frame("display_furniture")


func gallery_counter() -> void:
	var cabinet := put("BaseCabinet", Vector2(51, 79))
	on(cabinet, "Top", "BagDispenser", -10)
	on(cabinet, "Top", "OpenBag", 10)
	var cubby := put("SupplyCubby", Vector2(122, 80))
	on(cubby, "Top", "FoldedBags")
	var drawers := put("DrawerCabinet", Vector2(189, 80))
	on(drawers, "Top", "CounterPlant")
	var rack := put("Pegboard", Vector2(280, 67))
	on(rack, "Hook1_1", "BatteryCard")
	on(rack, "Hook1_2", "KeyringCard")
	on(rack, "Hook2_3", "CableCard")
	on(rack, "Hook2_4", "HangingPouch")
	var shop_counter := put("DisplayTable", Vector2(63, 145))
	on(shop_counter, "Top", "CashRegister", -9)
	on(shop_counter, "Top", "CardReader", 17)
	var table := put("DisplayTable", Vector2(153, 145))
	on(table, "Top", "CandyTray", -14)
	on(table, "Top", "PacketTray", 14)
	at_row(["WaitingChair","WaitingBench","Wastebasket","SwingBin"], 215, 146, 46)
	at_row(["HandBasket","BasketStand","BasketStack"], 77, 208, 59)
	var drawer_table := put("DisplayTable", Vector2(308, 208))
	on(drawer_table, "Top", "CashRegisterOpen")
	await frame("counter_and_entry")


func gallery_goods() -> void:
	var types := ["Drinks","Cartons","Packets","Breakfast","Publications","Blisters","Toiletries","Textiles","Gifts"]
	for bay in 3:
		var rack := put("WallShelfDouble", Vector2(71 + bay*130, 98))
		for level in 3:
			var socket: String = ["Upper","Middle","Lower"][level]
			var kind: String = types[bay*3+level]
			on(rack, socket+"1", kind+"Full")
			on(rack, socket+"2", kind+"Picked")
	var samples := [
		["WaterBottle","SodaCan","GlassBottle","TallCarton","FlatCarton"],
		["StackedBoxes","SnackBag","HangingPouch","RolledPaperBag"],
		["Sandwich","Croissant","Milk"],
		["BookStack","BookSpines","FaceCover","RecordSleeve","CoastPostcard"],
		["BatteryCard","CableCard","KeyringCard"],
		["PumpBottle","FlatBottle","CreamJar"],
		["Towels","FoldedShirt","FabricRolls"],
		["GiftBag","SleevedBox","GiftBox"]]
	for i in samples.size():
		var stand := put("DisplayTable", Vector2(52+i%4*97, 160+floori(i/4.0)*53))
		var stock: Array = samples[i]
		for j in stock.size():
			var x := roundi((float(j)+0.5)*56/stock.size()-28)
			on(stand, "Top", stock[j], x)
	await frame("merchandise")


func gallery_walls() -> void:
	at_row(["StaffDoor","Noticeboard","WallClock","PrintWave","PrintCitrus","PrintRecord"], 27, 59, 45)
	put("AirConditioner", Vector2(312, 31))
	put("VentGrille", Vector2(354, 31))
	put("SecurityCamera", Vector2(382, 23))
	put("WallLamp", Vector2(310, 55))
	put("ShelfLight", Vector2(358, 54))
	var motifs := ["WavePrint","CitrusPrint","RecordPrint"]
	for i in motifs.size():
		var table := put("DisplayTable",Vector2(61+i*81,141))
		var frame_prop := put("PrintFrame", table.get_node("Top").position, table)
		on(frame_prop,"Print",motifs[i])
	put("FloorPlant", Vector2(345, 131))
	var cabinet := put("BaseCabinet",Vector2(86,198))
	on(cabinet,"Top","CounterPlant")
	await frame("walls_and_plants")


func gallery_service() -> void:
	at_row(["HandTruck","LoadedHandTruck","EmptyStockCage","LoadedStockCage"], 42, 101, 86)
	at_row(["SealedCarton","OpenCarton","StackedCartons","EmptyCrate","NestedCrates","BottleCrates"], 43, 154, 59)
	at_row(["Mop","WringerBucket","WetFloorSign"], 69, 218, 53)
	await frame("stock_and_cleaning")


func run() -> void:
	for group in ["furniture","counter","goods","walls","service"]:
		for file in DirAccess.get_files_at(BASE+group):
			if file.ends_with(".tscn"):
				paths[file.get_basename()] = BASE+group+"/"+file
	var store := INTERIOR.instantiate()
	root.add_child(store)
	store.set_physics_process(false)
	room = store.get_node("Room")
	# A continuous section of the same shop wall leaves space for the wall fixtures.
	var shell := room.get_node("Shell") as Sprite2D
	var plaster := shell.texture.get_image()
	var panel := plaster.get_region(Rect2i(9, 8, 18, 35))
	for x in range(9, 390, 18):
		plaster.blit_rect(panel, Rect2i(0, 0, mini(18, 390-x), 35), Vector2i(x, 8))
	shell.texture = ImageTexture.create_from_image(plaster)
	for node in room.get_children():
		if node.name != &"Shell" and node.name != &"Player":
			node.free()
	room.get_node("Player").position = Vector2(199, 235)
	room.get_node("Player").facing = CharacterRig.Facing.FRONT
	furniture = Node2D.new()
	furniture.y_sort_enabled = true
	room.add_child(furniture)
	await gallery_furniture()
	await gallery_counter()
	await gallery_goods()
	await gallery_walls()
	await gallery_service()
	for key in paths:
		if not reviewed.has(key):
			push_error("Missing review placement: " + key)
			errors += 1
	print("Reviewed ", reviewed.size(), " shop fittings, errors ", errors)
	quit(1 if errors else 0)
