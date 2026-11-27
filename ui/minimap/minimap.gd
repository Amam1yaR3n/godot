extends Control

signal toggled

const PLAYER_BLUE := Color("#147fff")
const PLAYER_OUTLINE := Color("#183e76")
const PLAYER_INNER_RIM := Color("#edf7ff")
const OCEAN := Color("#508f99")
const FRAME := Color("#161616")
const INNER_RIM := Color("#a6a6a6")

@export var chart: Texture2D
@export_range(1.0, 200.0, 1.0) var world_units_per_hud_pixel := 80.0

@onready var surface: Control = $MapSurface
@onready var frame_rate: Label = $FrameRate

var expanded := false
var _compact_rect: Rect2
var _world_bounds: Rect2
var _texels_per_hud_pixel: float
var _chart_center: Vector2
var _zone_center: Vector2
var _zone_radius := 0.0
var _pursuit := false


func _ready() -> void:
	_update_frame_rate()


func _update_frame_rate() -> void:
	frame_rate.text = "%d FPS" % roundi(Engine.get_frames_per_second())


func set_police_zone(center: Vector2, radius: float, pursuit: bool) -> void:
	if center != _zone_center or radius != _zone_radius or pursuit != _pursuit:
		_zone_center = center
		_zone_radius = radius
		_pursuit = pursuit
		surface.queue_redraw()


func set_world_bounds(bounds: Rect2) -> void:
	_world_bounds = bounds
	_texels_per_hud_pixel = chart.get_width() * world_units_per_hud_pixel / bounds.size.x
	surface.queue_redraw()


func track(world_position: Vector2) -> void:
	var center := (world_position - _world_bounds.position) / world_units_per_hud_pixel
	if center != _chart_center:
		_chart_center = center
		surface.queue_redraw()


func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_map"):
		toggle()
		get_viewport().set_input_as_handled()


func toggle() -> void:
	if not _world_bounds.has_area():
		return
	if get_tree().paused and not expanded:
		return

	expanded = not expanded
	frame_rate.visible = not expanded
	if expanded:
		_compact_rect = get_rect()
		set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	else:
		set_anchors_and_offsets_preset(PRESET_TOP_LEFT)
		position = _compact_rect.position
		size = _compact_rect.size
	z_index = 1 if expanded else 0
	get_tree().paused = expanded
	toggled.emit()
	surface.queue_redraw()


func _exit_tree() -> void:
	if expanded:
		get_tree().paused = false
		expanded = false


func _draw_map() -> void:
	if not chart or not _world_bounds.has_area():
		return
	var outer := Rect2(Vector2.ZERO, size)
	var inner := outer.grow(-2)
	surface.draw_rect(outer, FRAME)
	surface.draw_rect(outer.grow(-1), INNER_RIM)
	surface.draw_rect(inner, OCEAN)

	var center := outer.get_center().floor()
	var pixels_per_unit := 1.0 / world_units_per_hud_pixel
	if expanded:
		var fit := inner.size / chart.get_size()
		var chart_scale := minf(fit.x, fit.y)
		var chart_size := chart.get_size() * chart_scale
		var overview := Rect2(inner.get_center() - chart_size * 0.5, chart_size)
		surface.draw_texture_rect(chart, overview, false)
		center = overview.position + _chart_center * _texels_per_hud_pixel * chart_scale
		pixels_per_unit *= _texels_per_hud_pixel * chart_scale
	else:
		var full_chart := Rect2(center - _chart_center, chart.get_size() / _texels_per_hud_pixel)
		var visible_chart := inner.intersection(full_chart)
		if visible_chart.has_area():
			var source := Rect2((visible_chart.position - full_chart.position) * _texels_per_hud_pixel,
					visible_chart.size * _texels_per_hud_pixel)
			surface.draw_texture_rect_region(chart, visible_chart, source)

	if _zone_radius > 0:
		var player_world := _world_bounds.position + _chart_center * world_units_per_hud_pixel
		var zone := center + (_zone_center - player_world) * pixels_per_unit
		var radius := _zone_radius * pixels_per_unit
		var ink := Color("#d14442") if _pursuit else Color("#2777d3")
		surface.draw_circle(zone, radius, Color(ink, 0.26))
		surface.draw_arc(zone, radius, 0, TAU, 64, ink, 1.0, true)
		surface.draw_rect(outer.grow(-0.5), FRAME, false, 1.0)
		surface.draw_rect(outer.grow(-1.5), INNER_RIM, false, 1.0)
	surface.draw_circle(center, 2.3, PLAYER_OUTLINE)
	surface.draw_circle(center, 1.75, PLAYER_INNER_RIM)
	surface.draw_circle(center, 1.5, PLAYER_BLUE)
