@tool
extends "res://characters/npc_weapon_rig.gd"

const PatrolArmor := preload("res://characters/police/patrol_armor.gd")
const Wardrobe := preload("res://characters/crowd/wardrobe.gd")
const Appearance := preload("res://characters/crowd/resident_appearance.gd")
const PORTRAITS := preload("res://characters/police/portraits.png")
const BUILDS := [
	{ "parts": preload("res://characters/police/lean/fall_parts.png"), "hand": Vector2(23, -16), "size": 8,
		"stride": 36.0, "sun": 1.90, "contact": 1.00 },
	{ "parts": preload("res://characters/police/stocky/fall_parts.png"), "hand": Vector2(34, -12), "size": 9,
		"stride": 30.0, "sun": 1.65, "contact": 1.50 },
	{ "parts": preload("res://characters/police/broad/fall_parts.png"), "hand": Vector2(33, -16), "size": 9,
		"stride": 34.0, "sun": 1.82, "contact": 1.43 },
]

## Zero rolls a new appearance on spawn. A nonzero seed reproduces the same appearance.
@export var appearance_seed := 0
@export_storage var editor_build := 0
@export_storage var fixed_equipment_rank := -1
@export_storage var portrait_sheet: Texture2D = PORTRAITS
@export_storage var uniform_parts: Array[Texture2D] = []
@export_storage var armor_directory := "res://characters/police/armor"
var _spawned := false
var uniform_image: Image


static func _source_image(source: Texture2D) -> Image:
	if not source.has_meta(&"uniform_source_image"):
		source.set_meta(&"uniform_source_image", source.get_image())
	return source.get_meta(&"uniform_source_image")


func _enter_tree() -> void:
	if Engine.is_editor_hint():
		_fit_build(editor_build)
	else:
		prepare_appearance()


func equipment_rank(stars: int) -> int:
	return clampi(stars if fixed_equipment_rank < 0 else fixed_equipment_rank, 0, Weapons.LOADOUTS.size() - 1)


# Also used by an occupied cruiser before this same actor enters the street.
func prepare_appearance(stars := 0) -> void:
	if _spawned:
		return
	_spawned = true
	if appearance_seed == 0:
		appearance_seed = randi_range(1, 2147483647)
	var rng := RandomNumberGenerator.new()
	rng.seed = appearance_seed
	var build_index := rng.randi_range(0, BUILDS.size() - 1)
	var face_index := rng.randi_range(0, floori(portrait_sheet.get_height() / 32.0) - 1)
	var look := Appearance.new().resolve(appearance_seed)
	combat = $Combat as Combat
	var rank := equipment_rank(stars)
	var kit: Dictionary = Weapons.LOADOUTS[rank]
	combat.carried_ammo_kind = Guns.GUNS[Weapons.gun_for(rank, appearance_seed)].ammo
	if not combat.armor:
		combat.armor = PatrolArmor.issue(kit.armor)
	_apply_uniform(build_index, face_index, Wardrobe.colors(look), combat.armor)
	_fit_build(build_index)


func _fit_build(build_index: int) -> void:
	var build: Dictionary = BUILDS[build_index]
	front_hand_offset = build.hand
	side_hand_offset = Vector2(-2, front_hand_offset.y)
	stride_length = build.stride
	run_stride_length = stride_length * 1.5
	$SunShadow.scale = Vector2.ONE * float(build.sun)
	$ContactShadow.scale = Vector2(build.contact, 0.94)


func _dress_uniform(atlas: Image, armor: PatrolArmor.Armor, build_index: int) -> void:
	PatrolArmor.dress(atlas, armor, build_index, armor_directory)


func _apply_uniform(build_index: int, face_index: int, colors: PackedColorArray, armor: PatrolArmor.Armor) -> void:
	var build: Dictionary = BUILDS[build_index]
	var parts: Texture2D = build.parts if uniform_parts.is_empty() else uniform_parts[build_index]
	var atlas: Image = _source_image(parts).duplicate()
	_dress_uniform(atlas, armor, build_index)
	var face := _source_image(portrait_sheet)
	var source_palette := _source_image(BUILDS[2].parts)
	var dyes := {}
	# Slots 7–12 are the three hair inks followed by the three skin inks.
	for slot in range(7, 13):
		dyes[source_palette.get_pixel(slot, 64).to_rgba32()] = colors[slot]
		atlas.set_pixel(slot, 64, colors[slot])

	var shirts: Array[Image] = []
	var heads: Array[Image] = []
	for row in 3:
		var origin := Vector2i(48 * row, 32)
		var head := face.get_region(Rect2i(row * 24, face_index * 32, 24, 32))
		for y in head.get_height():
			for x in head.get_width():
				var ink := head.get_pixel(x, y).to_rgba32()
				if dyes.has(ink):
					head.set_pixel(x, y, dyes[ink])
		atlas.blit_rect(head, Rect2i(Vector2i.ZERO, head.get_size()), origin)
		heads.append(head)
		var shirt := atlas.get_region(Rect2i(origin.x, 0, 48, 32))
		shirts.append(shirt.get_region(Rect2i(0, 0, 48, shirt.get_used_rect().end.y)))

	uniform_image = atlas
	fall_parts_texture = ImageTexture.create_from_image(atlas)
	_prepare_gait(shirts, heads)
	hand_texture = Wardrobe.hand_for_skin(build.size, colors)


func _prepare_gait(shirts: Array[Image], heads: Array[Image]) -> void:
	Wardrobe.apply_gait(self, shirts, heads, true)
