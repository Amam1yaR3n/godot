extends "res://buildings/ridge_arms/workbench/shop_panel.gd"

const LAYOUT := preload("res://ui/dialogue/DialogueLayout.tscn")
const DIALOGUE_THEME := preload("res://ui/dialogue/dialogue_theme.tres")
const INK := Color("#e6eee8")
const PRICE_INK := Color("#a6dc9e")

var copy: VBoxContainer
var replies: VBoxContainer
var line: Label
var back_button: Button
var keyboard_occlusion := 0.0
var _entrance: Tween
var _line_change: Tween


func build(speaker: String, portrait: Texture2D, crop: Rect2, palette: Theme = DIALOGUE_THEME) -> void:
	add_to_group(&"dialogue_panels")
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	theme = palette
	var layout := LAYOUT.instantiate()
	add_child(layout)
	copy = layout.get_node("Copy")
	line = copy.get_node("Line")
	replies = copy.get_node("Actions/Replies")
	back_button = reply(copy.get_node("Actions"), "离开", _back)
	back_button.size_flags_vertical = Control.SIZE_SHRINK_END
	var face := AtlasTexture.new()
	face.atlas = portrait
	face.region = crop
	var backdrop: ColorRect = layout.get_node("Speaker/PortraitColumn/Backdrop")
	backdrop.color = palette.get_color(&"backdrop", &"DialoguePortrait")
	backdrop.get_node("Face").texture = face
	layout.get_node("Speaker/PortraitColumn/Nameplate").text = speaker
	visibility_changed.connect(_animate_open)
	minimum_size_changed.connect(fit.call_deferred)
	get_viewport().size_changed.connect(fit)
	SafeArea.watch(self, fit)
	if is_visible_in_tree():
		_animate_open()


func reply(parent: Container, caption: String, callback: Callable) -> Button:
	var button := Button.new()
	button.text = caption
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.custom_minimum_size.y = 22
	button.pressed.connect(callback)
	button.focus_entered.connect(func(): button.theme_type_variation = &"SelectedReply")
	button.focus_exited.connect(func(): button.theme_type_variation = &"")
	parent.add_child(button)
	return button


func price_color(button: Button, priced: bool) -> void:
	for state in ["font_color", "font_hover_color", "font_focus_color"]:
		if priced:
			button.add_theme_color_override(state, PRICE_INK)
		else:
			button.remove_theme_color_override(state)


func fit() -> void:
	if not is_visible_in_tree():
		return
	var bounds := _safe_bounds()
	size = Vector2(minf(494, bounds.size.x - 16), get_combined_minimum_size().y)
	var bottom := minf(bounds.end.y, get_viewport_rect().end.y - keyboard_occlusion)
	var height := maxf(1, bottom - bounds.position.y - 10)
	scale = Vector2.ONE * minf(1.0, height / maxf(size.y, 1))
	position = Vector2(bounds.get_center().x - size.x * scale.x * 0.5, bottom - size.y * scale.y - 8).round()


func _animate_open() -> void:
	if _entrance:
		_entrance.kill()
	if _line_change:
		_line_change.kill()
	line.visible_ratio = 1
	modulate.a = 1
	offset_transform_position = Vector2.ZERO
	if not is_visible_in_tree() or DisplayServer.accessibility_should_reduce_animation():
		return
	offset_transform_enabled = true
	offset_transform_position.y = 5
	modulate.a = 0.65
	_entrance = create_tween().set_parallel(true).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
	_entrance.tween_property(self, "offset_transform_position:y", 0.0, 0.20)
	_entrance.tween_property(self, "modulate:a", 1.0, 0.15)


func speak(words: String) -> void:
	if _line_change:
		_line_change.kill()
	line.text = words
	line.visible_ratio = 1
	if not is_visible_in_tree() or DisplayServer.accessibility_should_reduce_animation():
		return
	line.visible_characters = 0
	_line_change = create_tween()
	_line_change.tween_property(line, "visible_ratio", 1.0, minf(0.28, words.length() * 0.012))
