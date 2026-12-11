extends RefCounted

const Armor := preload("res://characters/armor/body_armor.gd")
static var _shirts: Dictionary[String, Image] = {}


static func issue(model: int) -> Armor:
	var armor := Armor.new()
	armor.equipped = model
	if model >= 0:
		armor.remaining[model] = Armor.MODELS[model].capacity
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
