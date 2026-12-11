extends RefCounted

const CSL := "CslGarage"

# Market properties, in the same order as the estate photo atlas.
# The entrance is the centre of the shutter.
const LISTINGS := {
	"SingleGarage": {"title": "海湾花园车库", "area": "海湾花园",
		"door": Vector2(-11520, 10466), "bay": Rect2(-43, -104, 86, 104)},
	"QuayGarage": {"title": "船台街车库", "area": "西岸船厂",
		"door": Vector2(-15913, 8540), "bay": Rect2(-48, -130, 96, 130)},
	"WaveGarageBack": {"title": "海浪车库", "area": "岬角金融区",
		"door": Vector2(-2084, 4330), "bay": Rect2(-49, -120, 98, 120)},
	"StrandGarage": {"title": "海滨大道车库", "area": "大西洋海滨",
		"door": Vector2(11795, -6270), "bay": Rect2(-50, -114, 100, 114)},
	"OrchardGarage": {"title": "果园坡车库", "area": "果园坡",
		"door": Vector2(7820, -4725), "bay": Rect2(-45, -114, 90, 114)},
	"CivicGarage": {"title": "市政街车库", "area": "图书馆大道",
		"door": Vector2(1697, 3351), "bay": Rect2(-48, -118, 96, 118)},
}

static var properties := LISTINGS.merged({
	CSL: {"title": "CSL 车库", "area": "岬角路",
		"door": Vector2(9834, -9816), "bay": Rect2(-48, -118, 96, 118)}
})


static func bay_at(point: Vector2) -> String:
	for id: String in properties:
		var listing: Dictionary = properties[id]
		var bay: Rect2 = listing.bay
		if bay.has_point(point - Vector2(listing.door)):
			return id
	return ""
