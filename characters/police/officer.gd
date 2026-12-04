@tool
extends CharacterRig

const Combat := preload("res://characters/npc_combat.gd")
const PatrolArmor := preload("res://characters/police/patrol_armor.gd")
const Weapons := preload("res://characters/police/police_weapons.gd")
const Guns := Weapons.Guns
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
@export_storage var equipment_rank_bonus := 0
@export_storage var portrait_sheet: Texture2D = PORTRAITS
@export_storage var uniform_parts: Array[Texture2D] = []
@export_storage var armor_directory := "res://characters/police/armor"
var combat: Combat
var _spawned := false
var weapon: Sprite2D
var equipped: Texture2D
var fitted := 0
var _parts_view: Node2D
var _support := Vector2.ZERO


func _equip(loadout: Weapons) -> void:
	var gun := loadout.gun
	if not weapon:
		weapon = preload("res://characters/police/PolicePistol.tscn").instantiate()
		grip(Hand.RIGHT).add_child(weapon)
	var art: Sprite2D = weapon.get_node("Artwork")
	var muzzle: Marker2D = weapon.get_node("Muzzle")
	var sound: AudioStreamPlayer2D = weapon.get_node("Shot")
	var pump: Sprite2D = weapon.get_node("Pump")
	art.texture = gun
	art.scale = Vector2.ONE * 0.5 if gun in [Guns.PISTOL, Guns.SNIPER] else Vector2.ONE
	pump.visible = gun == Guns.SHOTGUN
	sound.stream = Weapons.SOUND[gun]
	sound.pitch_scale = 0.72 if gun == Guns.SNIPER else 1.0
	_support = Vector2.ZERO
	if Guns.RIFLE_ART.has(gun):
		var layout: Dictionary = Guns.RIFLE_ART[gun]
		art.position = -layout.grip
		muzzle.position = layout.muzzle - layout.grip
		_support = layout.forend - layout.grip
	elif gun == Guns.SHOTGUN:
		art.position = -Guns.SHOTGUN_GRIP
		muzzle.position = Vector2(73, 5) - Guns.SHOTGUN_GRIP
		_support = Guns.PUMP_REST
		pump.position = _support
	elif gun == Guns.UZI:
		art.position = Vector2(-14, -15)
		muzzle.position = Vector2(24, -8)
	elif gun == Guns.REVOLVER:
		art.position = Vector2(-5, -11)
		muzzle.position = Vector2(20, -7)
	else:
		art.position = Vector2(-4, -8)
		muzzle.position = Vector2(16, -5)
	if _parts_view:
		_parts_view.hide()
		_parts_view.queue_free()
		_parts_view = null
	fitted = loadout.parts
	art.visible = fitted == 0
	if fitted:
		match gun:
			Guns.PISTOL:
				_parts_view = preload("res://buildings/ridge_arms/workbench/pistol_view.gd").new()
			Guns.REVOLVER:
				_parts_view = preload("res://buildings/ridge_arms/workbench/revolver/cylinder_view.gd").new()
				var barrel := Weapons.Rev.variant(fitted, Weapons.Rev.Slot.BARREL)
				muzzle.position.x = [20, 15, 27, 21][barrel]
			Guns.UZI:
				_parts_view = preload("res://buildings/ridge_arms/workbench/uzi/held_view.gd").new()
			Guns.CARBINE:
				_parts_view = preload("res://buildings/ridge_arms/workbench/carbine/held_view.gd").new()
				muzzle.position = loadout.fitted_stats.muzzle - Guns.RIFLE_ART[gun].grip
				_support = loadout.fitted_stats.support - Guns.RIFLE_ART[gun].grip
		weapon.add_child(_parts_view)
		if gun == Guns.REVOLVER:
			_parts_view.configure(fitted)
		else:
			_parts_view.configure(fitted, false)
	rest_hand(Hand.LEFT)
	equipped = gun


func aim_weapon(loadout: Weapons, target: Vector2) -> Vector2:
	if equipped != loadout.gun or fitted != loadout.parts:
		_equip(loadout)
	var direction := (to_local(target) - aim_center).normalized()
	facing = preload("res://characters/melee_range.gd").facing(direction)
	weapon.scale.y = -1.0 if direction.x < 0 else 1.0
	if _support.is_zero_approx():
		aim_hand_at(Hand.RIGHT, target)
	else:
		var shoulder := aim_center + Vector2(-16.0 * direction.y, 0)
		var behind := facing == Facing.BACK
		pose_hand(Hand.RIGHT, (shoulder + direction * 12).round(), direction.angle(), behind)
		pose_hand(Hand.LEFT, to_local(weapon.to_global(_support)).round(), 0.0, behind)
	weapon.show()
	return weapon.get_node("Muzzle").global_position


func holster_weapon() -> void:
	if weapon and weapon.visible:
		weapon.hide()
		weapon.get_node("Muzzle").clear_flash()
		if combat.current == combat.Action.IDLE and not combat.fallen():
			rest_hand(Hand.RIGHT)
			rest_hand(Hand.LEFT)


func fire_weapon() -> void:
	weapon.get_node("Muzzle").flash(2.0 if equipped == Guns.UZI else 1.0)
	weapon.get_node("Shot").play()


func _enter_tree() -> void:
	if Engine.is_editor_hint():
		_fit_build(editor_build)
	else:
		prepare_appearance()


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
	var gun := Weapons.for_officer(stars + equipment_rank_bonus, appearance_seed)
	combat.carried_ammo_kind = Guns.GUNS[gun].ammo
	if not combat.armor:
		combat.armor = PatrolArmor.issue(appearance_seed, stars + equipment_rank_bonus)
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


func _apply_uniform(build_index: int, face_index: int, colors: PackedColorArray, armor: PatrolArmor.Armor) -> void:
	var build: Dictionary = BUILDS[build_index]
	var parts: Texture2D = build.parts if uniform_parts.is_empty() else uniform_parts[build_index]
	var atlas: Image = parts.get_image().duplicate()
	PatrolArmor.dress(atlas, armor, build_index, armor_directory)
	var face := portrait_sheet.get_image()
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
