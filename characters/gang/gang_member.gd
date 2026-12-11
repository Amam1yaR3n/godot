@tool
extends "res://characters/armed_character.gd"

const GangCombat := preload("res://characters/gang/gang_combat.gd")

const HEADWEAR: Array[Texture2D] = [
	preload("res://characters/gang/portraits.png"),
	preload("res://characters/gang/portraits_bare.png"),
	preload("res://characters/gang/portraits_cap.png"),
	preload("res://characters/gang/portraits_beanie.png"),
]
const GARMENTS := preload("res://characters/gang/garments.png")
const ACCESSORIES := preload("res://characters/gang/accessories.png")
static var _garments: Image
static var _accessories: Image
static var _armor_layers: Dictionary[String, Image] = {}
@export var wears_memorial_patch := false

var _garment := 0
var _dye := 0
var _accessory := 0


func prepare_appearance(_stars := 0) -> void:
	if _spawned:
		return
	if appearance_seed == 0:
		appearance_seed = randi_range(1, 2147483647)
	fixed_equipment_rank = 3
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([&"gang_wardrobe", appearance_seed])
	_garment = rng.randi_range(0, 3)
	_dye = rng.randi_range(0, 1)
	portrait_sheet = HEADWEAR[rng.randi_range(0, HEADWEAR.size() - 1)]
	_accessory = rng.randi_range(0, 3)
	super(fixed_equipment_rank)
	(combat as GangCombat).firearm.issue(self, fixed_equipment_rank, false)


func _dress_uniform(atlas: Image, armor: PatrolArmor.Armor, build_index: int) -> void:
	if _garments == null:
		_garments = GARMENTS.get_image()
		_accessories = ACCESSORIES.get_image()
	var row := ((_garment * 2 + _dye) * 3 + build_index) * 33
	atlas.blit_rect(_garments, Rect2i(0, row, 144, 32), Vector2i.ZERO)
	atlas.blit_rect(_garments, Rect2i(1, row + 32, 6, 1), Vector2i(1, 64))
	if armor.equipped >= 0:
		var model: String = PatrolArmor.Armor.MODELS[armor.equipped].id
		if not _armor_layers.has(model):
			var texture: Texture2D = load(armor_directory.path_join(model + ".png"))
			_armor_layers[model] = texture.get_image()
		var armor_row := (_garment * 3 + build_index) * 32
		atlas.blend_rect(_armor_layers[model], Rect2i(0, armor_row, 144, 32), Vector2i.ZERO)
	if wears_memorial_patch:
		var patch := preload("res://characters/gang/memorial_patch.png").get_image()
		atlas.blend_rect(patch, Rect2i(Vector2i.ZERO, patch.get_size()), Vector2i(66, 7))
	if _accessory != 0:
		var detail_row := (_accessory * 3 + build_index) * 32
		atlas.blend_rect(_accessories, Rect2i(0, detail_row, 144, 32), Vector2i.ZERO)
