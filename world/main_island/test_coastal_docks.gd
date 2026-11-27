extends SceneTree
## Run headless with -s res://world/main_island/test_coastal_docks.gd.

# Feet follow the public aisle, including both arms of the fishing platform
# and both fingers of the kayak float. The last sweep points into open water.
const ROUTES := {
	"AnglingPier": [Vector2(-57, 0), Vector2(160, 0), Vector2(160, -41), Vector2(160, 45), Vector2(160, 0)],
	"NetWharf": [Vector2(0, 52), Vector2(0, -115), Vector2(-108, -115), Vector2(-36, -115)],
	"PaddleFloat": [Vector2(0, -54), Vector2(0, 84), Vector2(-18, 84), Vector2(-18, 139),
		Vector2(-18, 84), Vector2(56, 84), Vector2(56, 140)],
	"SmallBoatDock": [Vector2(142, -10), Vector2(83, -10), Vector2(66, -1), Vector2(-32, -1)],
}
const EDGE := {
	"AnglingPier": Vector2(56, 0), "NetWharf": Vector2(0, 39),
	"PaddleFloat": Vector2(-32, 0), "SmallBoatDock": Vector2(-40, 0),
}

const MINIMUM_COUNT := {"AnglingPier": 2, "NetWharf": 2, "PaddleFloat": 3, "SmallBoatDock": 3}

func _initialize() -> void:
	call_deferred("run")

func traverse(player: CharacterBody2D, dock: Node2D, route: Array) -> bool:
	for point in route:
		var hit := player.move_and_collide(dock.to_global(point) - player.global_position)
		if hit:
			push_error("%s blocked by %s" % [dock.get_path(), hit.get_collider().get_path()])
			return false
	return true

func run() -> void:
	var game := load("res://world/main_island/FullIsland.tscn").instantiate() as Node2D
	root.add_child(game)
	game.get_node("Pedestrians").set_physics_process(false)
	for tick in 5:
		await physics_frame
	game.set_physics_process(false)
	var player := game.get_node("Objects/PoloMan") as CharacterBody2D
	var water := game.get_node("City/Waterline")
	var counts := {}
	for block in game.get_node("Objects/StreetScenery").get_children():
		for dock in block.get_children():
			var kind: String = dock.scene_file_path.get_file().get_basename()
			if not ROUTES.has(kind):
				continue
			var route: Array = ROUTES[kind].duplicate()
			player.global_position = dock.to_global(route[0])
			if not traverse(player, dock, route.slice(1)):
				quit(1)
				return
			var hit := player.move_and_collide(EDGE[kind], true)
			if not hit or hit.get_collider() != water:
				push_error("Open water edge at %s" % dock.get_path())
				quit(1)
				return
			route.reverse()
			if not traverse(player, dock, route.slice(1)):
				quit(1)
				return
			counts[kind] = counts.get(kind, 0) + 1
	for kind in ROUTES:
		if counts.get(kind, 0) < MINIMUM_COUNT[kind]:
			push_error("Missing coastal placements for %s" % kind)
			quit(1)
			return
	print("Verified accessible docks and water boundaries: ", counts)
	quit()
