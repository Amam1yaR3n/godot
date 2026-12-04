extends Node2D

const Parts := preload("res://characters/items/sniper_parts.gd")
const Layout := preload("res://buildings/ridge_arms/workbench/sniper/atlas_layout.gd")
const PREVIEW := preload("res://buildings/ridge_arms/workbench/sniper/preview.png")
const HELD := preload("res://buildings/ridge_arms/workbench/sniper/held.png")
var mask := 0
var empty := false

func configure(next: int, detached: bool) -> void:
	if mask != next or empty != detached:
		mask = next
		empty = detached
		queue_redraw()

static func paint(canvas: CanvasItem, origin: Vector2, pitch: float, parts: int, cabinet: bool, detached := false) -> void:
	var tex := PREVIEW if cabinet else HELD
	var regions := Layout.PREVIEW_REGIONS if cabinet else Layout.HELD_REGIONS
	var offsets := Layout.PREVIEW_OFFSETS if cabinet else Layout.HELD_OFFSETS
	var base: Rect2 = regions[0]
	canvas.draw_texture_rect_region(tex, Rect2(origin+offsets[0]*pitch,base.size*pitch),base)
	for slot: int in Parts.ORDER:
		if detached and slot == Parts.Slot.MAGAZINE:
			continue
		var index := 1 + 4*slot + Parts.Layers.variant(parts,slot)
		var region: Rect2 = regions[index]
		canvas.draw_texture_rect_region(tex,Rect2(origin+offsets[index]*pitch,region.size*pitch),region)

func _draw() -> void:
	paint(self,Vector2(-25,-20),0.5,mask,false,empty)
