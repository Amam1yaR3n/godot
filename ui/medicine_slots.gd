extends "res://ui/two_slot_picker.gd"

const Wallet := preload("res://characters/polo_man/wallet.gd")
const Vitals := preload("res://characters/polo_man/vitals.gd")
const Catalog := preload("res://characters/polo_man/medicine_catalog.gd")
const VitalsHUD := preload("res://ui/vitals_hud.gd")
const ACTIONS := [&"medicine_slot_1", &"medicine_slot_2"]
var wallet: Wallet
var vitals: Vitals
var _purchase_preview: Button


func _ready() -> void:
	_normal_style = PANEL.duplicate() as StyleBoxFlat
	_normal_style.content_margin_bottom = VitalsHUD.ICON_SIZE + 2
	super()
	for button: Button in [current_button, alternate_button]:
		button.add_theme_font_size_override("font_size", 10)
		button.expand_icon = true
		button.draw.connect(_draw_recovery.bind(button))
	_progress.position.y = current_button.custom_minimum_size.y - 3


func _draw_recovery(button: Button, slot := -1) -> void:
	if not wallet:
		return
	if slot < 0:
		slot = current_slot if button == current_button else 1 - current_slot
	var id := wallet.medicines[slot]
	if not id.is_empty():
		var at := Vector2(button.size.x * 0.5, button.size.y - VitalsHUD.ICON_SIZE - 3)
		VitalsHUD.draw_stat_icons(button, Catalog.stock[id].recovery_stats(), at, HORIZONTAL_ALIGNMENT_CENTER)


func bind(owner_wallet: Wallet, owner_vitals: Vitals) -> void:
	wallet = owner_wallet
	vitals = owner_vitals
	wallet.medicines_changed.connect(_refresh)
	_refresh()


func show_touch_icons(press_at := Vector2.INF) -> void:
	var right := position.x + size.x
	super(press_at)
	position.x = right - size.x


func _refresh() -> void:
	if not wallet:
		return
	_clear_preview()
	if _touch_icons and not _first_touch_rect.has_area() and wallet.medicines[current_slot].is_empty():
		current_slot = 1 if not wallet.medicines[1].is_empty() else 0
	_set_dose(alternate_button, 1 - current_slot)
	_set_dose(current_button, current_slot)
	if picker.visible and not _has_alternative():
		_close()
	else:
		_highlight()


func _set_dose(button: Button, slot: int) -> void:
	var id := wallet.medicines[slot]
	var empty := id.is_empty()
	button.disabled = empty
	button.icon = null if empty else Catalog.icon(id)
	button.text = "—" if empty and _touch_icons else ""
	button.self_modulate.a = 0.55 if empty else 1.0
	button.tooltip_text = "空药品栏" if empty else Catalog.stock[id].title
	button.queue_redraw()
	button.accessibility_name = "药品栏%d · %s" % [slot + 1, "空" if empty else Catalog.stock[id].title]


func present_replacement(slot: int) -> void:
	_clear_preview()
	if not is_visible_in_tree():
		return
	var target := current_button if slot == current_slot else alternate_button
	var hidden_choice := _touch_icons and target == alternate_button
	_purchase_preview = Button.new()
	var preview := _purchase_preview
	_style_button(preview, CHOICE_SIZE if hidden_choice else target.size)
	preview.mouse_filter = Control.MOUSE_FILTER_IGNORE
	preview.expand_icon = true
	preview.add_theme_font_size_override("font_size", 10)
	preview.add_theme_stylebox_override("normal", _selected_style)
	preview.draw.connect(_draw_recovery.bind(preview, slot))
	if hidden_choice:
		current_button.add_child(preview)
		preview.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
		preview.position = Vector2(roundf((current_button.size.x - CHOICE_SIZE.x) * 0.5), -CHOICE_SIZE.y - 4)
	else:
		target.add_child(preview)
	_set_dose(preview, slot)
	var receipt := preview.create_tween().set_ignore_time_scale(true)
	receipt.tween_interval(0.65)
	if not DisplayServer.accessibility_should_reduce_animation():
		receipt.tween_property(preview, "modulate:a", 0.0, 0.12)
	receipt.tween_callback(_clear_preview)


func _clear_preview() -> void:
	if is_instance_valid(_purchase_preview):
		_purchase_preview.get_parent().remove_child(_purchase_preview)
		_purchase_preview.queue_free()
		_purchase_preview = null


func _pointer_button(pointer: int, point: Vector2, pressed: bool, canceled: bool) -> bool:
	if pressed and not is_selecting() and (_entry_rect().has_point(point) or (not _touch_icons and alternate_button.get_global_rect().has_point(point))):
		_clear_preview()
	return super(pointer, point, pressed, canceled)


func _close() -> void:
	var restore_quick_dose := _first_touch_rect.has_area() and wallet and wallet.medicines[current_slot].is_empty()
	_clear_preview()
	super()
	if restore_quick_dose:
		_refresh()


func _has_alternative() -> bool:
	var other := wallet.medicines[1 - current_slot]
	return not other.is_empty() and other != wallet.medicines[current_slot]


func counter_reserved_rect() -> Rect2:
	if not _touch_icons:
		return get_global_rect()
	var entry := current_button.get_global_rect()
	if wallet and _has_alternative():
		return entry.merge(_alternate_rect())
	if is_instance_valid(_purchase_preview):
		return entry.merge(_purchase_preview.get_global_rect())
	return entry


func _select(slot: int) -> void:
	_close()
	if slot >= 0:
		current_slot = slot
		_refresh()


func _use(slot: int) -> void:
	_close()
	if wallet.use_medicine(slot, vitals):
		_flash(current_button if _touch_icons or slot == 0 else alternate_button)


func handle_input(event: InputEvent) -> bool:
	if not wallet or not is_visible_in_tree() or not can_process():
		return false
	for i in ACTIONS.size():
		if event.is_action_pressed(ACTIONS[i]):
			_use(i)
			return true
	return super(event)
