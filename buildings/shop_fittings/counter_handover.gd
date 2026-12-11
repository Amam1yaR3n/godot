extends RefCounted

signal drawer_emptied

const Stock := preload("res://buildings/shop_fittings/counter_cash_stock.gd")
const BUNDLE := preload("res://buildings/city_bank/interior/vault_cash_bundle.png")
const HAND := CharacterRig.Hand.RIGHT
const RAISED := Vector2(-28, -57)

var stock: Stock
var clerk: CharacterRig
var desk: Node2D
var origin: Vector2
var piles: Array[Sprite2D] = []
var _carried: Sprite2D
var _motion: Tween
var _palm_z: int


func setup(actor: CharacterRig, surface: Node2D, at: Vector2, funds: Stock) -> void:
	clerk = actor
	desk = surface
	origin = at
	stock = funds
	for i in stock.bundles.size():
		_show_bundle()


func _slot(index: int) -> Vector2:
	@warning_ignore("integer_division")
	return origin + Vector2((index % 2) * 8 - 4, -(index / 2) * 2)


func _show_bundle() -> void:
	var note := Sprite2D.new()
	note.texture = BUNDLE
	note.scale = Vector2(0.5, 0.5)
	note.position = _slot(piles.size())
	desk.add_child(note)
	piles.append(note)


func top_position() -> Vector2:
	return piles.back().global_position


func collect() -> int:
	var note: Sprite2D = piles.pop_back()
	note.hide()
	note.queue_free()
	return stock.collect_bundle()


func start() -> void:
	if _motion or stock.reserve == 0:
		return
	clerk.facing = CharacterRig.Facing.FRONT
	clerk.pose_hand(CharacterRig.Hand.LEFT, Vector2(28, -57), 0, false)
	clerk.pose_hand(HAND, RAISED, 0, false)
	_palm_z = clerk.hands[HAND].z_index
	_carried = Sprite2D.new()
	_carried.texture = BUNDLE
	_carried.show_behind_parent = true
	_carried.hide()
	clerk.grip(HAND).add_child(_carried)
	_next_bundle()


func _next_bundle() -> void:
	_motion = clerk.create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	_motion.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	var palm := clerk.hands[HAND]
	var source := Vector2(-16, -16)
	_motion.tween_property(palm, "position", source, 0.18)
	_motion.tween_callback(_lift)
	_motion.tween_method(_reach.bind(source), 0.0, 1.0, 0.32)
	_motion.tween_callback(_release)
	_motion.tween_interval(0.08)
	_motion.tween_property(palm, "position", RAISED, 0.24)
	_motion.tween_callback(_finish_bundle)


func _lift() -> void:
	clerk.hands[HAND].z_index = 1
	_carried.show()


func _reach(progress: float, source: Vector2) -> void:
	var end := clerk.body.to_local(desk.to_global(_slot(piles.size())))
	var at := source.lerp(end, progress) - Vector2(0, sin(PI * progress) * 8)
	clerk.pose_hand(HAND, at.round(), 0, false)


func _release() -> void:
	_carried.hide()
	stock.place_bundle()
	_show_bundle()
	if stock.reserve == 0:
		drawer_emptied.emit()


func _finish_bundle() -> void:
	if stock.reserve > 0:
		_next_bundle()
	else:
		stop()


func stop() -> void:
	if not _motion:
		return
	_motion.kill()
	_motion = null
	clerk.hands[HAND].z_index = _palm_z
	_carried.hide()
	_carried.queue_free()
