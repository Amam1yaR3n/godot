extends "res://ui/two_slot_picker.gd"

signal equip_requested(action: StringName)

const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const ACTIONS := [&"equip_grenade", &"equip_sticky"]
var inventory: Arsenal
var sticky_armed := false
var _equipped: Texture2D
var _quantities := Vector2i(-1, -1)


func _ready() -> void:
	super()
	for button: Button in [current_button, alternate_button]:
		var row := HBoxContainer.new()
		row.name = "Contents"
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.alignment = BoxContainer.ALIGNMENT_CENTER
		row.add_theme_constant_override("separation", 3)
		button.add_child(row)
		row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var icon := TextureRect.new()
		icon.name = "Icon"
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(icon)
		var quantity := Label.new()
		quantity.name = "Quantity"
		quantity.mouse_filter = Control.MOUSE_FILTER_IGNORE
		quantity.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		quantity.add_theme_font_size_override("font_size", 10)
		quantity.add_theme_color_override("font_outline_color", Color(0.1, 0.1, 0.1))
		quantity.add_theme_constant_override("outline_size", 2)
		row.add_child(quantity)


func sync(arsenal: Arsenal, equipped: Texture2D, armed: bool) -> void:
	var active := Arsenal.EXPLOSIVES.find(equipped)
	var explosive := equipped if active >= 0 else null
	var counts := Vector2i(arsenal.charges[Arsenal.GRENADE], arsenal.charges[Arsenal.STICKY])
	if inventory == arsenal and counts == _quantities and explosive == _equipped and armed == sticky_armed:
		return
	inventory = arsenal
	_quantities = counts
	_equipped = explosive
	sticky_armed = armed
	if active >= 0:
		current_slot = active
	elif not _available(current_slot) and _available(1 - current_slot):
		current_slot = 1 - current_slot
	_refresh()


func _refresh() -> void:
	if not inventory:
		return
	var first_slot := current_slot if _touch_icons else 0
	_set_item(current_button, first_slot)
	_set_item(alternate_button, 1 - first_slot)
	if picker.visible and not _has_alternative():
		_close()
	_highlight()


func _available(slot: int) -> bool:
	var item: Texture2D = Arsenal.EXPLOSIVES[slot]
	return inventory.charges[item] > 0 or (item == Arsenal.STICKY and sticky_armed)


func _set_item(button: Button, slot: int) -> void:
	var item: Texture2D = Arsenal.EXPLOSIVES[slot]
	var icon: TextureRect = button.get_node("Contents/Icon")
	var quantity: Label = button.get_node("Contents/Quantity")
	var armed := item == Arsenal.STICKY and sticky_armed
	var width := 17.0 if armed else 24.0
	var scale_factor := minf(width / item.get_width(), 21.0 / item.get_height())
	icon.texture = item
	icon.custom_minimum_size = (item.get_size() * scale_factor).round()
	quantity.text = "引爆" if armed else str(inventory.charges[item])
	button.tooltip_text = Arsenal.EXPLOSIVE_DATA[item].name
	button.accessibility_name = "%s %s" % [button.tooltip_text, quantity.text]
	button.disabled = not _available(slot) and not (_touch_icons and button == current_button and _has_alternative())
	button.modulate.a = 1.0 if _available(slot) or item == _equipped else 0.5


func _has_alternative() -> bool:
	return inventory != null and _available(1 - current_slot)


func _highlight() -> void:
	super()
	if _equipped:
		var selected := current_button if _touch_icons or _equipped == Arsenal.GRENADE else alternate_button
		if not _touch_icons or _equipped == Arsenal.EXPLOSIVES[current_slot]:
			selected.add_theme_stylebox_override("normal", _selected_style)


func _use(slot: int) -> void:
	_close()
	if inventory and _available(slot):
		equip_requested.emit(ACTIONS[slot])
