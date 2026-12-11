@tool
extends "res://characters/police/officer.gd"

const Firearm := preload("res://characters/police/officer_firearm.gd")
const EQUIPMENT_RANKS := [2, 4, 5]
@export_enum("Savings", "Exchange", "City") var grade := 0
var firearm := Firearm.new()
var street_game
var street_address: Vector2
var _post: Vector2
var _patrol_goal := Vector2.INF
var _pause_left := 0.0

func _enter_tree() -> void:
	if not Engine.is_editor_hint() and not _spawned:
		appearance_seed = maxi(1, hash([get_parent().global_position, name, grade]))
		fixed_equipment_rank = EQUIPMENT_RANKS[grade]
	super()

func _ready() -> void:
	super()
	set_physics_process(false)
	if Engine.is_editor_hint():
		return
	$Stroll.set_physics_process(false)
	interacting = true
	firearm.issue(self, fixed_equipment_rank, false)
	stand_watch()
	if get_parent() is StorefrontDoor:
		street_game = get_parent()
		while street_game and not street_game.has_method("start_shop_robbery"):
			street_game = street_game.get_parent()
		if street_game:
			street_address = get_parent().global_position
			_post = global_position
			_pause_left = randf_range(1.5, 4.0)
			if street_game.street_bank_guards.has(street_address):
				var saved: Dictionary = street_game.street_bank_guards[street_address]
				global_position = saved.get("position", _post)
				restore_watch(saved)
			set_physics_process(true)
	else:
		$SunShadow.hide()
		$BodyOccluder.hide()

func stand_watch() -> void:
	aim_weapon(firearm.loadout, to_global(aim_center) + Vector2(16,45))

func save_watch() -> Dictionary:
	var saved := combat.save_condition()
	saved["guard_magazine"] = firearm.loadout.save_magazine()
	saved["armor_left"] = combat.armor.remaining[combat.armor.equipped]
	return saved

func restore_watch(saved: Dictionary) -> void:
	combat.restore_condition(saved)
	firearm.loadout.restore_magazine(saved.get("guard_magazine", {}))
	var model := combat.armor.equipped
	combat.armor.remaining[model] = clampf(saved.get("armor_left", combat.armor.remaining[model]), 0.0, combat.armor.MODELS[model].capacity)
	if combat.fallen():
		holster_weapon()

func _physics_process(delta: float) -> void:
	if combat.fallen():
		if weapon and weapon.visible:
			holster_weapon()
		return
	if street_game._shop or combat.behavior == Combat.Behavior.STUMBLING:
		return
	var wanted = street_game.get_node("Wanted")
	var suspect: PhysicsBody2D = street_game.car if street_game._driving else street_game.player
	if wanted.level > 0 and _post.distance_squared_to(suspect.global_position) < 300.0 ** 2:
		if combat.behavior != Combat.Behavior.POLICE_DUTY:
			combat.start_police_duty(street_game.player)
		if combat.ready_to_engage() and not wanted.try_return_fire(self, firearm, delta):
			firearm.lower_weapon(self)
			combat.patrol_step(suspect.global_position, 78.0, delta, Combat.force_melee_counter, suspect, true, false)
	elif combat.behavior == Combat.Behavior.POLICE_DUTY:
		combat.end_police_duty(true)
		interacting = true
		firearm.lower_weapon(self)
		_patrol_goal = _post
		_pause_left = 0.0
	elif not combat.busy():
		_walk_post(delta)

func _walk_post(delta: float) -> void:
	if _pause_left > 0.0:
		_pause_left -= delta
		return
	if not _patrol_goal.is_finite():
		_patrol_goal = _post
		if global_position.distance_squared_to(_post) < 2.0 ** 2:
			# Walk along the frontage on the guard's side of the doorway.
			_patrol_goal += Vector2(randf_range(22.0, 42.0), randf_range(1.0, 5.0))
		holster_weapon()
	var moved := combat.walk_to(_patrol_goal, 26.0, delta, null, false, false)
	if global_position.distance_squared_to(_patrol_goal) <= 1.0 or is_zero_approx(moved):
		_patrol_goal = Vector2.INF
		_pause_left = randf_range(2.0, 5.0)
		advance_walk(0)
		stand_watch()

func _exit_tree() -> void:
	if is_instance_valid(street_game) and not street_game.is_queued_for_deletion():
		street_game.street_bank_guards[street_address] = save_watch()
