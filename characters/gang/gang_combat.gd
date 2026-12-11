extends "res://characters/npc_combat.gd"

const Firearm := preload("res://characters/police/officer_firearm.gd")
var firearm := Firearm.new()
var street: Node

func save_condition() -> Dictionary:
	var saved := super()
	saved["magazine"] = firearm.loadout.save_magazine()
	return saved

func restore_condition(condition: Dictionary) -> void:
	super(condition)
	firearm.loadout.restore_magazine(condition.get("magazine", {}))

func take_hit(attacker: CharacterRig, damage: int, gunshot := false, gun: Texture2D = null) -> void:
	firearm.lower_weapon(rig)
	super(attacker, damage, gunshot, gun)
	if damage <= 0 or fallen() or not attacker:
		return
	street = get_tree().get_first_node_in_group(&"wanted_reports")
	if street and street.game.player == attacker:
		_notice(attacker)
		behavior = Behavior.COUNTER
		_shot_panic = false
		_attention = 6.0

func hear_shot(attacker: CharacterRig, origin := Vector2.INF) -> void:
	if behavior != Behavior.COUNTER or attacker != _opponent:
		super(attacker, origin)

func notice_weapon(attacker: CharacterRig, targeted: bool) -> void:
	if behavior != Behavior.COUNTER or attacker != _opponent:
		super(attacker, targeted)

func _physics_process(delta: float) -> void:
	if behavior == Behavior.COUNTER and can_draw_counter_weapon() and _attention > delta and current == Action.IDLE and _dodge_remaining <= 0:
		if is_instance_valid(street) and _opponent == street.game.player and _opponent.exposed_to_attack():
			if street.try_return_fire(rig, firearm, delta):
				_attention -= delta
				return
			if force_gun_counter:
				firearm.lower_weapon(rig)
				_attention -= delta
				return
	firearm.lower_weapon(rig)
	super(delta)
