extends RefCounted

const Armor := preload("res://characters/armor/body_armor.gd")
# One roll per officer. Pools index the same models the player can buy at Ridge Arms.
const CHANCE := [10, 20, 35, 55, 72, 87, 97]
const POOLS := [
	[0, 1], [0, 1, 2], [1, 2, 3], [2, 3, 4],
	[3, 4, 5, 6], [5, 6, 7, 8], [6, 7, 8, 8],
]
static var _shirts: Dictionary[String, Image] = {}


static func issue(appearance_seed: int, stars: int) -> Armor:
	var armor := Armor.new()
	var rank := clampi(stars, 0, CHANCE.size() - 1)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([&"patrol_armor", appearance_seed])
	if rng.randf() * 100.0 < CHANCE[rank]:
		var pool: Array = POOLS[rank]
		var index: int = pool[mini(floori(rng.randf() * pool.size()), pool.size() - 1)]
		armor.equipped = index
		armor.remaining[index] = Armor.MODELS[index].capacity
	return armor


static func dress(atlas: Image, armor: Armor, build: int, directory := "res://characters/police/armor") -> void:
	if armor.equipped < 0:
		return
	var id: String = Armor.MODELS[armor.equipped].id
	var path := directory.path_join(id + ".png")
	if not _shirts.has(path):
		var texture: Texture2D = load(path)
		_shirts[path] = texture.get_image()
	atlas.blit_rect(_shirts[path], Rect2i(0, 32 * build, 144, 32), Vector2i.ZERO)
