extends Sprite2D

const Resident := preload("res://characters/crowd/resident.gd")
const Combat := preload("res://characters/npc_combat.gd")
const Clock := preload("res://street_props/nightlife/street_evening.gd")
const LINES := preload("res://ui/npc_bubbles/lines.json")
const GREET_RANGE := 64.0
const LEAVE_RANGE := 100.0
const REACTION_RANGE := 158.0
const SAMPLE_INTERVAL := 0.25
const COLUMNS := 8
# Short exchanges between two nearby NPCs. Each entry pairs an opening with its reply.
const EXCHANGES := [["curious", "idea"], ["think", "agree"], ["admire", "thanks"],
	["thanks", "kind"], ["sorry", "reassure"], ["curious", "think"]]

@export var listener: CharacterRig
@export var clerk: CharacterRig
var clock: Clock
var _speaker: CharacterRig
var _encounter: CharacterRig
var _reply_actor: CharacterRig
var _reply_pool := ""
var _chat_in := 0.0
var _reaction_states: Dictionary[int, String] = {}
var _until_sample := 0.0
var _social_cooldown := 0.0
var _remaining := 0.0
var _duration := 0.0
var _elapsed := 0.0
var _urgent := false
var _service_ended := false
var _last_line := ""
static var _frames: Dictionary[String, int] = {}
static var _preferred_lines: Dictionary[String, Array] = {}


func _ready() -> void:
	if _frames.is_empty():
		var entries := {}
		for pool: String in LINES.data:
			var choices: Array = LINES.data[pool]
			var icons: Array[String] = []
			for entry: String in choices:
				entries[entry] = true
				if entry.begins_with("@"):
					icons.append(entry)
			_preferred_lines[pool] = choices if icons.is_empty() else icons
		var ordered := entries.keys()
		ordered.sort()
		for i in ordered.size():
			_frames[ordered[i]] = i
	texture = preload("res://ui/npc_bubbles/bubbles.png")
	hframes = COLUMNS
	vframes = texture.get_height() / 36
	centered = false
	offset = Vector2(-54, -36)
	scale = Vector2.ONE * (2.0 / 3.0)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	z_index = 100
	var paint := CanvasItemMaterial.new()
	paint.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = paint
	if not clock:
		clock = get_parent().get_node_or_null("StreetEvening") as Clock
	hide()


func _physics_process(delta: float) -> void:
	_elapsed += delta
	_social_cooldown = maxf(0.0, _social_cooldown - delta)
	_remaining -= delta
	if visible:
		if _remaining <= 0.0 or not _available(_speaker):
			hide()
		else:
			_follow_speaker()
	if _service_ended:
		if not visible:
			set_physics_process(false)
		return
	_until_sample -= delta
	if _until_sample > 0.0:
		return
	_until_sample = SAMPLE_INTERVAL
	if not listener.is_visible_in_tree() or listener.ejecting():
		_encounter = null
		_reply_pool = ""
		hide()
		return
	_sample()


# A streamed-out NPC can still occupy a reference until the next sample.
func _available(actor: Variant) -> bool:
	return is_instance_valid(actor) and actor.is_inside_tree() and actor.is_visible_in_tree() \
			and not actor.is_queued_for_deletion() and actor.get_canvas() == get_canvas()


func _sample() -> void:
	var nearby := clerk
	var nearest := GREET_RANGE * GREET_RANGE
	var reaction: CharacterRig
	var reaction_pool := ""
	var nearest_reaction := REACTION_RANGE * REACTION_RANGE
	if not clerk:
		var current: Dictionary[int, String] = {}
		for combat: Combat in get_tree().get_nodes_in_group(&"npc_combat"):
			var actor := combat.rig
			var distance := listener.global_position.distance_squared_to(actor.global_position)
			if distance > REACTION_RANGE * REACTION_RANGE or not _available(actor):
				continue
			if combat.busy() or actor.ejecting() or actor.interacting:
				if actor == _encounter:
					_encounter = null
				if actor == _speaker and (combat.fallen() or not _urgent):
					hide()
					_reply_pool = ""
				var id := actor.get_instance_id()
				var previous := _reaction_states.get(id, "") as String
				var pool := _reaction(combat, previous)
				if not pool.is_empty():
					current[id] = pool
					if pool != previous and distance < nearest_reaction:
						nearest_reaction = distance
						reaction = actor
						reaction_pool = pool
			elif distance < nearest and not is_instance_valid(_encounter) and _social_cooldown <= 0.0:
				if _can_greet(combat):
					nearest = distance
					nearby = actor
		_reaction_states = current
	if reaction:
		_encounter = null
		_social_cooldown = 4.0
		_say(reaction, reaction_pool, true)
		return
	if not visible and not _reply_pool.is_empty():
		var pool := _reply_pool
		_reply_pool = ""
		if _can_converse(_reply_actor) and _can_converse(_speaker) and _in_earshot(_reply_actor, _speaker):
			_say(_reply_actor, pool)
			return
	_update_encounter(nearby)


func _reaction(combat: Combat, previous: String) -> String:
	match combat.behavior:
		Combat.Behavior.COUNTER, Combat.Behavior.ARMED_COUNTER: return "angry"
		Combat.Behavior.STARTLED, Combat.Behavior.FLEE: return "surprise"
		Combat.Behavior.WARY: return "wary"
		Combat.Behavior.WATCHING:
			if previous in ["watch", "concern"]:
				return previous
			return "watch" if randf() < 0.5 else "concern"
		Combat.Behavior.STUMBLING: return "dizzy"
		Combat.Behavior.RETURNING:
			if not previous.is_empty():
				return "relief"
	return ""


func _can_greet(combat: Combat) -> bool:
	if combat.rig.is_in_group(&"island_shopkeepers"):
		return listener.global_position.y >= combat.rig.global_position.y
	return combat.can_see(listener, GREET_RANGE)


func _update_encounter(nearby: CharacterRig) -> void:
	if _available(_encounter):
		var distance := listener.global_position.distance_to(_encounter.global_position)
		if distance > LEAVE_RANGE:
			if distance < REACTION_RANGE and not visible:
				_say(_encounter, _farewell(_encounter))
			_encounter = null
			_social_cooldown = 3.0
		elif _chat_in > 0.0 and _elapsed >= _chat_in and not visible:
			_chat_in = 0.0
			_chat(_encounter)
		return
	_encounter = null
	if visible or _social_cooldown > 0.0 or not _available(nearby):
		return
	if listener.global_position.distance_squared_to(nearby.global_position) > GREET_RANGE * GREET_RANGE:
		return
	_encounter = nearby
	_chat_in = _elapsed + randf_range(6.0, 11.0)
	_say(nearby, _greeting(nearby))
	nearby.set_meta(&"bubble_last_met", _elapsed)


func _role(actor: CharacterRig) -> String:
	if actor is Resident:
		return ResidentAppearance.CATALOG.data.parts[actor.look.body_shape].id
	return actor.scene_file_path.get_base_dir().get_file()


func _is_elder(actor: CharacterRig) -> bool:
	var role := _role(actor)
	return role.begins_with("old_") or role.begins_with("retired_")


func _is_child(actor: CharacterRig) -> bool:
	return _role(actor).ends_with("_child")


func _greeting(actor: CharacterRig) -> String:
	if actor.has_meta(&"bubble_last_met"):
		var gap := _elapsed - float(actor.get_meta(&"bubble_last_met"))
		if gap > 0.0 and randf() < 0.65:
			return "long_absence" if gap > 100.0 else "again"
	if actor == clerk:
		return "inside"
	if actor.is_in_group(&"island_shopkeepers"):
		if _role(actor) == "bookshop_owner":
			return "quiet_welcome"
		return "welcome"
	if clock and randf() < 0.55:
		if clock.hour >= 5.0 and clock.hour < 10.0:
			return "morning_elder" if _is_elder(actor) else "morning"
		if clock.hour >= 18.0 or clock.hour < 2.0:
			return "evening"
	return "child" if _is_child(actor) else "hello"


func _farewell(actor: CharacterRig) -> String:
	if actor == clerk or actor.is_in_group(&"island_shopkeepers"):
		return "quiet_bye" if _role(actor) == "bookshop_owner" else "farewell_shop"
	if _is_child(actor):
		return "child_bye"
	return "farewell_elder" if _is_elder(actor) else "bye"


func _can_converse(actor: Variant) -> bool:
	if not _available(actor) or actor.ejecting() or actor.interacting:
		return false
	var combat := actor.get_node_or_null("Combat") as Combat
	return not combat or not combat.busy()


func _in_earshot(a: CharacterRig, b: CharacterRig) -> bool:
	return a.global_position.distance_squared_to(b.global_position) < GREET_RANGE * GREET_RANGE \
			and a.global_position.distance_squared_to(listener.global_position) < LEAVE_RANGE * LEAVE_RANGE


func _chat(actor: CharacterRig) -> void:
	if not _can_converse(actor) or not _reply_pool.is_empty():
		return
	for combat: Combat in get_tree().get_nodes_in_group(&"npc_combat"):
		var other := combat.rig
		if other == actor or not _can_converse(other) or not _in_earshot(other, actor):
			continue
		if not clerk and not combat.can_see(actor, GREET_RANGE):
			continue
		var pair: Array = ["concern", "reassure"] if combat.health < combat.max_health else EXCHANGES.pick_random()
		_say(actor, pair[0])
		_reply_actor = other
		_reply_pool = pair[1]
		return


# Short, incidental lines share the current bubble and give danger reactions priority.
func remark(actor: CharacterRig, pool: String) -> void:
	if visible or _social_cooldown > 0.0 or not _reply_pool.is_empty() or not _can_converse(actor):
		return
	if not listener.is_visible_in_tree() or not _in_earshot(actor, listener):
		return
	_say(actor, pool)
	_social_cooldown = 5.0


func rest(actor: CharacterRig) -> void:
	var late := clock and (clock.hour >= 21.0 or clock.hour < 5.0)
	remark(actor, "sleepy" if late else ("rest" if randf() < 0.6 else "content"))


func decline_sale() -> void:
	_say(clerk, "decline")


func thank_customer() -> void:
	_say(clerk, "thanks")


func end_shop_service(startled := false) -> void:
	_service_ended = true
	_encounter = null
	_reply_pool = ""
	if startled:
		_say(clerk, "surprise", true)
	else:
		hide()
		set_physics_process(false)


func _say(actor: CharacterRig, pool: String, urgent := false) -> void:
	if _service_ended and not urgent:
		return
	if pool == "thanks":
		if _is_elder(actor):
			pool = "thanks_elder"
		elif _is_child(actor):
			pool = "thanks_child"
	var choices: Array = _preferred_lines[pool]
	var index := randi_range(0, choices.size()-1)
	if choices.size() > 1 and choices[index] == _last_line:
		index = (index + 1) % choices.size()
	_show_line(actor, choices[index], urgent)


func _show_line(actor: CharacterRig, line: String, urgent := false) -> void:
	_reply_pool = ""
	_speaker = actor
	_last_line = line
	_urgent = urgent
	frame = _frames[line]
	_duration = 1.35 if line.begins_with("@") else 1.75 + 0.10 * line.length()
	_remaining = _duration
	_follow_speaker()
	show()


func _follow_speaker() -> void:
	var above_head := Vector2(0, _speaker.body_offset.y + 6)
	var elapsed := _duration - _remaining
	if _last_line == "@note":
		frame = _frames.size() if fmod(elapsed, 0.55) > 0.32 else _frames[_last_line]
	elif _last_line == "@puff" and elapsed >= 0.38:
		frame = _frames.size() + 1
	var pop := 2.0 if elapsed < 0.08 else 0.0
	global_position = (_speaker.body.to_global(above_head) + Vector2(0, pop)).round()
