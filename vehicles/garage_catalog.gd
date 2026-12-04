extends RefCounted

# The entrance is the centre of the shutter (or the Wave garage barrier).
const LISTINGS := {
	"SingleGarage": {"title": "海湾花园车库", "area": "海湾花园", "price": 95000,
		"door": Vector2(-11496, 10460), "bay": Rect2(-43, -104, 86, 104)},
	"QuayGarage": {"title": "船台街车库", "area": "西岸船厂", "price": 150000,
		"door": Vector2(-11426, 7810), "bay": Rect2(-48, -130, 96, 130)},
	"WaveGarageBack": {"title": "海浪车库", "area": "岬角金融区", "price": 270000,
		"door": Vector2(-2100, 4350), "bay": Rect2(-39, -120, 78, 120)},
	"StrandGarage": {"title": "海滨大道车库", "area": "大西洋海滨", "price": 425000,
		"door": Vector2(11795, -6270), "bay": Rect2(-50, -114, 100, 114)},
}


static func bay_at(point: Vector2) -> String:
	for id: String in LISTINGS:
		var listing: Dictionary = LISTINGS[id]
		var bay: Rect2 = listing.bay
		if bay.has_point(point - Vector2(listing.door)):
			return id
	return ""
