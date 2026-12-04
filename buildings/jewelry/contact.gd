extends CanvasLayer
## The sale is committed by the confirmation action, after inspecting the carried goods.
signal closed
var ledger: RefCounted
var wallet: Node
var wanted: Node
var confirm := Button.new()


func _ready() -> void:
	layer = 18
	process_mode = PROCESS_MODE_ALWAYS
	var dim := ColorRect.new()
	dim.color = Color(0.13,0.16,0.16,0.84)
	add_child(dim)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	dim.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var panel := PanelContainer.new()
	center.add_child(panel)
	var list := VBoxContainer.new()
	panel.add_child(list)
	var title := Label.new()
	title.text = "交付赃物"
	list.add_child(title)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(242,clampi(ledger.bag.size()*28+3,32,142))
	list.add_child(scroll)
	var rows := VBoxContainer.new()
	rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(rows)
	for label: String in ledger.bag:
		var lot: Dictionary = ledger.bag[label]
		var row := HBoxContainer.new()
		rows.add_child(row)
		var image := TextureRect.new()
		image.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		image.texture = preload("res://ui/jewelry_diamond.png") if label == ledger.COMMON else ledger.Treasures.texture(lot.icon)
		image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		image.custom_minimum_size = Vector2(28,28)
		row.add_child(image)
		var name_label := Label.new()
		name_label.text = "%s ×%d" % [label,lot.quantity] if label != ledger.COMMON and lot.quantity > 1 else label
		name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(name_label)
		var value := Label.new()
		value.text = "$%d" % lot.value
		value.modulate = Color("#a5d5a2")
		row.add_child(value)
	var buttons := HBoxContainer.new()
	list.add_child(buttons)
	var back := Button.new()
	back.text = "离开"
	buttons.add_child(back)
	back.pressed.connect(close)
	buttons.add_child(confirm)
	confirm.text = "出售  $%d" % ledger.value()
	confirm.modulate = Color("#a5d5a2")
	confirm.pressed.connect(sell)
	confirm.grab_focus()
	get_tree().paused = true


func sell() -> void:
	ledger.sell(wallet,wanted.level)
	close()


func close() -> void:
	get_tree().paused = false
	closed.emit()
	queue_free()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()
