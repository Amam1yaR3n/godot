@tool
extends "res://characters/armed_character.gd"
## Police and security share the responder role used by the wanted system.

const UNIFORM_CACHE_LIMIT := 2
var _seated_build := false
var _defer_uniform := false
var _pending_uniform: Callable
var _pending_shirts: Array[Image] = []
var _pending_heads: Array[Image] = []
var _walk_ready := false
var _uniform_key: Array


func prepare_seated(stars: int, defer_uniform := false) -> void:
	_defer_uniform = defer_uniform
	_seated_build = true
	super.prepare_appearance(stars)
	_defer_uniform = false
	_seated_build = false


func prepare_appearance(stars := 0) -> void:
	super(stars)
	while advance_gait():
		pass


func _prepare_gait(shirts: Array[Image], heads: Array[Image]) -> void:
	if _seated_build:
		_pending_shirts = shirts
		_pending_heads = heads
	else:
		super(shirts, heads)


func finish_seated_uniform() -> bool:
	if not _pending_uniform.is_valid():
		return false
	_seated_build = true
	_pending_uniform.call()
	_pending_uniform = Callable()
	_seated_build = false
	return true


func advance_gait() -> bool:
	if finish_seated_uniform():
		return true
	if _pending_shirts.is_empty():
		return false
	if not _walk_ready:
		Wardrobe.apply_gait(self, _pending_shirts, _pending_heads)
		_walk_ready = true
	else:
		run_texture = Wardrobe.gait_sheet(_pending_shirts, _pending_heads, true)
		_pending_shirts.clear()
		_pending_heads.clear()
		_remember_uniform()
	return true


func needs_gait() -> bool:
	return _pending_uniform.is_valid() or not _pending_shirts.is_empty()


func _apply_uniform(build_index: int, face_index: int, colors: PackedColorArray, armor: PatrolArmor.Armor) -> void:
	if _defer_uniform:
		_pending_uniform = _apply_uniform.bind(build_index, face_index, colors, armor)
		return
	var parts: Texture2D = BUILDS[build_index].parts if uniform_parts.is_empty() else uniform_parts[build_index]
	var key := [parts.get_instance_id(), build_index, face_index, colors.slice(7, 13), armor_directory, armor.equipped]
	# Scope the two most recent outfits to their portrait sheet. Only immutable art is shared.
	var cache: Dictionary = portrait_sheet.get_meta(&"officer_uniforms", {})
	if cache.has(key):
		var outfit: Dictionary = cache[key]
		cache.erase(key)
		cache[key] = outfit
		uniform_image = outfit.image
		fall_parts_texture = outfit.parts
		hand_texture = outfit.hand
		walk_texture = outfit.walk
		run_texture = outfit.run
		front_texture = outfit.front
		back_texture = outfit.back
		side_texture = outfit.side
		body_offset = outfit.offset
		return
	_uniform_key = key
	super(build_index, face_index, colors, armor)
	if not needs_gait():
		_remember_uniform()


func _remember_uniform() -> void:
	var cache: Dictionary = portrait_sheet.get_meta(&"officer_uniforms", {})
	if not cache.has(_uniform_key) and cache.size() >= UNIFORM_CACHE_LIMIT:
		cache.erase(cache.keys()[0])
	cache[_uniform_key] = {"image": uniform_image, "parts": fall_parts_texture, "hand": hand_texture,
		"walk": walk_texture, "run": run_texture, "front": front_texture, "back": back_texture,
		"side": side_texture, "offset": body_offset}
	portrait_sheet.set_meta(&"officer_uniforms", cache)
