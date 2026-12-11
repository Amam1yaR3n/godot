extends CanvasLayer

const Names := preload("res://vehicles/vehicle_names.gd")
const Paint := preload("res://vehicles/body_paint.gd")
const Wanted := preload("res://world/main_island/wanted.gd")
const Wallet := preload("res://characters/polo_man/wallet.gd")
const SPEEDS := [1, 2, 4, 8]
const TIME_MULTIPLIERS := [1, 5, 15, 60]

@onready var game := get_parent()
@onready var base_speed: float = game.walk_speed
@onready var wanted: Wanted = game.get_node("Wanted")
@onready var model: OptionButton = %Model
@onready var paint: OptionButton = %Paint
@onready var cash: LineEdit = %Cash
@onready var status: Label = %Status
var selected_scene: PackedScene
var reserved_bays: Array[Rect2] = []


func _input(event: InputEvent) -> void:
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	var toggle_key: bool = event.keycode == KEY_F2 or event.physical_keycode == KEY_F2
	if event.get_modifiers_mask() == 0:
		toggle_key = toggle_key or event.keycode == KEY_K or event.physical_keycode == KEY_K
	if toggle_key:
		if visible:
			_close()
		elif not get_tree().paused and not game._death_pending and not game.minimap.expanded:
			_open()
		get_viewport().set_input_as_handled()
	elif visible and event.keycode == KEY_ESCAPE:
		_close()
		get_viewport().set_input_as_handled()


func _open() -> void:
	if model.item_count == 0:
		_populate()
	cash.text = str(game.arsenal.wallet.balance)
	%Stars.select(wanted.level)
	%Ammo.set_pressed_no_signal(game.arsenal.unlimited_ammo)
	%Protection.set_pressed_no_signal(game.test_vehicle_protection)
	%Spawn.disabled = game._shop != null
	%Spawn.text = "请在街上生成" if %Spawn.disabled else "生成车辆"
	status.hide()
	game._set_aim_cursor(false)
	var indoor = game._shop_weapons()
	if indoor:
		indoor.aim_cursor(false)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = true
	show()
	model.grab_focus()


func _close() -> void:
	get_viewport().gui_release_focus()
	hide()
	get_tree().paused = false


func _exit_tree() -> void:
	if visible:
		get_tree().paused = false


func _populate() -> void:
	var folders := PackedStringArray(["res://street_props/yard_life"])
	for entry in ResourceLoader.list_directory("res://vehicles"):
		if entry.ends_with("/"):
			folders.append("res://vehicles".path_join(entry))
	var paths: Dictionary[String, String] = {}
	for folder in folders:
		for file in ResourceLoader.list_directory(folder):
			if file.ends_with(".tscn") and Names.MODELS.has(file.get_basename()):
				paths[file.get_basename()] = folder.path_join(file)
	for key: String in Names.MODELS:
		if paths.has(key):
			var info: Array = Names.MODELS[key]
			model.add_item("%s · %s" % [info[1], info[2]])
			model.set_item_metadata(model.item_count - 1, paths[key])
			if key == "CompactSedan":
				model.select(model.item_count - 1)
	paint.add_item("原厂")
	for color: String in Paint.NAMES:
		paint.add_item(color)
	for stars in range(Wanted.MAX_LEVEL + 1):
		%Stars.add_item(str(stars))
	for multiplier in SPEEDS:
		%Speed.add_item("%d×" % multiplier)
	for multiplier in TIME_MULTIPLIERS:
		%TimeSpeed.add_item("%d×" % multiplier, multiplier)
	_select_model(model.selected)


func _select_model(index: int) -> void:
	selected_scene = load(model.get_item_metadata(index))
	var sample := selected_scene.instantiate() as VehicleChassis
	var sprite: Sprite2D = sample.get_node("Sprite")
	paint.disabled = not Paint.INKS.has(Paint.texture_key(sprite.texture))
	if paint.disabled:
		paint.select(0)
	sample.free()
	status.hide()


func _spawn() -> void:
	if game._shop:
		return
	var vehicle := selected_scene.instantiate() as VehicleChassis
	var near: Vector2 = game.car.global_position if game._driving else game.player.global_position
	var spot: Dictionary = game.traffic.delivery_spot(vehicle, near, _reserve_bay)
	if spot.is_empty():
		vehicle.free()
		_message("附近道路无空位")
		return
	var objects: Node2D = game.get_node("Objects")
	vehicle.position = objects.to_local(spot.position)
	vehicle.heading = spot.heading
	objects.add_child(vehicle, true)
	if paint.selected > 0 and not paint.disabled:
		Paint.apply(vehicle, paint.selected - 1)
	_message("%s已生成" % Names.model_name(vehicle))


# Paused physics has not indexed bodies spawned since the panel was opened.
func _reserve_bay(bounds: Rect2) -> bool:
	for other in reserved_bays:
		if bounds.intersects(other):
			return false
	if reserved_bays.is_empty():
		get_tree().create_timer(0.0, false, true).timeout.connect(reserved_bays.clear)
	reserved_bays.append(bounds)
	return true


func _set_cash() -> void:
	_submit_cash(cash.text)


func _submit_cash(value: String) -> void:
	var digits := value.strip_edges()
	if not digits.is_valid_int() or digits.begins_with("-") or digits.begins_with("+"):
		_message("请输入非负整数")
		return
	digits = digits.lstrip("0")
	if digits.is_empty():
		digits = "0"
	if digits.length() > 19 or (digits.length() == 19 and digits > str(Wallet.MAX_AMOUNT)):
		_message("金额超出上限")
		return
	var amount := digits.to_int()
	if not game.vehicle_registry.save(amount):
		_message("金额保存失败")
		return
	var wallet: Wallet = game.arsenal.wallet
	wallet.balance = amount
	wallet.balance_changed.emit(amount)
	cash.text = str(amount)
	_message("金额已设置")


func _set_stars(stars: int) -> void:
	wanted.set_test_level(stars)
	status.hide()


func _set_speed(index: int) -> void:
	game.walk_speed = base_speed * SPEEDS[index]
	if game._shop:
		game._shop.walk_speed = game.walk_speed
	status.hide()


func _set_time_speed(index: int) -> void:
	game._clock.time_multiplier = %TimeSpeed.get_item_id(index)
	status.hide()


func _set_ammo(enabled: bool) -> void:
	game.arsenal.unlimited_ammo = enabled
	if enabled:
		if game._reload:
			game._end_reload()
		game._reload_after_pump = false
		var indoor = game._shop_weapons()
		if indoor:
			indoor._reload_time = 0.0
	game._update_ammo(false)


func _set_protection(enabled: bool) -> void:
	game.test_vehicle_protection = enabled
	if game._driving:
		game.car.condition.test_protection = enabled


func _message(caption: String) -> void:
	status.text = caption
	status.show()
