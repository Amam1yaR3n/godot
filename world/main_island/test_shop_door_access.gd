extends "res://world/main_island/test_jewelry_shops.gd"
## Run with --headless --fixed-fps 60. Walk from the street-entry spawn using the indoor touch controller.
const Doors := preload("res://world/main_island/test_locked_shop_doors.gd")
const GRID_STEP := 4
const AISLE_RADIUS := 10.0
const PERSONAL_SPACE := 17.0
const FINAL_APPROACH := 14.0

var _space: PhysicsDirectSpaceState2D
var _query := PhysicsShapeQueryParameters2D.new()
var _staff := PackedVector2Array()


func _clear(point: Vector2) -> bool:
	for person in _staff:
		if person.distance_to(point) < PERSONAL_SPACE:
			return false
	_query.transform = Transform2D(0.0, point)
	return _space.intersect_shape(_query, 1).is_empty()


func _clear_segment(start: Vector2, end: Vector2) -> bool:
	var steps := maxi(1, ceili(start.distance_to(end) / 2.0))
	for i in range(steps + 1):
		if not _clear(start.lerp(end, float(i) / steps)):
			return false
	return true


func _route(room: Node2D, visitor: CharacterBody2D, door: Sprite2D, floor_outline: PackedVector2Array) -> PackedVector2Array:
	_space = visitor.get_world_2d().direct_space_state
	_query.collision_mask = visitor.collision_mask
	_query.exclude = [visitor.get_rid()]
	_staff.clear()
	for child in room.get_children():
		if child is CharacterRig and child != visitor and child.visible:
			_staff.append(child.position)

	var sill := door.transform * Vector2(door.get_rect().get_center().x, door.get_rect().end.y)
	var target := sill + Vector2.DOWN * FINAL_APPROACH
	# Raised skirting can project a few pixels in front of the painted sill.
	while not _clear(target) and target.y < sill.y + 21:
		target.y += 1
	var lead := target + Vector2.DOWN * FINAL_APPROACH
	if not _clear_segment(lead, target):
		return []
	var sightline := PhysicsRayQueryParameters2D.create(target, sill - Vector2.DOWN, _query.collision_mask, _query.exclude)
	var obstruction := _space.intersect_ray(sightline)
	if not obstruction.is_empty() and obstruction.position.y > sill.y + 9:
		return []

	var grid := AStarGrid2D.new()
	var bounds := Rect2(floor_outline[0], Vector2.ZERO)
	for point in floor_outline:
		bounds = bounds.expand(point)
	grid.region = Rect2i(Vector2i.ZERO, Vector2i((bounds.end / GRID_STEP).ceil()) + Vector2i.ONE)
	grid.cell_size = Vector2.ONE * GRID_STEP
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.update()
	for y in grid.region.size.y:
		for x in grid.region.size.x:
			var cell := Vector2i(x, y)
			var point := Vector2(cell) * GRID_STEP
			if not Geometry2D.is_point_in_polygon(point, floor_outline) or not _clear(point):
				grid.set_point_solid(cell)
	var start_cell := Vector2i((visitor.position / GRID_STEP).round())
	var end_cell := Vector2i((lead / GRID_STEP).round())
	if grid.is_point_solid(start_cell) or grid.is_point_solid(end_cell):
		return []
	var cells := grid.get_point_path(start_cell, end_cell)
	if cells.is_empty():
		return []
	cells.append(lead)
	var path := PackedVector2Array([visitor.position])
	var index := 0
	while index < cells.size() - 1:
		var next := cells.size() - 1
		while next > index and not _clear_segment(path[-1], cells[next]):
			next -= 1
		if next == index:
			return []
		path.append(cells[next])
		index = next
	path.append(target)
	return path


func _walk(shop, path: PackedVector2Array) -> bool:
	var step: float = shop.walk_speed / Engine.physics_ticks_per_second
	game.touch.move_finger = 0
	for target in path:
		var max_ticks := ceili(shop.visitor.position.distance_to(target) / step) + 12
		for tick in max_ticks:
			var delta: Vector2 = target - shop.visitor.position
			if delta.length() < 0.35:
				break
			game.touch.movement = delta.limit_length(step) / step
			await physics_frame
		if shop.visitor.position.distance_to(target) >= 0.35:
			return false
	return shop.visitor.facing == CharacterRig.Facing.BACK


func _run() -> void:
	var shape := CircleShape2D.new()
	shape.radius = AISLE_RADIUS
	_query.shape = shape
	game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	var entry = await approach(SITES.shell_gallery[0])
	if not check(entry != null, "Failed to enter the street shop"):
		quit(1)
		return
	var reached := 0
	for key: String in Doors.ShopShadows.FLOORS:
		if not Doors.WALL_ROWS.has(key.get_file()):
			continue
		entry.interior_scene = "res://buildings/" + key + ".tscn"
		game._show_shop(entry)
		await frames(4)
		var shop = game._shop
		var room: Node2D = shop.get_node("Room")
		for node in room.get_children():
			if node.name in Doors.DOOR_NAMES and node.visible:
				var floor_outline := PackedVector2Array(Doors.ShopShadows.FLOORS[key])
				var path := _route(room, shop.visitor, node, floor_outline)
				if check(not path.is_empty(), key + " has no clear approach to its door"):
					if check(await _walk(shop, path), key + " cannot walk up to its door"):
						reached += 1
				break
		game.touch.movement = Vector2.ZERO
		game.touch.move_finger = -1
		game._show_street()
		await frames(2)
	check(reached == Doors.WALL_ROWS.size(), "Reached %d of %d doors" % [reached, Doors.WALL_ROWS.size()])
	print("Walked to ", reached, " shop doors")
	game.queue_free()
	await process_frame
	# Give the audio mixer real time to release indoor and street ambience at fixed FPS.
	var deadline := Time.get_ticks_msec() + 450
	while Time.get_ticks_msec() < deadline:
		OS.delay_msec(10)
		await process_frame
	quit(1 if failed else 0)
