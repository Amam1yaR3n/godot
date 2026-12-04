extends Node

signal strike(punch: int)

enum Action { IDLE, MELEE, HIT }
enum Punch { STRAIGHT, SWING, RISE }

const MELEE_BODY := preload("res://characters/polo_man/melee.png")
const HIT_BODY := preload("res://characters/polo_man/hit.png")
const Vitals := preload("res://characters/polo_man/vitals.gd")
# End times for the five drawings, in seconds.
const PUNCH_ENDS := [
	[0.060, 0.135, 0.205, 0.285, 0.395],
	[0.055, 0.115, 0.195, 0.270, 0.385],
	[0.075, 0.165, 0.255, 0.350, 0.490],
]
const LINK_GRACE := 0.15
const HIT_END := [0.045, 0.125, 0.205, 0.295, 0.390]

# Each key pairs the acting and supporting hands (x,y) in local rig pixels.
# Rows correspond to front, back and right. The second punch swaps hands.
const STRAIGHT_HANDS := [
	[Vector4(-21,-28,22,-28), Vector4(-28,-38,16,-35), Vector4(-23,-2,16,-32), Vector4(-20,-13,18,-31), Vector4(-21,-22,22,-24)],
	[Vector4(23,-30,-22,-26), Vector4(29,-18,-17,-35), Vector4(32,-74,-21,-31), Vector4(28,-53,-22,-29), Vector4(24,-30,-23,-23)],
	[Vector4(7,-31,12,-29), Vector4(-15,-37,11,-36), Vector4(44,-39,2,-32), Vector4(29,-35,4,-30), Vector4(5,-25,4,-24)]
]
const SWING_HANDS := [
	[Vector4(24,-31,-17,-29), Vector4(36,-34,-13,-33), Vector4(-19,-34,-15,-24), Vector4(-26,-31,-18,-25), Vector4(19,-24,-22,-24)],
	[Vector4(-23,-31,21,-27), Vector4(-38,-37,17,-31), Vector4(18,-61,19,-27), Vector4(30,-45,20,-25), Vector4(-20,-27,22,-24)],
	[Vector4(8,-28,7,-33), Vector4(-17,-29,11,-37), Vector4(37,-48,4,-29), Vector4(23,-40,2,-26), Vector4(4,-26,2,-25)],
]
const RISE_HANDS := [
	[Vector4(-20,-22,17,-31), Vector4(-26,-10,18,-26), Vector4(-18,-54,13,-29), Vector4(-17,-46,17,-28), Vector4(-23,-25,21,-24)],
	[Vector4(20,-23,-19,-29), Vector4(27,-13,-20,-26), Vector4(23,-75,-19,-31), Vector4(22,-63,-19,-29), Vector4(24,-26,-23,-24)],
	[Vector4(8,-24,4,-32), Vector4(4,-10,3,-29), Vector4(25,-64,0,-31), Vector4(20,-51,0,-29), Vector4(6,-27,1,-25)],
]
const PUNCH_HANDS := [STRAIGHT_HANDS, SWING_HANDS, RISE_HANDS]
const HIT_HANDS := [
	[Vector4(-25,-22,26,-21), Vector4(-23,-26,26,-24), Vector4(-22,-24,24,-23), Vector4(-24,-22,25,-21), Vector4(-26,-20,26,-20)],
	[Vector4(25,-22,-26,-21), Vector4(23,-25,-26,-23), Vector4(22,-23,-24,-22), Vector4(24,-21,-25,-21), Vector4(26,-20,-26,-20)],
	[Vector4(-4,-22,-5,-21), Vector4(-6,-26,-8,-23), Vector4(-2,-24,-6,-22), Vector4(-2,-22,-5,-21), Vector4(-4,-20,-4,-20)]
]

@onready var rig := get_parent() as CharacterRig
var melee_body := MELEE_BODY
var hit_body := HIT_BODY
var base_clothing := {}
var current := Action.IDLE
var _elapsed := 0.0
var _frame := 0
var _entry_hands: Vector4
var _delivered := false
var _punch := Punch.STRAIGHT
var _queued := 0
var _grace := 0.0
var _ends: Array
var _hand_keys: Array
var _lead: CharacterRig.Hand
var _support: CharacterRig.Hand


func update_breathing_pose(vitals: Vitals, on_foot := true) -> void:
	if not vitals.exhausted or not on_foot or current != Action.IDLE:
		if rig.body.scale.y != 1.0:
			rig.body.scale.y = 1.0
		return
	var fatigue := vitals.fatigue
	# Dip at the shoulders, keeping the hem planted at the rig origin.
	var exhale := 0.5 + 0.5 * cos(TAU * vitals.breath_phase)
	var dip := roundf(lerpf(1.0, 4.0, fatigue) + exhale * lerpf(3.0, 7.0, fatigue))
	rig.body.scale.y = 1.0 - dip / absf(rig.body_offset.y)


func wear_armor(model: String) -> void:
	if model.is_empty() and base_clothing.is_empty():
		return
	var directory := "res://characters/armor/%s/" % model
	for part: String in ["front", "back", "side", "walk", "run", "seated"]:
		var property := part + "_texture"
		if not base_clothing.has(property):
			base_clothing[property] = rig.get(property)
		if base_clothing[property]:
			rig.set(property, base_clothing[property] if model.is_empty() else load(directory + part + ".png"))
	melee_body = MELEE_BODY if model.is_empty() else load(directory + "melee.png")
	hit_body = HIT_BODY if model.is_empty() else load(directory + "hit.png")
	rig.refresh_artwork()
	if current != Action.IDLE:
		_pose()
	if model.is_empty():
		base_clothing.clear()


func queue_punch() -> void:
	# Keep fast triple taps, but never bank a second full chain.
	_queued = mini(_queued + 1, maxi(1, Punch.RISE - _punch))


func play(action: Action) -> void:
	if action == Action.MELEE and _grace > 0.0:
		_punch = (_punch + 1) % PUNCH_ENDS.size()
	else:
		_punch = Punch.STRAIGHT
	_grace = 0.0
	_queued = 0
	rig.advance_walk(0.0)
	current = action
	_start_pose()


func _start_pose() -> void:
	var leftward := rig.facing == CharacterRig.Facing.LEFT
	_lead = CharacterRig.Hand.LEFT if leftward else CharacterRig.Hand.RIGHT
	if current == Action.MELEE and _punch == Punch.SWING:
		_lead = CharacterRig.Hand.RIGHT if leftward else CharacterRig.Hand.LEFT
	_support = CharacterRig.Hand.RIGHT if _lead == CharacterRig.Hand.LEFT else CharacterRig.Hand.LEFT
	var a := rig.hands[_lead].position
	var b := rig.hands[_support].position
	var mirror := -1 if leftward else 1
	_entry_hands = Vector4(a.x * mirror, a.y, b.x * mirror, b.y)
	_elapsed = 0.0
	_frame = 0
	_delivered = false
	if current == Action.MELEE:
		rig.play_action_sound(preload("res://characters/sounds/punch_swing.wav"))
		_ends = PUNCH_ENDS[_punch]
		_hand_keys = PUNCH_HANDS[_punch]
	else:
		_ends = HIT_END
		_hand_keys = HIT_HANDS
	_pose()


func advance(delta: float) -> void:
	if current == Action.IDLE:
		_grace = maxf(0.0, _grace - delta)
		return
	_elapsed += delta
	# Link the first two punches as the hand comes back. Finish the last recovery in full.
	while current == Action.MELEE:
		if not _delivered and _elapsed >= float(_ends[1]) + 0.03:
			_delivered = true
			strike.emit(_punch)
		if _queued == 0:
			break
		var link_at: float = _ends[-1] if _punch == Punch.RISE else _ends[-2]
		if _elapsed < link_at:
			break
		# A late press starts the next drawing now, even deep into recovery.
		var remainder := minf(delta, _elapsed - link_at)
		_queued -= 1
		_punch = (_punch + 1) % PUNCH_ENDS.size()
		_start_pose()
		_elapsed = remainder
	if _elapsed >= _ends[-1]:
		if current == Action.MELEE and _punch != Punch.RISE:
			_grace = maxf(0.0, LINK_GRACE - (_elapsed - float(_ends[-1])))
		current = Action.IDLE
		for hand in rig.hands:
			hand.scale = Vector2.ONE
		rig.rest_hand(CharacterRig.Hand.LEFT)
		rig.rest_hand(CharacterRig.Hand.RIGHT)
		rig.refresh_artwork()
		return
	while _elapsed >= _ends[_frame]:
		_frame += 1
	_pose()


func _pose() -> void:
	var leftward := rig.facing == CharacterRig.Facing.LEFT
	var row := mini(rig.facing, CharacterRig.Facing.RIGHT)
	var start: float = 0.0 if _frame == 0 else _ends[_frame-1]
	var opposite := current == Action.MELEE and _punch == Punch.SWING
	var sweeping := opposite and _frame == 2
	var travel_time := 0.065 if sweeping else 0.035
	var blend := clampf((_elapsed-start) / travel_time, 0.0, 1.0)
	var previous: Vector4 = _entry_hands if _frame == 0 else _hand_keys[row][_frame-1]
	if _frame > 0:
		previous = _fit_hands(previous)
	var key := previous.lerp(_fit_hands(_hand_keys[row][_frame]), 1.0 - (1.0-blend)*(1.0-blend))
	if sweeping:
		var arc := 4.0 * blend * (1.0 - blend)
		key.y += arc * (12.0 if row == CharacterRig.Facing.FRONT else -10.0)
	var mirror := -1 if leftward else 1
	_show_body(row)
	var rear := rig.facing == CharacterRig.Facing.BACK
	var profile := row == CharacterRig.Facing.RIGHT
	var closer := current == Action.MELEE and row == CharacterRig.Facing.FRONT and _frame == 2
	rig.hands[_lead].scale = Vector2.ONE * (1.5 if closer else 1.0)
	rig.hands[_support].scale = Vector2.ONE
	rig.pose_hand(_lead, Vector2(key.x*mirror,key.y).round(), 0, rear or (profile and opposite))
	rig.pose_hand(_support, Vector2(key.z*mirror,key.w).round(), 0, rear or (profile and not opposite))

func _fit_hands(key: Vector4) -> Vector4:
	return key


func _show_body(row: int) -> void:
	rig.body.texture = melee_body if current == Action.MELEE else hit_body
	rig.body.hframes = _ends.size() * PUNCH_ENDS.size() if current == Action.MELEE else _ends.size()
	rig.body.vframes = 3
	var column := _punch * _ends.size() + _frame if current == Action.MELEE else _frame
	rig.body.frame_coords = Vector2i(column,row)
	rig.body.flip_h = rig.facing == CharacterRig.Facing.LEFT
