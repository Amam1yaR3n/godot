extends RefCounted

const ATLAS := preload("res://buildings/jewelry/goods.png")
const KINDS := ["ring","earring","bangle","chain","pearls","pendant","brooch","watch","pocket","chrono","strap","parcel","cash","box","tiara","triple","hunter"]

static func texture(key: String) -> Texture2D:
	var icon := AtlasTexture.new()
	var kind := key.trim_prefix("gold_")
	var index := KINDS.find(kind)
	icon.atlas = ATLAS
	icon.region = Rect2(maxi(0,index)*24,24 if key.begins_with("gold_") else 0,24,24)
	return icon
