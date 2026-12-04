extends SceneTree

# Render real facades. Named wall pixels are fixed landmarks beneath the canopy,
# around the glass and on the step, independent of the leaf's own atlas.
const FACADES := [
	["res://buildings/diner/DinerFront.tscn", "Entrance", [Rect2i(-16,-56,32,15), Rect2i(-14,-6,28,4)]],
	["res://buildings/red_roost/RedRoostFront.tscn", "Entrance", [Rect2i(-13,-4,26,4)]],
	["res://buildings/fresh_supermarket/FreshSupermarketFront.tscn", "Entrance", [Rect2i(-43,-40,22,38), Rect2i(21,-40,22,38)]],
	["res://buildings/cuban_bakery/CubanBakeryFront.tscn", "Entrance", [Rect2i(-9,-69,3,8), Rect2i(7,-10,3,6)]],
]

const ANCHOR := Vector2i(54, 84)

var view := SubViewport.new()

func _initialize() -> void:
	call_deferred("_run")

func _image() -> Image:
	await RenderingServer.frame_post_draw
	return view.get_texture().get_image()

func _run() -> void:
	view.size = Vector2i(108, 96)
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	for row in FACADES:
		var facade: Node2D = load(row[0]).instantiate()
		view.add_child(facade)
		var door: StorefrontDoor = facade.get_node(row[1])
		facade.position = Vector2(ANCHOR) - door.position
		door.leaf.hide()
		var fixed := await _image()
		door.leaf.show()
		var closed: Image
		for pose in door.leaf.hframes:
			door.leaf.frame = pose
			var current := await _image()
			for region: Rect2i in row[2]:
				region.position += ANCHOR
				if current.get_region(region).get_data() != fixed.get_region(region).get_data():
					printerr(row[0], " overpainted fixed facade at ", region, " in pose ", pose)
					quit(1)
					return
			if pose == 0:
				closed = current
			elif pose == door.leaf.hframes - 1 and closed.get_data() == current.get_data():
				printerr("Invisible or stationary leaf on ", row[0])
				quit(1)
				return
		facade.free()
	if not await _check_automatic_panes():
		quit(1)
		return
	print("Verified fixed trim, awnings, glazing, angled walls and automatic sliding pockets")
	quit()

func _check_automatic_panes() -> bool:
	var market := preload("res://buildings/citrus_market/CitrusMarketFront.tscn").instantiate()
	view.add_child(market)
	var door := market.get_node("MarketEntry") as StaticBody2D
	market.position = Vector2(ANCHOR) - door.position
	door.set_physics_process(false)
	door.hide()
	var fixed := await _image()
	door.show()
	for travel: float in [0.0, 0.25, 0.5, 0.75, 1.0]:
		door.set("opening", travel)
		door.queue_redraw()
		var current := await _image()
		for pocket in [Rect2i(-48,-38,24,39), Rect2i(24,-38,24,39)]:
			pocket.position += ANCHOR
			if current.get_region(pocket).get_data() != fixed.get_region(pocket).get_data():
				printerr("Automatic door overpainted its pocket at ", travel)
				return false
		if (current.get_data() == fixed.get_data()) != (travel == 1.0):
			printerr("Incorrect visible pane area at ", travel)
			return false
	market.free()
	return true
