extends "res://buildings/corner_mart/interior/sunmart_interior.gd"

const Security := preload("res://buildings/jewelry/jewelry_security.gd")

const Treasures := preload("res://buildings/jewelry/treasures.gd")
const Icons := preload("res://buildings/jewelry/goods_icons.gd")

const ROBBERY_STARS := 3

signal collected(label: String, value: int, icon: String, is_cash: bool, premium: bool)

@export var room_size := Vector2(330,222)
@export var restock_seconds := 240.0
@export var high_value := false
@export var risk_ceiling := 2

var warning := preload("res://buildings/jewelry/door_warning.gd").new()
var pressure := 0.0
var register_area: Rect2
var robbed := false
var stock: Dictionary
var visit_record: Dictionary
var security: Security
var _fittings: Array[Sprite2D] = []
var _picked_icon := Sprite2D.new()
var _treasure_case: Sprite2D
var _treasure_display: Sprite2D
var _treasure_id: String
var _opening: Sprite2D
var _reach_time := 0.0


func security_stars() -> int:
	var wanted := get_parent().get_node_or_null("Wanted")
	return maxi(ROBBERY_STARS, wanted.level) if wanted else ROBBERY_STARS


func _enter_tree() -> void:
	if high_value:
		var stars := security_stars()
		for actor in $Room.get_children():
			if actor.is_in_group(&"security_guards"):
				actor.prepare_appearance(stars)


func _ready() -> void:
	super()
	if robbed or not stock.is_empty() or visit_record.has("report_sequence"):
		bubbles.end_shop_service()
	if high_value:
		security = Security.new()
		security.setup(self, visit_record)
	add_child(warning)
	_picked_icon.hide()
	_picked_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_picked_icon.z_index = 4
	$Room.add_child(_picked_icon)
	visitor.melee_hit.connect(_officer_hit)
	_treasure_id = Treasures.delivery(scene_file_path.get_file().get_basename(), visit_record)
	var piece: Dictionary = Treasures.PIECES.get(_treasure_id, {})
	for child in $Room.get_children():
		if child.is_in_group("jewelry_fixtures"):
			_fittings.append(child)
			child.frame = stock.get(child.name, 0)
			if child.name == piece.get("case", &""):
				_display_treasure(child, piece)
			if child.get_meta("glass", false):
				var pane := Sprite2D.new()
				pane.name = "Glass"
				pane.texture = child.get_meta("pane", preload("res://buildings/jewelry/case_glass.png"))
				pane.centered = false
				pane.offset = child.offset
				pane.hframes = 3
				pane.frame = 2 if child.frame > 0 else 0
				child.add_child(pane)
			if int(child.get_meta("kind")) == 1:
				register_area = Rect2(child.position - Vector2(30,0), Vector2(60,28))


func _display_treasure(fixture: Sprite2D, piece: Dictionary) -> void:
	# Empty upholstery sits below the merchandise and the original glass pane.
	var empty := Sprite2D.new()
	empty.centered = false
	empty.texture = fixture.texture
	empty.hframes = fixture.hframes
	empty.frame = 2
	empty.offset = fixture.offset
	fixture.self_modulate.a = 0
	fixture.add_child(empty)
	if _treasure_id == "chaos_emeralds":
		var tray := Sprite2D.new()
		tray.texture = Treasures.texture("emerald_tray")
		tray.scale = Treasures.SCALE
		tray.position = piece.at
		empty.add_child(tray)
	if fixture.frame == 2:
		return
	_treasure_case = fixture
	_treasure_display = Sprite2D.new()
	_treasure_display.texture = Treasures.texture(_treasure_id)
	_treasure_display.scale = Treasures.SCALE
	_treasure_display.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_treasure_display.position = piece.at
	empty.add_child(_treasure_display)


func _frame_room() -> void:
	var zoom := WalkCamera.WALK_ZOOM
	var origin := (get_viewport().get_visible_rect().size - room_size * zoom) * 0.5
	transform = Transform2D(0, Vector2.ONE * zoom, 0, origin.round())


func nearby_fixture() -> Sprite2D:
	var nearest: Sprite2D
	var best := 22.0
	for fixture in _fittings:
		if fixture.frame == 2:
			continue
		var half_width := float(fixture.get_meta("width")) / 2
		var foot := fixture.position
		var point := visitor.position.clamp(foot - Vector2(half_width,15), foot + Vector2(half_width,0))
		var distance := visitor.position.distance_to(point)
		if distance < best:
			nearest = fixture
			best = distance
	return nearest


func _context_label() -> String:
	var fixture := nearby_fixture()
	if fixture:
		if fixture == _treasure_case:
			return "取走" + str(Treasures.PIECES[_treasure_id].name)
		var kind := int(fixture.get_meta("kind"))
		if kind > 0 and fixture.frame == 0:
			return "打开" + str(fixture.get_meta("label"))
		if kind == 1:
			return "取走现金"
		if kind == 2:
			return "取走" + str(fixture.get_meta("safe_contents"))
		return "搜刮" + str(fixture.get_meta("label"))
	return super()


func _interact() -> bool:
	var fixture := nearby_fixture()
	if not fixture:
		return super()
	if _reach_time > 0.0 or _opening == fixture:
		return true
	var kind := int(fixture.get_meta("kind"))
	var price := int(fixture.get_meta("price"))
	if security:
		security.begin_incident()
	elif stock.is_empty():
		bubbles.end_shop_service()
	fixture.frame += 1
	var glass := fixture.get_node_or_null("Glass") as Sprite2D
	if glass and glass.frame == 0:
		glass.frame = 1
		var fracture := create_tween()
		fracture.tween_interval(0.12)
		fracture.tween_callback(glass.set_frame.bind(2))
	var is_treasure := fixture == _treasure_case
	var was_solo := is_treasure or bool(fixture.get_meta("solo", false))
	stock[fixture.name] = 2 if was_solo else fixture.frame
	if is_treasure:
		_treasure_display.hide()
		fixture.frame = 2
		_treasure_case = null
	elif was_solo:
		var lift := create_tween()
		lift.tween_interval(0.16)
		lift.tween_callback(fixture.set_frame.bind(2))
	if kind != 0 and fixture.frame == 1:
		_animate_opening(fixture)
	visitor.aim_hand_at(CharacterRig.Hand.RIGHT, fixture.global_position - Vector2(0,28))
	_reach_time = 0.18
	if kind == 0 or fixture.frame == 2:
		var icon_key := str(fixture.get_meta("icon"))
		if kind == 0 and fixture.frame == 1:
			icon_key = fixture.get_meta("icons")[0]
		_picked_icon.texture = _treasure_display.texture if is_treasure else Icons.texture(icon_key)
		_picked_icon.scale = Treasures.SCALE if is_treasure else Vector2.ONE
		_picked_icon.position = fixture.position - Vector2(0,32)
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
			var contents := str(fixture.get_meta("safe_contents")) if kind==2 else "现金"
			collected.emit(contents,price,icon_key,kind==1,kind==2)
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
				security.game.ammo_label.text, not vitals.exhausted)
	else:
		super()


func _officer_hit(damage := 12, gun: Texture2D = null) -> void:
	vitals.take_damage(damage, gun)
	visitor.flash_on_hit()
	outfit.play(ActionPoses.Action.HIT)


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
