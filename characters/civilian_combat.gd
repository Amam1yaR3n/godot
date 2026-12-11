extends "res://characters/npc_combat.gd"

const Firearm := preload("res://characters/police/officer_firearm.gd")
const Guns := Firearm.Weapons.Guns
const BASIC_PARTS := [0, 1 << Guns.Part.RUBBER_GRIP, 1 << Guns.Part.WALNUT_GRIP, 1 << Guns.Part.SERVICE_SLIDE]

@export_range(0.0, 1.0) var pistol_chance := 0.15
var _pistol: Firearm
var _street: Node


func _ready() -> void:
	super()
	if rig is Firearm.ArmedCharacter:
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([_rng.seed, &"civilian_sidearm"])
	if rng.randf() < pistol_chance:
		carried_ammo_kind = Guns.Ammo.PISTOL
		_pistol = Firearm.new()
		var part: int = BASIC_PARTS[rng.randi_range(0, BASIC_PARTS.size() - 1)]
		var ammo_grade := int(rng.randf() < 0.25)
		_pistol.loadout.configure(Guns.PISTOL, 1, ammo_grade, part)


func save_condition() -> Dictionary:
	var saved := super()
	if _pistol:
		saved["magazine"] = _pistol.loadout.save_magazine()
	return saved


func restore_condition(condition: Dictionary) -> void:
	super(condition)
	if not _pistol and condition.has("magazine") and force_gun_counter:
		_pistol = Firearm.new()
	if _pistol:
		carried_ammo_kind = Guns.Ammo.PISTOL
		_pistol.loadout.restore_magazine(condition.get("magazine", {}))


func _draw_against(attacker: CharacterRig, provoked := false) -> bool:
	if not _pistol and not (force_gun_counter and provoked):
		return false
	if force_gun_counter and behavior == Behavior.POLICE_DUTY:
		return false
	if not attacker or not attacker.is_in_group(&"player"):
		return false
	if fallen() or behavior == Behavior.STUMBLING or rig.ejecting():
		return false
	if not is_instance_valid(_street):
		_street = get_tree().get_first_node_in_group(&"wanted_reports")
	if not _street or _street.game.player != attacker:
		return false
	if not _pistol:
		_pistol = Firearm.new()
	var response := Behavior.COUNTER if force_melee_counter else Behavior.ARMED_COUNTER
	if behavior != response:
		_lower_flee_hands()
		if current == Action.MELEE:
			_stop_action()
		_notice(attacker)
		_shot_panic = false
		behavior = response
		rig.velocity = Vector2.ZERO
	_attention = 6.0
	return true


func take_hit(attacker: CharacterRig, damage: int, gunshot := false, gun: Texture2D = null) -> void:
	super(attacker, damage, gunshot, gun)
	if damage > 0 and not fallen():
		_draw_against(attacker, true)


func notice_melee(attacker: CharacterRig, intervene: bool) -> void:
	if _draw_against(attacker, intervene):
		if force_gun_counter and counter_phase == CounterPhase.NONE:
			counter_phase = CounterPhase.OPENING_PUNCH
	else:
		super(attacker, intervene)


func notice_weapon(attacker: CharacterRig, targeted: bool) -> void:
	if not _draw_against(attacker, targeted):
		super(attacker, targeted)


func hear_shot(attacker: CharacterRig, origin := Vector2.INF) -> void:
	if _pistol and attacker and attacker.is_in_group(&"player") and not origin.is_finite():
		if can_see(attacker, SHOT_RADIUS) and _draw_against(attacker):
			return
	if behavior != Behavior.ARMED_COUNTER:
		super(attacker, origin)


func _physics_process(delta: float) -> void:
	if behavior == Behavior.ARMED_COUNTER and can_draw_counter_weapon() and _dodge_remaining <= 0:
		_attention -= delta
		if _attention <= 0 or not is_instance_valid(_opponent) or not _opponent.exposed_to_attack():
			_pistol.lower_weapon(rig)
			behavior = Behavior.RETURNING
		elif current != Action.IDLE:
			_pistol.lower_weapon(rig)
			advance(delta)
			return
		elif _street.try_return_fire(rig, _pistol, delta):
			return
		else:
			_pistol.lower_weapon(rig)
			return
	if _pistol and rig.weapon and rig.weapon.visible and not (force_gun_counter and behavior == Behavior.POLICE_DUTY):
		_pistol.lower_weapon(rig)
	super(delta)
