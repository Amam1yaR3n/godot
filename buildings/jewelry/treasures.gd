extends RefCounted
## Display coordinates are measured from each cabinet's sorting foot.
const SCALE := Vector2.ONE / 3.0
const CHANCES := {"MagpieInterior": 0.04, "MorrowInterior": 0.04, "OrlaInterior": 0.07,
	"NacreInterior": 0.10, "TavenInterior": 0.10}
const PIECES := {
	"ocean_heart": {"name": "海洋之心", "price": 13600, "shop": "NacreInterior", "case": &"case2", "at": Vector2(0, -43)},
	"arkenstone": {"name": "阿肯宝石", "price": 11200, "shop": "MorrowInterior", "case": &"case1", "at": Vector2(-13, -25)},
	"five_gem_crown": {"name": "五宝石王冠", "price": 14200, "shop": "TavenInterior", "case": &"case9", "at": Vector2(-1, -29)},
	"chaos_emeralds": {"name": "七颗混沌翡翠", "price": 11800, "shop": "MagpieInterior", "case": &"case1", "at": Vector2(0, -30)},
	"golden_cup": {"name": "金瓯永固杯", "price": 13200, "shop": "OrlaInterior", "case": &"case0", "at": Vector2(0, -26)},
	"coronation_egg": {"name": "法贝热加冕彩蛋", "price": 15800, "shop": "TavenInterior", "case": &"case10", "at": Vector2(0, -40)},
	"hope_diamond": {"name": "希望钻石", "price": 14800, "shop": "NacreInterior", "case": &"case2", "at": Vector2(0, -44)},
	"windsor_panther": {"name": "温莎公爵夫人猎豹胸针", "price": 17200, "shop": "NacreInterior", "case": &"case3", "at": Vector2(0, -35)},
	"bird_on_a_rock": {"name": "蒂芙尼黄钻「石上鸟」胸针", "price": 17800, "shop": "NacreInterior", "case": &"case3", "at": Vector2(0, -35)},
	"la_peregrina": {"name": "拉·佩雷格里纳珍珠项链", "price": 16600, "shop": "NacreInterior", "case": &"case2", "at": Vector2(0, -41)},
	"hutton_jadeite": {"name": "赫顿翡翠珠链", "price": 15200, "shop": "OrlaInterior", "case": &"case0", "at": Vector2(0, -33)},
	"taylor_emeralds": {"name": "泰勒祖母绿项链", "price": 16200, "shop": "NacreInterior", "case": &"case2", "at": Vector2(0, -38)},
	"sunrise_ruby": {"name": "日出红宝石戒指", "price": 13800, "shop": "OrlaInterior", "case": &"case2", "at": Vector2(17, -38)},
	"pink_star": {"name": "周大福粉红之星钻戒", "price": 16800, "shop": "NacreInterior", "case": &"case0", "at": Vector2(14, -33)},
	"apollo_artemis": {"name": "阿波罗蓝与阿耳忒弥斯粉耳坠", "price": 17400, "shop": "NacreInterior", "case": &"case0", "at": Vector2(0, -30)},
	"serpenti_watch": {"name": "宝格丽灵蛇腕表", "price": 14800, "shop": "TavenInterior", "case": &"case8", "at": Vector2(-1, -39)},
	"cullinan_brooch": {"name": "库里南 III 与 IV 双钻胸针", "price": 16200, "shop": "MorrowInterior", "case": &"case0", "at": Vector2(-1, -30)},
	"zip_necklace": {"name": "梵克雅宝 Zip 拉链项链", "price": 14600, "shop": "TavenInterior", "case": &"case1", "at": Vector2(0, -36)},
	"dragonfly_hairpin": {"name": "清宫金镶宝石蜻蜓簪", "price": 12400, "shop": "OrlaInterior", "case": &"case1", "at": Vector2(-1, -26)},
	"andes_crown": {"name": "安第斯王冠", "price": 18400, "shop": "TavenInterior", "case": &"case8", "at": Vector2(-1, -41)},
	"marie_louise": {"name": "玛丽·路易丝皇后绿松石冠冕", "price": 16400, "shop": "NacreInterior", "case": &"case3", "at": Vector2(0, -30)},
	"toussaint": {"name": "杜桑钻石项链", "price": 18000, "shop": "NacreInterior", "case": &"case2", "at": Vector2(0, -37)},
	"evenstar": {"name": "暮星吊坠", "price": 11000, "shop": "MagpieInterior", "case": &"case2", "at": Vector2(-1, -49)},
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
