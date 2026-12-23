extends Node

const AppearanceBudget := preload("res://world/main_island/appearance_budget.gd")
const BodyPaint := preload("res://vehicles/body_paint.gd")
const PropBreakage := preload("res://street_props/vehicle_breakage.gd")
const Neighborhoods := preload("res://world/main_island/neighborhoods.gd")
const PREFETCH := 400.0
const KEEP_MARGIN := 512.0
const MAX_REQUESTS := 4
const PRIORITY_TILE := 64
const RETIRE_BUDGET_USEC := 450
const INSTALL_BUDGET_USEC := 1600
const MOBILE_INSTALL_USEC := 650
const REPAIR_DELAY := 180.0

class Installation:
	var cell: Node
	var interrupted := false
	var mounted: Array[Node]
	var reuse_survivors := false
	var repair_on_return := false

class Region:
	var core_bounds := Rect2()
	var core: PackedScene
	var detail_bounds := Rect2()
	var detail_path := ""
	var repair_after := INF
	var repair_on_return := false
	var retiring := false
	var prefetched := Rect2i()
	var core_ready := false
	var detail_ready := false
	var core_job: Installation
	var detail_job: Installation
	var mounted: Array[Node] = []

var regions: Dictionary[Rect2i, Region] = {}
var grid: Dictionary[Vector2i, Array] = {}
var active: Dictionary[Rect2i, Region] = {}
var requests: Dictionary[Rect2i, bool] = {}
var cell_size: float
var overhang: float
var _mobile := OS.has_feature("web") and "--mobile-web-budget" in OS.get_cmdline_user_args()
var _next_prefetch_us := 0
var _last_focus := Vector2.INF
var _play_seconds := 0.0
var _paints: Dictionary
var _game: Node2D
var _settled_areas: Array[Rect2i] = []
var _last_areas: Array[Rect2i] = []
var _needed: Dictionary
var _wanted: Dictionary
var _ordered: Array


func _region(coords: String) -> Region:
	var fields := coords.split("_")
	var key := Rect2i(int(fields[0]), int(fields[1]), int(fields[2]), int(fields[3]))
	if not regions.has(key):
		regions[key] = Region.new()
		for y in range(key.position.y, key.end.y):
			for x in range(key.position.x, key.end.x):
				var cell := Vector2i(x, y)
				if not grid.has(cell):
					grid[cell] = []
				grid[cell].append(key)
	return regions[key]


func prepare(game: Node2D) -> void:
	_game = game
	_paints = get_meta(&"paints")
	cell_size = get_meta(&"cell_size")
	overhang = get_meta(&"overhang")
	var core: Dictionary = get_meta(&"core_scenes")
	var coverage: Dictionary = get_meta(&"core_areas", {})
	for coords: String in core:
		var region := _region(coords)
		region.core = core[coords]
		region.core_bounds = coverage.get(coords, Rect2())
	var detail_areas: Dictionary = get_meta(&"detail_areas", {})
	for child in get_children():
		if child is InstancePlaceholder:
			var coords := String(child.name).trim_prefix("Detail_")
			var region := _region(coords)
			region.detail_path = child.get_instance_path()
			region.detail_bounds = detail_areas.get(coords, Rect2())
			child.free()
		else:
			var parent := game.get_node(NodePath(child.get_meta(&"mount_parent")))
			child.owner = null
			child.reparent(parent, false)
			parent.move_child(child, child.get_meta(&"mount_index"))
	process_priority = 100


func _process(delta: float) -> void:
	_play_seconds += delta
	update_view()


## Returns true when the visible scenery and its prefetch area have settled.
func update_view() -> bool:
	var vp := get_viewport()
	var focus: CharacterBody2D = _game.car if _game._driving else _game.player
	if AppearanceBudget.limited:
		# Snap teleports before querying the camera. Otherwise interpolation
		# streams the intervening districts and retains the old view for a tick.
		if _last_focus.distance_squared_to(focus.global_position) > 128.0 * 128.0:
			if focus != _game.player:
				focus.reset_physics_interpolation()
			_game.player.reset_physics_interpolation()
			_game.camera.force_update_scroll()
		_last_focus = focus.global_position
	var view := vp.get_canvas_transform().affine_inverse() * vp.get_visible_rect()
	# At top speed the slow-device window still covers more than 2 s of travel.
	var lookahead := 1.1 if AppearanceBudget.limited else 1.5
	var ahead := (focus.velocity * lookahead).limit_length(cell_size)
	var future := view
	var camera := vp.get_camera_2d()
	if camera == _game.camera:
		var zoom_ratio: float = maxf(1.0, camera.zoom.x / _game.camera.target_zoom())
		future = Rect2(view.get_center() - view.size * zoom_ratio * 0.5, view.size * zoom_ratio)
	var prefetch := future.merge(Rect2(future.position + ahead, future.size)).grow(PREFETCH)
	var wanted := prefetch.grow(overhang)
	var contact_area := Rect2(focus.global_position, Vector2.ZERO).grow(96.0)
	var near_player := contact_area.grow(overhang)
	# Snap outward so motion inside a 64-unit tile needs no new urgency scan.
	var visible_tiles := _cell_rect(view.grow(1), PRIORITY_TILE)
	var focus_tiles := _cell_rect(contact_area, PRIORITY_TILE)
	var areas: Array[Rect2i] = [_cell_rect(view.grow(overhang)), _cell_rect(near_player),
		_cell_rect(wanted), _cell_rect(wanted.grow(256.0 if AppearanceBudget.limited else KEEP_MARGIN)), visible_tiles, focus_tiles]
	var prefetch_tiles := Rect2i()
	if _mobile:
		# Give installation several frames to finish a strip before considering
		# another one. The visible/contact checks above stay on the fine grid.
		prefetch_tiles = _cell_rect(prefetch, PRIORITY_TILE * 2)
		prefetch_tiles = Rect2i(prefetch_tiles.position * 2, prefetch_tiles.size * 2)
		areas.append(prefetch_tiles)
	if areas == _settled_areas:
		return true
	var changed := areas != _last_areas
	var urgent := _last_areas.is_empty() or areas[4] != _last_areas[4] or areas[5] != _last_areas[5]
	# Crossing a 64-unit urgency tile does not change the 1024-unit region sets.
	var regions_changed := (_last_areas.is_empty() or areas[0] != _last_areas[0]
			or areas[1] != _last_areas[1] or areas[2] != _last_areas[2])
	if changed:
		_settled_areas.clear()
		_last_areas = areas
	if regions_changed:
		_needed = _regions(areas[0])
		_needed.merge(_regions(areas[1]))
		_wanted = _regions(areas[2])
		_wanted.merge(_needed)
		_ordered = _wanted.keys()
		var center := (future.get_center() + ahead) / cell_size
		_ordered.sort_custom(func(a: Rect2i, b: Rect2i):
			if _needed.has(a) != _needed.has(b):
				return _needed.has(a)
			return Rect2(a).get_center().distance_squared_to(center) < Rect2(b).get_center().distance_squared_to(center))

	var deadline := Time.get_ticks_usec() + (MOBILE_INSTALL_USEC if _mobile else INSTALL_BUDGET_USEC)
	# Never wait for a decoration read to establish the playfield.
	if urgent or regions_changed:
		var visible := Rect2(visible_tiles.position * PRIORITY_TILE, visible_tiles.size * PRIORITY_TILE)
		var contact := Rect2(focus_tiles.position * PRIORITY_TILE, focus_tiles.size * PRIORITY_TILE)
		for key: Rect2i in _needed:
			var region := regions[key]
			if _mobile and region.prefetched.encloses(visible_tiles) and region.prefetched.encloses(focus_tiles):
				continue
			_mount_core(key, 0, visible, contact)
	if _mobile:
		var now := Time.get_ticks_usec()
		if AppearanceBudget.limited and (not AppearanceBudget.background_slot() or not AppearanceBudget.available()):
			return false
		if now < _next_prefetch_us:
			return false
		_next_prefetch_us = now + 24000
	var retiring := false
	var retire_deadline := mini(deadline, Time.get_ticks_usec() + RETIRE_BUDGET_USEC)
	for key: Rect2i in active.keys():
		if not areas[3].intersects(key) and not areas[1].intersects(key):
			retiring = true
			if Time.get_ticks_usec() >= retire_deadline:
				break
			_unload(key, retire_deadline)
	# Spend the remaining budget on the predicted playfield before reading scenery.
	var pending := false
	var prefetch_bounds := Rect2(prefetch_tiles.position * PRIORITY_TILE, prefetch_tiles.size * PRIORITY_TILE)
	for key: Rect2i in _ordered:
		var region := regions[key]
		if region.core_ready or (_mobile and region.prefetched == prefetch_tiles):
			continue
		if Time.get_ticks_usec() >= deadline:
			pending = true
			break
		_mount_core(key, deadline, prefetch_bounds)
		if _mobile and (not region.core_job or not region.core_job.interrupted):
			region.prefetched = prefetch_tiles
		elif not region.core_ready:
			pending = true
	for key: Rect2i in requests.keys():
		var region := regions[key]
		var status := ResourceLoader.load_threaded_get_status(region.detail_path)
		if status == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			continue
		if _wanted.has(key) and Time.get_ticks_usec() >= deadline:
			continue
		var scene := ResourceLoader.load_threaded_get(region.detail_path) as PackedScene
		requests.erase(key)
		if _wanted.has(key) and scene:
			_activate(key)
			region.detail_job = _begin(scene, region)

	for key: Rect2i in _ordered:
		var region := regions[key]
		if region.detail_ready or region.detail_path.is_empty():
			continue
		if _mobile and region.detail_bounds.has_area() and not prefetch_bounds.intersects(region.detail_bounds, true):
			continue
		if Time.get_ticks_usec() >= deadline:
			pending = true
			break
		if region.detail_job:
			if _install(region.detail_job, deadline):
				region.detail_job = null
				region.detail_ready = true
		if not region.detail_ready:
			# Web exports without threads can do the read inside the request.
			if Time.get_ticks_usec() < deadline and not region.detail_job and not requests.has(key) and requests.size() < MAX_REQUESTS:
				if ResourceLoader.load_threaded_request(region.detail_path, "PackedScene") == OK:
					requests[key] = true
			pending = true
	if not pending and not retiring and requests.is_empty():
		_settled_areas = areas
		return true
	return false


func _activate(key: Rect2i) -> Region:
	var region := regions[key]
	if not active.has(key):
		region.repair_on_return = _play_seconds >= region.repair_after
		active[key] = region
	return region


func _mount_core(key: Rect2i, deadline: int, visible := Rect2(), contact := Rect2()) -> void:
	var region := _activate(key)
	if region.core_ready:
		return
	if region.core:
		if visible.has_area() and region.core_bounds.has_area() and not region.core_bounds.intersects(visible, true) and not region.core_bounds.intersects(contact, true):
			if region.core_job:
				region.core_job.interrupted = false
			return
		if not region.core_job:
			region.core_job = _begin(region.core, region)
		if not _install(region.core_job, deadline, visible, contact):
			return
		region.core_job = null
	region.core_ready = true


func _begin(scene: PackedScene, region: Region) -> Installation:
	var job := Installation.new()
	job.cell = scene.instantiate()
	job.mounted = region.mounted
	job.reuse_survivors = region.retiring
	job.repair_on_return = region.repair_on_return
	return job


func _cell_rect(area: Rect2, size := 0.0) -> Rect2i:
	if size == 0:
		size = cell_size
	var first := Vector2i((area.position / size).floor())
	var end := Vector2i((area.end / size).ceil())
	return Rect2i(first, end - first)


func _regions(area: Rect2i) -> Dictionary:
	var cells := {}
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var key := Vector2i(x, y)
			for region: Rect2i in grid.get(key, []):
				cells[region] = true
	return cells


func _install(job: Installation, deadline: int, visible := Rect2(), contact := Rect2()) -> bool:
	job.interrupted = false
	for group in job.cell.get_children():
		if visible.has_area():
			var coverage: Rect2 = group.get_meta(&"coverage")
			if not coverage.intersects(visible, true) and not coverage.intersects(contact, true):
				continue
		var target: NodePath = group.get_meta(&"target")
		var block: Node
		if target.get_name(0) == &"City":
			block = _game.get_node("City/Terrain").get_node(target.slice(1))
		else:
			block = _game.get_node(target)
		var remaining := 0
		while remaining < group.get_child_count():
			var item := group.get_child(remaining)
			if visible.has_area() and item.has_meta(&"placement_bounds"):
				var bounds: Rect2 = item.get_meta(&"placement_bounds")
				if not bounds.intersects(visible, true) and not bounds.intersects(contact, true):
					remaining += 1
					continue
			if job.reuse_survivors and block.has_node(NodePath(item.name)):
				item.free()
				if deadline and Time.get_ticks_usec() >= deadline:
					job.interrupted = true
					return false
				continue
			item = _mount_item(job, block, item)
			if item and block.has_meta(&"broken_placements"):
				_revisit(job, block, target, item)
			if item and item.has_meta(&"facade_paint"):
				Neighborhoods.apply_paint(item)
			if deadline and Time.get_ticks_usec() >= deadline:
				job.interrupted = true
				return false
		if group.get_child_count() == 0:
			group.free()
	if job.cell.get_child_count():
		return false
	job.cell.free()
	return true


func _mount_item(job: Installation, block: Node, item: Node) -> Node:
	# A destroyed placement is owned by its wreck timer, even across region reloads.
	var health := -1
	if block.has_meta(&"vehicle_health"):
		health = block.get_meta(&"vehicle_health").get(item.name, -1)
		if health == 0:
			item.free()
			return null
	item.owner = null
	item.get_parent().remove_child(item)
	if item.has_meta(&"core_instance"):
		var scene: PackedScene = item.get_meta(&"core_instance")
		var prop := scene.instantiate() as Node2D
		prop.name = item.name
		prop.position = item.position if item is Node2D else item.get_meta(&"placement_position")
		for key in item.get_meta_list():
			if key != &"core_instance" and key != &"placement_position":
				prop.set_meta(key, item.get_meta(key))
		item.free()
		item = prop
	if item.has_meta(&"paint_key"):
		item.set_meta(&"facade_paint", _paints[item.get_meta(&"paint_key")])
	var index := _insertion_index(block, item.get_meta(&"placement_order"))
	block.add_child(item)
	if item.has_node(^"Condition"):
		var mounted := job.mounted
		item.get_node("Condition").destroyed.connect(func(): mounted.erase(item), CONNECT_ONE_SHOT)
		if block.has_meta(&"vehicle_finishes"):
			var finishes: Dictionary = block.get_meta(&"vehicle_finishes")
			if finishes.has(item.name):
				BodyPaint.apply(item, finishes[item.name])
		if health > 0:
			item.get_node("Condition").restore(health)
	if item.get_index() != index:
		block.move_child(item, index)
	job.mounted.append(item)
	return item


func _revisit(job: Installation, block: Node, target: NodePath, item: Node) -> void:
	var broken: Dictionary = block.get_meta(&"broken_placements")
	if not broken.has(item.name):
		return
	if not job.repair_on_return or not PropBreakage.repair_space_clear(item, broken[item.name]):
		PropBreakage.restore(item, broken)
		return

	var links: Dictionary = block.get_meta(&"repair_links", {})
	var members: Dictionary = links.get(item.name, {})
	var fresh: Array[Node] = [item]
	var clear := true
	for member: StringName in members:
		if member == item.name:
			continue
		# A live member may already have been seen in its damaged pose this visit.
		if block.has_node(NodePath(member)) or members[member] == null:
			clear = false
			break
		var peer := _mount_repair_peer(members[member], target, block, member)
		if not peer:
			clear = false
			break
		fresh.append(peer)
		if not PropBreakage.repair_space_clear(peer, broken[member]):
			clear = false
			break
	for placement in fresh:
		if clear:
			broken.erase(placement.name)
			links.erase(placement.name)
		else:
			PropBreakage.restore(placement, broken)
		if placement != item and placement.has_meta(&"facade_paint"):
			Neighborhoods.apply_paint(placement)
	if broken.is_empty():
		block.remove_meta(&"broken_placements")
	if links.is_empty() and block.has_meta(&"repair_links"):
		block.remove_meta(&"repair_links")


# Pull just the connected placement from its normal core job so both ends of
# a cable can be checked and committed before rendering or physics resumes.
func _mount_repair_peer(key: Rect2i, target: NodePath, block: Node, member: StringName) -> Node:
	var region := regions[key]
	if not active.has(key) and _play_seconds < region.repair_after:
		return null
	_activate(key)
	if not region.repair_on_return or not region.core or region.core_ready:
		return null
	if not region.core_job:
		region.core_job = _begin(region.core, region)
	for group in region.core_job.cell.get_children():
		if group.get_meta(&"target") == target:
			var peer := group.get_node_or_null(NodePath(member))
			if peer:
				return _mount_item(region.core_job, block, peer)
	return null


func _insertion_index(block: Node, order: int) -> int:
	var lo := 0
	var hi := block.get_child_count()
	if hi and int(block.get_child(hi - 1).get_meta(&"placement_order")) < order:
		return hi
	while lo < hi:
		var mid := (lo + hi) >> 1
		if int(block.get_child(mid).get_meta(&"placement_order")) < order:
			lo = mid + 1
		else:
			hi = mid
	return lo


func _unload(key: Rect2i, deadline: int) -> void:
	var region := regions[key]
	for job: Installation in [region.core_job, region.detail_job]:
		if job:
			job.cell.free()
	region.core_job = null
	region.detail_job = null
	region.prefetched = Rect2i()
	region.core_ready = false
	region.detail_ready = false
	region.retiring = true
	region.repair_on_return = false
	while not region.mounted.is_empty():
		var item: Node = region.mounted.pop_back()
		var block := item.get_parent()
		if block.has_meta(&"repair_links"):
			var links: Dictionary = block.get_meta(&"repair_links")
			if links.has(item.name):
				links[item.name][item.name] = key
		item.free()
		if Time.get_ticks_usec() >= deadline:
			return
	region.retiring = false
	region.repair_after = _play_seconds + REPAIR_DELAY
	active.erase(key)


func _exit_tree() -> void:
	for region in regions.values():
		for job: Installation in [region.core_job, region.detail_job]:
			if job:
				job.cell.free()
	for key in requests:
		ResourceLoader.load_threaded_get(regions[key].detail_path)
	requests.clear()
