extends Node2D

const AppearanceBudget := preload("res://world/main_island/appearance_budget.gd")
const Pixels := preload("res://characters/occlusion_pixels.gd")
const FollowCamera := preload("res://world/follow_camera.gd")
const VisibleDriver := preload("res://vehicles/visible_driver.gd")
const FADED_OPACITY := 0.18
const FADE_SECONDS := 0.18
const RESTORE_SECONDS := 0.24

@export var follow_camera: FollowCamera

class Part:
	var art: Node2D
	var object: Node2D
	var sort_anchor: Node2D
	var bounds_dirty := true
	var local_bounds := Rect2()
	var placement := Rect2()

	func invalidate_bounds() -> void:
		bounds_dirty = true

var _mobile := OS.has_feature("web") and "--mobile-web-budget" in OS.get_cmdline_user_args()
var _last_check_us := 0
var _blockers := {}

var subject: Node2D
var subject_sprites: Array[Sprite2D] = []
var pixels := Pixels.new()
var registered: Dictionary[Node2D, Part] = {}
var on_screen: Dictionary[Node2D, Part] = {}
# Only override the renderer; the scene keeps its authored modulation for the coverage test.
var fade_progress: Dictionary[Node2D, float] = {}
@onready var rig := get_parent() as CharacterRig
@onready var scope := rig.get_parent() as Node2D


func _ready() -> void:
	get_tree().node_added.connect(_register)
	get_tree().node_removed.connect(_remove)
	for art in scope.find_children("*", "Node2D", true, false):
		_register(art)
	RenderingServer.frame_pre_draw.connect(_update)


func _exit_tree() -> void:
	RenderingServer.frame_pre_draw.disconnect(_update)
	get_tree().node_added.disconnect(_register)
	get_tree().node_removed.disconnect(_remove)
	for object in fade_progress:
		RenderingServer.canvas_item_set_modulate(object.get_canvas_item(), object.modulate)
	fade_progress.clear()
	for art in registered:
		_disconnect_bounds(registered[art])
		RenderingServer.canvas_item_set_visibility_notifier(art.get_canvas_item(), false, Rect2(), Callable(), Callable())


func _register(node: Node) -> void:
	if not (node is Sprite2D or node is AnimatedSprite2D or node is Polygon2D or node is TileMapLayer):
		return
	if not scope.is_ancestor_of(node) or registered.has(node):
		return
	var part := Part.new()
	part.art = node
	part.sort_anchor = node
	var item := part.art
	while item != scope:
		if item is CharacterRig:
			return
		# The outer placed scene owns its sign, moving door and other nested art.
		if item.has_meta(&"placement_order") or (not item.scene_file_path.is_empty()
				and not item.scene_file_path.begins_with("res://world/")):
			part.object = item
		var parent := item.get_parent() as Node2D
		if not parent:
			return
		if parent != scope and not parent.y_sort_enabled:
			part.sort_anchor = parent
		if parent == scope and (item is Sprite2D or item is PhysicsBody2D):
			part.object = item
		item = parent
	if not part.object:
		part.object = part.sort_anchor
	# Streamed static assemblies already include all child poses in their baked bounds.
	if _mobile and not part.object is CharacterBody2D:
		part.placement = part.object.get_meta(&"placement_bounds", Rect2())
	registered[part.art] = part
	if node is TileMapLayer:
		node.changed.connect(part.invalidate_bounds)
	elif node is Polygon2D or node is Sprite2D:
		node.item_rect_changed.connect(part.invalidate_bounds)
	# Godot culls against the drawable's own bounds as it moves, animates or streams.
	RenderingServer.canvas_item_set_visibility_notifier(part.art.get_canvas_item(), true, Rect2(),
			func(): on_screen[part.art] = part, func(): on_screen.erase(part.art))


func _remove(node: Node) -> void:
	if node is Node2D:
		on_screen.erase(node)
		_blockers.erase(node)
		var part := registered.get(node) as Part
		if part:
			_disconnect_bounds(part)
		if registered.erase(node):
			RenderingServer.canvas_item_set_visibility_notifier(node.get_canvas_item(), false, Rect2(), Callable(), Callable())
		if fade_progress.erase(node):
			RenderingServer.canvas_item_set_modulate(node.get_canvas_item(), node.modulate)


func _disconnect_bounds(part: Part) -> void:
	if part.art is TileMapLayer:
		part.art.changed.disconnect(part.invalidate_bounds)
	elif part.art is Polygon2D or part.art is Sprite2D:
		part.art.item_rect_changed.disconnect(part.invalidate_bounds)


func _depth(item: CanvasItem) -> int:
	var z := item.z_index
	while item.z_as_relative and item.get_parent() is CanvasItem:
		item = item.get_parent() as CanvasItem
		z += item.z_index
	return z


func _opaque(art: CanvasItem) -> bool:
	if art.self_modulate.a < 1.0:
		return false
	var item := art
	while item and item != scope:
		if item.modulate.a < 1.0:
			return false
		item = item.get_parent() as CanvasItem
	return true


func _track_subject(next: Node2D) -> void:
	subject = next
	subject_sprites.clear()
	var person := rig
	if subject is VehicleChassis:
		subject_sprites.append(subject.sprite)
		var view: Node = subject.driver_view
		if view is Sprite2D:
			subject_sprites.append(view)
		var rider := view as VisibleDriver
		if not rider:
			return
		person = rider.rig
		subject_sprites.append(rider.cover)
	subject_sprites.append(person.body)
	subject_sprites.append_array(person.hands)


func _update() -> void:
	var vehicle := follow_camera.vehicle if follow_camera else null
	var current: Node2D = vehicle if vehicle else rig
	var changed := subject != current
	if changed:
		_track_subject(current)
	# The walking rig, which hosts this effect, is hidden while driving.
	if not visible or not subject.is_visible_in_tree():
		_blockers.clear()
		_last_check_us = 0
		_apply(_blockers)
		return
	var now := Time.get_ticks_usec()
	var interval := 32000
	if AppearanceBudget.limited:
		interval = 48000 if AppearanceBudget.background_slot() else 80000
	if _mobile and not changed and now - _last_check_us < interval:
		_apply(_blockers)
		return
	_last_check_us = now
	_blockers.clear()
	_find_blockers(vehicle)
	_apply(_blockers)


func _find_blockers(vehicle: Node2D) -> void:
	var project := get_viewport().get_stretch_transform() * subject.get_canvas_transform()
	var bounds := Rect2()
	for sprite in subject_sprites:
		if sprite.texture and sprite.is_visible_in_tree():
			var rect := project * sprite.global_transform * sprite.get_rect()
			bounds = bounds.merge(rect) if bounds.has_area() else rect
	var target := Rect2(Vector2.ZERO, get_viewport().get_texture().get_size())
	if not bounds.intersects(target):
		return
	var world_bounds := project.affine_inverse() * bounds.grow(1.0)
	var z := _depth(subject)
	var candidates: Array[Part] = []
	var covers: Array[Rect2] = []
	var sprites: Array[Sprite2D] = []
	for art: Node2D in on_screen:
		var part := on_screen[art]
		if part.placement.has_area() and not part.placement.intersects(world_bounds):
			continue
		if not art.is_visible_in_tree():
			continue
		var pose := project * art.global_transform
		if part.bounds_dirty or art is AnimatedSprite2D:
			part.local_bounds = _local_bounds(art)
			part.bounds_dirty = false
		var projected := pose * part.local_bounds
		if not projected.intersects(bounds):
			continue
		if vehicle and vehicle.is_ancestor_of(art):
			continue
		var depth := _depth(art)
		var anchor := part.sort_anchor
		var in_front := anchor.global_position.y > subject.global_position.y or (
				anchor.global_position.y == subject.global_position.y and anchor.is_greater_than(subject))
		if depth < z or (depth == z and not in_front):
			continue
		if _opaque(art):
			candidates.append(part)
			covers.append(projected.grow(1))
			sprites.append(art as Sprite2D)
	if candidates.is_empty():
		return

	var body: Sprite2D = vehicle.sprite if vehicle is VehicleChassis else rig.body
	if body.texture and body.is_visible_in_tree() and pixels.has_exposed_pixel(body, project, covers, sprites):
		return

	var first := Vector2i(bounds.position.floor())
	pixels.begin(Rect2i(first, Vector2i(bounds.end.ceil()) - first))
	for sprite in subject_sprites:
		if sprite.is_visible_in_tree():
			pixels.sprite(sprite, project * sprite.global_transform)
	pixels.finish_pose()
	for part in candidates:
		pixels.hit = _blockers.has(part.object)
		_draw_part(part.art, project * part.art.global_transform)
		if pixels.hit:
			_blockers[part.object] = true
	if pixels.painted.get_used_rect().has_area():
		_blockers.clear()


func _apply(blockers: Dictionary) -> void:
	for object: Node2D in blockers:
		if not fade_progress.has(object):
			fade_progress[object] = 0.0

	var delta := get_process_delta_time()
	for object: Node2D in fade_progress.keys():
		var covered := blockers.has(object)
		var duration := FADE_SECONDS if covered else RESTORE_SECONDS
		var progress := move_toward(fade_progress[object], 1.0 if covered else 0.0, delta / duration)
		var tint := object.modulate
		tint.a *= lerpf(1.0, FADED_OPACITY, smoothstep(0.0, 1.0, progress))
		RenderingServer.canvas_item_set_modulate(object.get_canvas_item(), tint)
		if progress == 0.0:
			fade_progress.erase(object)
		else:
			fade_progress[object] = progress


func _local_bounds(art: Node2D) -> Rect2:
	if art is Sprite2D:
		return art.get_rect()
	if art is Polygon2D:
		var points: PackedVector2Array = art.polygon
		if points.is_empty():
			return Rect2()
		var bounds := Rect2(points[0], Vector2.ZERO)
		for point in points:
			bounds = bounds.expand(point)
		return Rect2(bounds.position + art.offset, bounds.size)
	if art is AnimatedSprite2D:
		var texture := _frame_texture(art)
		if not texture:
			return Rect2()
		var start: Vector2 = art.offset
		if art.centered:
			start -= texture.get_size() * 0.5
		return Rect2(start, texture.get_size())
	# Atlas tiles can overhang their logical cells (lamps, signs, street furniture).
	var bounds := Rect2()
	if art.tile_set:
		for cell: Vector2i in art.get_used_cells():
			var data: TileData = art.get_cell_tile_data(cell)
			if data:
				var atlas := art.tile_set.get_source(art.get_cell_source_id(cell)) as TileSetAtlasSource
				var source := atlas.get_tile_texture_region(art.get_cell_atlas_coords(cell))
				var size := Vector2(source.size)
				var flags: int = art.get_cell_alternative_tile(cell)
				if data.transpose != bool(flags & TileSetAtlasSource.TRANSFORM_TRANSPOSE):
					size = Vector2(size.y, size.x)
				var tile := Rect2(art.map_to_local(cell) - Vector2(data.texture_origin) - size * 0.5, size)
				bounds = bounds.merge(tile) if bounds.has_area() else tile
	return bounds


func _frame_texture(art: AnimatedSprite2D) -> Texture2D:
	return art.sprite_frames.get_frame_texture(art.animation, art.frame) if art.sprite_frames else null


func _draw_part(art: Node2D, pose: Transform2D) -> void:
	if art is Sprite2D:
		pixels.sprite(art, pose)
	elif art is AnimatedSprite2D:
		var texture := _frame_texture(art)
		if texture:
			pixels.texture_rect(texture, Rect2(Vector2.ZERO, texture.get_size()), _local_bounds(art), pose, art.flip_h, art.flip_v)
	elif art is Polygon2D:
		if art.color.a >= 1:
			pixels.polygon(pose.translated_local(art.offset) * art.polygon)
	elif art is TileMapLayer and art.enabled and art.tile_set:
		for cell: Vector2i in art.get_used_cells():
			var data: TileData = art.get_cell_tile_data(cell)
			if not data or data.modulate.a < 1:
				continue
			var atlas := art.tile_set.get_source(art.get_cell_source_id(cell)) as TileSetAtlasSource
			var source := Rect2(atlas.get_tile_texture_region(art.get_cell_atlas_coords(cell)))
			var tile_pose := pose.translated_local(art.map_to_local(cell) - Vector2(data.texture_origin))
			var flags: int = art.get_cell_alternative_tile(cell)
			if data.transpose != bool(flags & TileSetAtlasSource.TRANSFORM_TRANSPOSE):
				tile_pose = tile_pose * Transform2D(Vector2.DOWN, Vector2.RIGHT, Vector2.ZERO)
			pixels.texture_rect(atlas.texture, source, Rect2(-source.size * 0.5, source.size), tile_pose,
					data.flip_h != bool(flags & TileSetAtlasSource.TRANSFORM_FLIP_H),
					data.flip_v != bool(flags & TileSetAtlasSource.TRANSFORM_FLIP_V))
