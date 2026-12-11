extends "res://buildings/corner_mart/interior/sunmart_interior.gd"

const Handover := preload("res://buildings/shop_fittings/counter_handover.gd")
const Security := preload("res://buildings/jewelry/jewelry_security.gd")

const Treasures := preload("res://buildings/jewelry/treasures.gd")
const Icons := preload("res://buildings/jewelry/goods_icons.gd")

const ROBBERY_STARS := 3
const GUARD_RANK := 3

signal display_collected
signal collected(label: String, value: int, icon: String, is_cash: bool, premium: bool)

@export var room_size := Vector2(330,222)
@export var restock_seconds := 240.0
@export var high_value := false
@export var risk_ceiling := 2

var pressure := 0.0
var register_area: Rect2
var handover := Handover.new()
var handover_active := false
var _cashier: Sprite2D
var robbed := false
var stock: Dictionary
var visit_record: Dictionary
var security: Security
var _fittings: Array[Sprite2D] = []
var intact_panes: Array[Sprite2D] = []
@onready var _glass_break_sound := AudioStreamPlayer.new()
@onready var _common_pickup_sound := AudioStreamPlayer.new()
@onready var _rare_pickup_sound := AudioStreamPlayer.new()
@onready var _picked_icon := Sprite2D.new()
var _treasure_case: Sprite2D
var _treasure_display: Sprite2D
var _treasure_id: String
var _opening: Sprite2D
var _reach_time := 0.0


func station_guard(at: Vector2) -> void:
	var guard := preload("res://characters/security/SecurityGuard.tscn").instantiate() as Security.Firearm.ArmedCharacter
	guard.appearance_seed = maxi(1, hash([scene_file_path, at]))
	guard.name = "ShopGuard"
	guard.position = at
	guard.z_index = 0
	guard.collision_layer = 0
	guard.collision_mask = $Room/Player.collision_mask
	$Room.add_child(guard)


func _enter_tree() -> void:
	for actor in $Room.get_children():
		if actor.is_in_group(&"security_guards"):
			actor.fixed_equipment_rank = GUARD_RANK
			actor.prepare_appearance()


func _ready() -> void:
	super()
	if robbed or visit_record.has("broken_panes") or not stock.is_empty() or visit_record.has("report_sequence"):
		bubbles.end_shop_service()
	security = Security.new()
	security.setup(self, visit_record)
	_glass_break_sound.stream = preload("res://buildings/jewelry/glass_break.wav")
	_glass_break_sound.volume_db = -6.0
	_glass_break_sound.max_polyphony = 3
	add_child(_glass_break_sound)
	_common_pickup_sound.stream = preload("res://buildings/jewelry/pickup_common.wav")
	_rare_pickup_sound.stream = preload("res://buildings/jewelry/pickup_rare.wav")
	add_child(_common_pickup_sound)
	add_child(_rare_pickup_sound)
	_picked_icon.hide()
	_picked_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_picked_icon.z_index = 4
	$Room.add_child(_picked_icon)
	visitor.melee_hit.connect(_officer_hit.bind(Security.Combat.melee_damage()))
	_treasure_id = Treasures.delivery(scene_file_path.get_file().get_basename(), visit_record)
	var piece: Dictionary = Treasures.PIECES.get(_treasure_id, {})
	for child in $Room.get_children():
		if child.is_in_group("jewelry_fixtures"):
			_fittings.append(child)
			var stock_frame: int = stock.get(child.name, 0)
			child.frame = stock_frame
			if child.name == piece.get("case", &""):
				_display_treasure(child, piece)
			if child.get_meta("glass", false):
				var pane := Sprite2D.new()
				pane.name = "Glass"
				pane.texture = child.get_meta("pane", preload("res://buildings/jewelry/case_glass.png"))
				pane.centered = false
				pane.offset = child.offset
				pane.hframes = 3
				if stock_frame > 0 or visit_record.get("broken_panes", {}).has(child.name):
					pane.frame = 2
				else:
					intact_panes.append(pane)
				child.add_child(pane)
			if int(child.get_meta("kind")) == 1:
				_cashier = child
				_set_register_footprint(_cashier)
				register_area = Rect2(child.position - Vector2(30,0), Vector2(60,28))
	if visit_record.has("counter_cash"):
		start_handover()


func start_handover() -> void:
	var funds: Handover.Stock = visit_record.get("counter_cash")
	if handover_active or (_cashier.frame == 2 and (not funds or funds.bundles.is_empty())):
		return
	handover_active = true
	if not funds:
		funds = Handover.Stock.new()
		funds.cash = _cashier.get_meta("price")
		funds.bundle_value = ceili(funds.cash / 4.0)
		visit_record.counter_cash = funds
	var desk: Sprite2D = $Room/CashierDesk
	handover.setup(bubbles.clerk, desk, Vector2(-4, -31), funds)
	if _cashier.frame == 0:
		_cashier.frame = 1
		stock[_cashier.name] = 1
		_animate_opening(_cashier)
	handover.drawer_emptied.connect(_empty_register)
	if funds.reserve == 0:
		_empty_register()
	handover.start()


func _empty_register() -> void:
	_cashier.frame = 2
	stock[_cashier.name] = 2


func _display_treasure(fixture: Sprite2D, piece: Dictionary) -> void:
	# Keep all local layers on the same sorting foot as the furniture.
	var taken := fixture.frame == 2
	fixture.texture = load("res://buildings/jewelry/treasures/mounts/%s.png" % _treasure_id)
	fixture.frame = 2 if taken else 0
	if _treasure_id == "chaos_emeralds":
		var tray := Sprite2D.new()
		tray.texture = Treasures.texture("emerald_tray")
		tray.scale = Treasures.SCALE
		tray.position = piece.at
		fixture.add_child(tray)
	if fixture.frame == 2:
		return
	_treasure_case = fixture
	_treasure_display = Sprite2D.new()
	_treasure_display.texture = Treasures.texture(_treasure_id)
	_treasure_display.scale = Treasures.SCALE
	_treasure_display.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_treasure_display.position = piece.at
	fixture.add_child(_treasure_display)
	var front := Sprite2D.new()
	front.name = "FrontFittings"
	front.centered = false
	front.offset = fixture.offset
	front.texture = fixture.texture
	front.hframes = fixture.hframes
	front.frame = 1
	fixture.add_child(front)


func _frame_room() -> void:
	var zoom := WalkCamera.WALK_ZOOM
	var origin := (get_viewport().get_visible_rect().size - room_size * zoom) * 0.5
	transform = Transform2D(0, Vector2.ONE * zoom, 0, origin.round())


func nearby_fixture() -> Sprite2D:
	var nearest: Sprite2D
	var best := 1.0
	for fixture in _fittings:
		if fixture.frame == 2 and (fixture != _cashier or handover.piles.is_empty()):
			continue
		var half_width := float(fixture.get_meta("width")) / 2
		var foot := fixture.position
		var point := visitor.position.clamp(foot - Vector2(half_width,15), foot + Vector2(half_width,0))
		var score := visitor.position.distance_squared_to(point) / (22.0 * 22.0)
		if fixture == _cashier:
			score = minf(score, _register_distance_squared() / (REGISTER_REACH * REGISTER_REACH))
		if score < best:
			nearest = fixture
			best = score
	return nearest


func _closed_glass(fixture: Sprite2D) -> bool:
	var pane := fixture.get_node_or_null("Glass") as Sprite2D
	return pane != null and pane.frame < 2


func break_pane(pane: Sprite2D) -> void:
	if not intact_panes.has(pane):
		return
	intact_panes.erase(pane)
	visit_record.get_or_add("broken_panes", {})[pane.get_parent().name] = true
	visit_record.away = 0.0
	security.begin_incident()
	pane.frame = 1
	_glass_break_sound.play()
	var fracture := pane.create_tween()
	fracture.tween_interval(0.12)
	fracture.tween_callback(pane.set_frame.bind(2))


func _context_label() -> String:
	var fixture := nearby_fixture()
	if fixture:
		if fixture == _cashier and handover_active:
			return "" if handover.piles.is_empty() else "取走现金"
		if _closed_glass(fixture):
			return "先击碎玻璃"
		if fixture == _treasure_case:
			return "取走" + str(Treasures.PIECES[_treasure_id].name)
		var kind := int(fixture.get_meta("kind"))
		if kind > 0 and fixture.frame == 0:
			return "打开" + str(fixture.get_meta("label"))
		if kind == 1:
			return "取走现金"
		return "搜刮" + str(fixture.get_meta("label"))
	return super()


func _interact() -> bool:
	var fixture := nearby_fixture()
	if not fixture:
		return super()
	if _reach_time > 0.0 or _opening == fixture or _closed_glass(fixture):
		return true
	if fixture == _cashier and handover_active:
		if not handover.piles.is_empty():
			visitor.aim_hand_at(CharacterRig.Hand.RIGHT, handover.top_position())
			_reach_time = 0.18
			var amount := handover.collect()
			collected.emit("现金", amount, "cash", true, false)
		return true
	var kind := int(fixture.get_meta("kind"))
	var price := int(fixture.get_meta("price"))
	if high_value:
		security.begin_incident()
	elif stock.is_empty():
		bubbles.end_shop_service()
	fixture.frame += 1
	var is_treasure := fixture == _treasure_case
	var was_solo := is_treasure or bool(fixture.get_meta("solo", false))
	stock[fixture.name] = 2 if was_solo else fixture.frame
	if is_treasure:
		_treasure_display.hide()
		fixture.get_node("FrontFittings").hide()
		fixture.frame = 2
		_treasure_case = null
	elif was_solo:
		var lift := create_tween()
		lift.tween_interval(0.16)
		lift.tween_callback(fixture.set_frame.bind(2))
	if kind != 0 and fixture.frame == 1:
		_animate_opening(fixture)
	var hand_target := fixture.global_position - Vector2(0,28)
	var pickup_origin := fixture.position - Vector2(0,32)
	if fixture.has_meta(&"cash_slot"):
		var cash_slot: Vector2 = fixture.get_meta(&"cash_slot")
		hand_target = fixture.to_global(fixture.offset + cash_slot)
		pickup_origin = $Room.to_local(hand_target)
	visitor.aim_hand_at(CharacterRig.Hand.RIGHT, hand_target)
	_reach_time = 0.18
	if kind == 0 or fixture.frame == 2:
		if is_treasure:
			_rare_pickup_sound.play()
		elif kind != 1:
			_common_pickup_sound.play()
		var icon_key := str(fixture.get_meta("icon"))
		if kind == 0 and fixture.frame == 1:
			icon_key = fixture.get_meta("icons")[0]
		_picked_icon.texture = _treasure_display.texture if is_treasure else Icons.texture(icon_key)
		_picked_icon.scale = Treasures.SCALE if is_treasure else Vector2.ONE
		_picked_icon.position = pickup_origin
		_picked_icon.show()
		var lift := create_tween()
		lift.tween_property(_picked_icon,"position",visitor.position - Vector2(0,27),0.16)
		lift.tween_callback(_picked_icon.hide)
		if is_treasure:
			var piece: Dictionary = Treasures.PIECES[_treasure_id]
			collected.emit(piece.name, piece.price, _treasure_id, false, true)
		elif kind == 0:
			var names: Array = fixture.get_meta("items")
			var icons: Array = fixture.get_meta("icons")
			var first := names.size()-1 if fixture.frame==2 else 0
			var end := names.size() if fixture.frame==2 or was_solo else names.size()-1
			var share := floori(float(price)/float(end-first))
			for i in range(first,end):
				var amount := price-share*(end-first-1) if i==end-1 else share
				collected.emit(names[i],amount,icons[i],false,amount>=450)
		else:
			collected.emit("现金", price, icon_key, true, false)
		if is_treasure or kind == 0:
			display_collected.emit()
	update_item_controls()
	return true


func _physics_process(delta: float) -> void:
	if _reach_time > 0.0:
		_reach_time -= delta
		if _reach_time <= 0.0:
			visitor.rest_hand(CharacterRig.Hand.RIGHT)
	super(delta)
	if security:
		security.advance(delta)


func _touch_action(key: StringName) -> void:
	if not security or not security.action(key):
		super(key)


func _unhandled_input(event: InputEvent) -> void:
	if security and security.handle_weapon_input(event):
		get_viewport().set_input_as_handled()
	else:
		super(event)


func update_item_controls() -> void:
	if security and security.game and touch:
		touch.set_holding_item(held_item != null)
		touch.set_state(not held_item, _context_label(), "", -1.0, security.game._equipped,
				security.game.ammo_label.text, not vitals.exhausted, false, "", security.can_reload())
	else:
		super()


func _officer_hit(damage := 12, gun: Texture2D = null) -> void:
	vitals.take_damage(damage, gun)
	visitor.flash_on_hit()


func _animate_opening(fixture: Sprite2D) -> void:
	var sprite := Sprite2D.new()
	sprite.texture = load(fixture.texture.resource_path.get_basename() + "_opening.png")
	sprite.hframes = 7
	sprite.centered = false
	sprite.offset = fixture.offset
	fixture.add_child(sprite)
	# Only the swing frames should be visible while the door crosses the aperture.
	fixture.self_modulate.a = 0
	_opening = fixture
	var tween := create_tween()
	tween.tween_method(func(f: float): sprite.frame = clampi(roundi(f),0,6), 0.0, 6.0, 0.24)
	tween.tween_callback(func():
		fixture.self_modulate.a = 1
		sprite.queue_free()
		if _opening == fixture:
			_opening = null)
