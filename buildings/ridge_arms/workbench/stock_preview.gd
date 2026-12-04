extends Control

const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const PistolView := preload("res://buildings/ridge_arms/workbench/pistol_view.gd")
const Rev := Arsenal.RevolverParts
const RevLayout := preload("res://buildings/ridge_arms/workbench/revolver/atlas_layout.gd")
const REV_ART := preload("res://buildings/ridge_arms/workbench/revolver/preview.png")
const UziLayout := preload("res://buildings/ridge_arms/workbench/uzi/atlas_layout.gd")
const UZI_ART := preload("res://buildings/ridge_arms/workbench/uzi/preview.png")
const ShotgunView := preload("res://buildings/ridge_arms/workbench/shotgun/held_view.gd")
const AkView := preload("res://buildings/ridge_arms/workbench/ak/held_view.gd")
const CarbineView := preload("res://buildings/ridge_arms/workbench/carbine/held_view.gd")
const SniperView := preload("res://buildings/ridge_arms/workbench/sniper/held_view.gd")
var sniper := false
var show_glass := false
var shotgun := false
var preview_rounds := 2
var indicator_level := 1
var ak := false
var carbine := false
var uzi := false
var revolver := false
var show_loader := false
# One art pixel occupies half a UI unit (2 screen pixels at 2304 × 1280).
const NATIVE_PITCH := 0.5
const PISTOL_BOUNDS := Rect2(72, 42, 355, 190)
const CARBINE_BOUNDS := CarbineView.Layout.PREVIEW_BOUNDS
var pitch := NATIVE_PITCH:
	set(value):
		if not is_equal_approx(pitch, value):
			pitch = value
			queue_redraw()
var parts := 0


func _draw() -> void:
	var bounds := PISTOL_BOUNDS
	if sniper:
		bounds = SniperView.Layout.PREVIEW_BOUNDS
	elif shotgun:
		bounds = ShotgunView.Layout.PREVIEW_BOUNDS
	elif ak:
		bounds = AkView.Layout.PREVIEW_BOUNDS
	elif carbine:
		bounds = CARBINE_BOUNDS
	elif revolver:
		bounds = RevLayout.PREVIEW_BOUNDS
	elif uzi:
		bounds = UziLayout.PREVIEW_BOUNDS
	var origin := (size * 0.5 - bounds.get_center() * pitch).round()
	if sniper:
		SniperView.paint(self,origin,pitch,parts,true)
		if show_glass:
			var slot := Arsenal.SniperParts.Slot.RETICLE
			var i := 1 + 4*slot + Arsenal.SniperParts.Layers.variant(parts,slot)
			var src: Rect2 = SniperView.Layout.PREVIEW_REGIONS[i]
			# The glass sits above the long flat barrel, independent of the fitted optic.
			var at := origin + Vector2(490,10)*pitch
			draw_texture_rect_region(SniperView.PREVIEW, Rect2(at,src.size*pitch),src)
	elif shotgun:
		ShotgunView.paint_preview(self, origin, pitch, parts, preview_rounds, indicator_level)
	elif ak:
		AkView.paint_preview(self, origin, pitch, parts)
	elif carbine:
		CarbineView.paint_preview(self, origin, pitch, parts)
	elif revolver:
		_draw_revolver(origin)
	elif uzi:
		for slot: int in Arsenal.UziParts.DRAW_ORDER:
			var index := slot * 4 + Arsenal.UziParts.variant(parts, slot)
			var src: Rect2 = UziLayout.PREVIEW_REGIONS[index]
			var dest := Rect2(origin + UziLayout.PREVIEW_OFFSETS[index] * pitch, src.size * pitch)
			draw_texture_rect_region(UZI_ART, dest, src)
	else:
		PistolView.paint_layers(self, origin, pitch, parts, false, true)


func _draw_revolver(origin: Vector2) -> void:
	_draw_revolver_layer(0, origin)
	for slot: int in [Rev.Slot.GRIP, Rev.Slot.TRIGGER, Rev.Slot.BARREL, Rev.Slot.CYLINDER, Rev.Slot.SIGHT]:
		# Each mounted slot has one extra factory layer before its catalogue variants.
		var first: int = 1 + Rev.FIRST[slot] + slot
		_draw_revolver_layer(first + Rev.variant(parts, slot), origin)
	var loader := Rev.variant(parts, Rev.Slot.LOADER)
	if show_loader and loader > 0:
		var first: int = 1 + Rev.FIRST[Rev.Slot.LOADER] + Rev.Slot.LOADER
		var capacity: int = Rev.stats(parts).capacity
		_draw_revolver_layer(first + (loader - 1) * 3 + capacity - 5, origin)


func _draw_revolver_layer(index: int, origin: Vector2) -> void:
	var src: Rect2 = RevLayout.PREVIEW_REGIONS[index]
	var dest := Rect2(origin + RevLayout.PREVIEW_OFFSETS[index] * pitch, src.size * pitch)
	draw_texture_rect_region(REV_ART, dest, src)
