extends Node

const Neighborhoods := preload("res://world/main_island/neighborhoods.gd")
const PREFETCH := 400.0
const KEEP_MARGIN := 512.0
const MAX_REQUESTS := 4
const INSTALL_BUDGET_USEC := 2000

# Packed scenes can be read on workers. Their physics and lighting nodes must
# enter the live world on the main thread, a few placements at a time.
class Installation:
	var region: Rect2i
	var cell: Node
	var mounted: Array[Node] = []

var paths: Dictionary[Rect2i, String] = {}
var grid: Dictionary[Vector2i, Array] = {}
var active: Dictionary[Rect2i, Array] = {}
var requests: Dictionary[Rect2i, bool] = {}
var cell_size: float
var overhang: float
var _paints: Dictionary
var _game: Node2D
var _installing: Installation
var _settled_areas: Array[Rect2i] = []


# Move the authored block containers before Objects enters the tree. Lighting,
# ambience and vehicles then see the same hierarchy as the complete island.
func prepare(game: Node2D) -> void:
	_game = game
	_paints = get_meta(&"paints")
	cell_size = get_meta(&"cell_size")
	overhang = get_meta(&"overhang")
	for child in get_children():
		if child is InstancePlaceholder:
			var coords := String(child.name).split("_")
			var region := Rect2i(int(coords[1]), int(coords[2]), int(coords[3]), int(coords[4]))
			paths[region] = child.get_instance_path()
			for y in range(region.position.y, region.end.y):
				for x in range(region.position.x, region.end.x):
					var cell := Vector2i(x, y)
					if not grid.has(cell):
						grid[cell] = []
					grid[cell].append(region)
			child.free()
		else:
			var parent := game.get_node(NodePath(child.get_meta(&"mount_parent")))
			child.owner = null
			child.reparent(parent, false)
			parent.move_child(child, child.get_meta(&"mount_index"))
	process_priority = 100


func _process(_delta: float) -> void:
	update_view()


func update_view() -> void:
	var vp := get_viewport()
	var view := vp.get_canvas_transform().affine_inverse() * vp.get_visible_rect()
	var required := view.grow(overhang)
	var focus: CharacterBody2D = _game.car if _game._driving else _game.player
	var ahead := (focus.velocity * 1.5).limit_length(cell_size)
	var future := view
	var camera := vp.get_camera_2d()
	if camera == _game.camera:
		var zoom_ratio: float = maxf(1.0, camera.zoom.x / _game.camera.target_zoom())
		future = Rect2(view.get_center() - view.size * zoom_ratio * 0.5, view.size * zoom_ratio)
	var wanted := future.merge(Rect2(future.position + ahead, future.size)).grow(overhang + PREFETCH)
	var near_player := Rect2(focus.global_position, Vector2.ZERO).grow(overhang + 96.0)
	var retained := wanted.grow(KEEP_MARGIN)
	var areas: Array[Rect2i] = [
		_cell_rect(required), _cell_rect(near_player), _cell_rect(wanted), _cell_rect(retained)]
	if areas == _settled_areas:
		return
	_settled_areas.clear()
	var needed_cells := _regions(areas[0])
	needed_cells.merge(_regions(areas[1]))
	var wanted_cells := _regions(areas[2])
	wanted_cells.merge(needed_cells)
	if _installing and needed_cells.has(_installing.region):
		_install(_installing, 0)
		_installing = null
	for key: Rect2i in needed_cells:
		if not active.has(key):
			var job := _begin(key)
			if job:
				_install(job, 0)

	if _installing and not wanted_cells.has(_installing.region):
		_installing.cell.free()
		_unload(_installing.region)
		_installing = null
	var deadline := Time.get_ticks_usec() + INSTALL_BUDGET_USEC
	for key: Rect2i in requests.keys():
		var status := ResourceLoader.load_threaded_get_status(paths[key])
		if status == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			continue
		if not wanted_cells.has(key) or status != ResourceLoader.THREAD_LOAD_LOADED:
			# Drain obsolete requests even after a teleport or zoom reversal.
			ResourceLoader.load_threaded_get(paths[key])
			requests.erase(key)
		elif not _installing:
			_installing = _begin(key)
	if _installing and _install(_installing, deadline):
		_installing = null

	var pending: Array[Rect2i] = []
	for key: Rect2i in wanted_cells:
		if not active.has(key) and not requests.has(key):
			pending.append(key)
	var center := (future.get_center() + ahead) / cell_size
	pending.sort_custom(func(a: Rect2i, b: Rect2i):
		return Rect2(a).get_center().distance_squared_to(center) < Rect2(b).get_center().distance_squared_to(center))
	for key in pending:
		if requests.size() >= MAX_REQUESTS:
			break
		if ResourceLoader.load_threaded_request(paths[key], "PackedScene") == OK:
			requests[key] = true

	for key: Rect2i in active.keys():
		if not areas[3].intersects(key) and not areas[1].intersects(key):
			_unload(key)
			return
	if not _installing and requests.is_empty() and pending.is_empty():
		_settled_areas = areas


func _cell_rect(area: Rect2) -> Rect2i:
	var first := Vector2i((area.position / cell_size).floor())
	var end := Vector2i((area.end / cell_size).ceil())
	return Rect2i(first, end - first)


func _regions(area: Rect2i) -> Dictionary:
	var cells := {}
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var key := Vector2i(x, y)
			for region: Rect2i in grid.get(key, []):
				cells[region] = true
	return cells


func _begin(key: Rect2i) -> Installation:
	var scene: PackedScene
	if requests.erase(key):
		scene = ResourceLoader.load_threaded_get(paths[key])
	else:
		scene = load(paths[key])
	if not scene:
		push_error("Cannot load island cell %s" % key)
		return null
	var job := Installation.new()
	job.region = key
	job.cell = scene.instantiate()
	active[key] = job.mounted
	return job


func _install(job: Installation, deadline: int) -> bool:
	while job.cell.get_child_count():
		var group := job.cell.get_child(0)
		var block := _game.get_node(group.get_meta(&"target"))
		while group.get_child_count():
			var item := group.get_child(0)
			item.owner = null
			group.remove_child(item)
			if item.has_meta(&"paint_key"):
				item.set_meta(&"facade_paint", _paints[item.get_meta(&"paint_key")])
			# Preserve authored sibling order, including equal-depth Y-sort ties.
			var index := block.get_children().bsearch_custom(item, _before)
			block.add_child(item)
			block.move_child(item, index)
			if item.has_meta(&"facade_paint"):
				Neighborhoods.apply_paint(item)
			job.mounted.append(item)
			if deadline and Time.get_ticks_usec() >= deadline:
				return false
		group.free()
	job.cell.free()
	return true


func _before(a: Node, b: Node) -> bool:
	return a.get_meta(&"placement_order") < b.get_meta(&"placement_order")


func _unload(key: Rect2i) -> void:
	for item: Node in active[key]:
		item.free()
	active.erase(key)


func _exit_tree() -> void:
	if _installing:
		_installing.cell.free()
		_unload(_installing.region)
		_installing = null
	for key: Rect2i in requests:
		ResourceLoader.load_threaded_get(paths[key])
	requests.clear()
