extends Node2D

const Parts := preload("res://characters/items/shotgun_parts.gd")
const Layout := preload("res://buildings/ridge_arms/workbench/shotgun/atlas_layout.gd")
const PREVIEW := preload("res://buildings/ridge_arms/workbench/shotgun/preview.png")
const HELD := preload("res://buildings/ridge_arms/workbench/shotgun/held.png")
const HELD_CANVAS_ORIGIN := Vector2(8,16)
const HELD_ORIGIN := -HELD_CANVAS_ORIGIN * 0.5 - Vector2(23,13)
var parts := 0
var indicator := 2
var indicator_level := 1
var loop_empty := false


func configure_body(mask: int, rounds: int, level := 1) -> void:
	var state := rounds if level == 3 else mini(rounds, level + 1)
	if mask != parts or state != indicator or level != indicator_level:
		parts = mask
		indicator = state
		indicator_level = level
		queue_redraw()


func set_loop_empty(empty: bool) -> void:
	if empty != loop_empty:
		loop_empty = empty
		queue_redraw()


static func configure_pump(sprite: Sprite2D, variant: int) -> void:
	var i := 1 + Parts.Slot.PUMP*4 + variant
	sprite.texture = HELD
	sprite.centered = false
	sprite.region_enabled = true
	sprite.region_rect = Layout.HELD_REGIONS[i]
	sprite.scale = Vector2(0.5,0.5)
	sprite.offset = Layout.HELD_OFFSETS[i] - HELD_CANVAS_ORIGIN - 2.0*Parts.PALMS[variant]


static func draw_layer(canvas: CanvasItem, atlas: Texture2D, regions: Array, offsets: Array,
		origin: Vector2, pitch: float, i: int) -> void:
	var region: Rect2 = regions[i]
	canvas.draw_texture_rect_region(atlas, Rect2(origin+offsets[i]*pitch,region.size*pitch),region)


static func paint(canvas: CanvasItem, origin: Vector2, pitch: float, mask: int, state: int, preview: bool, empty: bool, level := 1) -> void:
	var atlas := PREVIEW if preview else HELD
	var regions := Layout.PREVIEW_REGIONS if preview else Layout.HELD_REGIONS
	var offsets := Layout.PREVIEW_OFFSETS if preview else Layout.HELD_OFFSETS
	draw_layer(canvas,atlas,regions,offsets,origin,pitch,0)
	for slot: int in Parts.DRAW_ORDER:
		if slot == Parts.Slot.PUMP and not preview:
			continue
		var v := Parts.Layers.variant(mask,slot)
		var i := 1+slot*4+v
		if slot == Parts.Slot.SIDE:
			if v == 3 and state < 2:
				i = 26-state
			elif v == 1 and empty:
				i = 27
		draw_layer(canvas,atlas,regions,offsets,origin,pitch,i)
		if slot == Parts.Slot.SIDE and v == 3 and level > 1:
			var unit := pitch * (3 if preview else 1)
			var start: Vector2 = origin + offsets[i] * pitch + Vector2(1, 2) * unit
			var dots := state if level == 3 else mini(state, 3)
			canvas.draw_rect(Rect2(start, Vector2(12, 5) * unit), Color("#483d30"))
			for dot in dots:
				var pos := Vector2((dot % 6) * 2, floori(dot / 6.0) * 3)
				canvas.draw_rect(Rect2(start + pos * unit, Vector2(1, 2) * unit), Color("#f5d28a"))


static func paint_preview(canvas: CanvasItem, origin: Vector2, pitch: float, mask: int, rounds: int, level := 1) -> void:
	paint(canvas,origin,pitch,mask,rounds,true,false,level)


func _draw() -> void:
	paint(self,HELD_ORIGIN,0.5,parts,indicator,false,loop_empty,indicator_level)
