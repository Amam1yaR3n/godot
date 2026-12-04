extends RefCounted
## Display coordinates are measured from each cabinet's sorting foot.
const SCALE := Vector2.ONE / 3.0
const CHANCES := {"MagpieInterior": 0.04, "MorrowInterior": 0.04, "OrlaInterior": 0.07,
	"NacreInterior": 0.10, "TavenInterior": 0.10}
const PIECES := {
	"ocean_heart": {"name": "海洋之心", "price": 6800, "shop": "NacreInterior", "case": &"case2", "at": Vector2(0, -44)},
	"millennium_puzzle": {"name": "千年积木", "price": 6300, "shop": "TavenInterior", "case": &"case8", "at": Vector2(0, -37)},
	"arkenstone": {"name": "阿肯宝石", "price": 5600, "shop": "MorrowInterior", "case": &"case1", "at": Vector2(-13, -27)},
	"five_gem_crown": {"name": "五宝石王冠", "price": 7100, "shop": "TavenInterior", "case": &"case9", "at": Vector2(0, -28)},
	"chaos_emeralds": {"name": "七颗混沌翡翠", "price": 5900, "shop": "MagpieInterior", "case": &"case1", "at": Vector2(0, -30)},
	"golden_cup": {"name": "金瓯永固杯", "price": 6600, "shop": "OrlaInterior", "case": &"case0", "at": Vector2(0, -27)},
	"coronation_egg": {"name": "法贝热加冕彩蛋", "price": 7900, "shop": "TavenInterior", "case": &"case10", "at": Vector2(0, -36)},
	"golden_mask": {"name": "图坦卡蒙黄金面具", "price": 8500, "shop": "OrlaInterior", "case": &"case0", "at": Vector2(0, -31)},
	"hope_diamond": {"name": "希望钻石", "price": 7400, "shop": "NacreInterior", "case": &"case2", "at": Vector2(0, -44)},
}


static func delivery(shop: String, record: Dictionary) -> String:
	if not record.has("rare_item"):
		record.rare_item = ""
		if randf() < CHANCES.get(shop, 0.0):
			var options := []
			for id: String in PIECES:
				if PIECES[id].shop == shop:
					options.append(id)
			if not options.is_empty():
				record.rare_item = options.pick_random()
	return record.rare_item


static func texture(id: String) -> Texture2D:
	return load("res://buildings/jewelry/treasures/%s.png" % id)
