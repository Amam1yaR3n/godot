@tool
extends CharacterRig

const Wardrobe := preload("res://characters/crowd/wardrobe.gd")
const Appearance := preload("res://characters/crowd/resident_appearance.gd")
const PORTRAITS := preload("res://characters/police/portraits.png")
const BUILDS := [
	{ "parts": preload("lean/fall_parts.png"), "hand": Vector2(23, -16), "size": 8,
		"stride": 36.0, "sun": 1.90, "contact": 1.00 },
	{ "parts": preload("stocky/fall_parts.png"), "hand": Vector2(34, -12), "size": 9,
		"stride": 30.0, "sun": 1.65, "contact": 1.50 },
	{ "parts": preload("broad/fall_parts.png"), "hand": Vector2(33, -16), "size": 9,
		"stride": 34.0, "sun": 1.82, "contact": 1.43 },
]

## Zero rolls a new appearance on spawn. A nonzero seed reproduces an officer.
@export var appearance_seed := 0
@export_storage var editor_build := 0
var _spawned := false
var pistol: Sprite2D


func aim_pistol(target: Vector2) -> Vector2:
	if not pistol:
		pistol = preload("res://characters/police/PolicePistol.tscn").instantiate()
		grip(Hand.RIGHT).add_child(pistol)
	var direction := to_local(target) - aim_center
	facing = preload("res://characters/melee_range.gd").facing(direction)
	aim_hand_at(Hand.RIGHT, target)
	pistol.scale.y = -1.0 if direction.x < 0 else 1.0
	pistol.show()
	return pistol.get_node("Muzzle").global_position


func holster_pistol() -> void:
	if pistol and pistol.visible:
		pistol.hide()
		pistol.get_node("Muzzle").clear_flash()
		var combat = get_node("Combat")
		if combat.current == combat.Action.IDLE and not combat.fallen():
			rest_hand(Hand.RIGHT)


func fire_pistol() -> void:
	pistol.get_node("Muzzle").flash()
	pistol.get_node("Shot").play()


func _enter_tree() -> void:
	if Engine.is_editor_hint():
		_fit_build(editor_build)
	else:
		prepare_appearance()


# Also used by an occupied cruiser before this same actor enters the street.
func prepare_appearance() -> void:
	if _spawned:
		return
	_spawned = true
	if appearance_seed == 0:
		appearance_seed = randi_range(1, 2147483647)
	var rng := RandomNumberGenerator.new()
	rng.seed = appearance_seed
	var build_index := rng.randi_range(0, BUILDS.size() - 1)
	var face_index := rng.randi_range(0, floori(PORTRAITS.get_height() / 32.0) - 1)
	var look := Appearance.new().resolve(appearance_seed)
	_apply_uniform(BUILDS[build_index], face_index, Wardrobe.colors(look))
	_fit_build(build_index)


func _fit_build(build_index: int) -> void:
	var build: Dictionary = BUILDS[build_index]
	front_hand_offset = build.hand
	side_hand_offset = Vector2(-2, front_hand_offset.y)
	stride_length = build.stride
	run_stride_length = stride_length * 1.5
	$SunShadow.scale = Vector2.ONE * float(build.sun)
	$ContactShadow.scale = Vector2(build.contact, 0.94)


func _apply_uniform(build: Dictionary, face_index: int, colors: PackedColorArray) -> void:
	var atlas: Image = build.parts.get_image().duplicate()
	var face := PORTRAITS.get_image()
	var source_palette: Image = BUILDS[2].parts.get_image()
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

	fall_parts_texture = ImageTexture.create_from_image(atlas)
	Wardrobe.apply_gait(self, shirts, heads, true)
	hand_texture = Wardrobe.hand_for_skin(build.size, colors)
