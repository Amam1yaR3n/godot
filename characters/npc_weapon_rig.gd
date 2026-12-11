@tool
extends CharacterRig

const Combat := preload("res://characters/npc_combat.gd")
const Weapons := preload("res://characters/police/police_weapons.gd")
const Guns := Weapons.Guns

@onready var combat: Combat = $Combat
var weapon: Sprite2D
var equipped: Texture2D
var fitted := 0
var _parts_view: Node2D
var _support := Vector2.ZERO


func _equip(loadout: Weapons) -> void:
	var gun := loadout.gun
	if not weapon:
		weapon = preload("res://characters/police/PolicePistol.tscn").instantiate()
		grip(Hand.RIGHT).add_child(weapon)
	var art: Sprite2D = weapon.get_node("Artwork")
	var muzzle: Marker2D = weapon.get_node("Muzzle")
	var sound: AudioStreamPlayer2D = weapon.get_node("Shot")
	var pump: Sprite2D = weapon.get_node("Pump")
	art.texture = gun
	art.scale = Vector2.ONE * 0.5 if gun == Guns.PISTOL else Vector2.ONE
	pump.visible = gun == Guns.SHOTGUN
	sound.stream = Weapons.SOUND[gun]
	_support = Vector2.ZERO
	if Guns.RIFLE_ART.has(gun):
		var layout: Dictionary = Guns.RIFLE_ART[gun]
		art.position = -layout.grip
		muzzle.position = layout.muzzle - layout.grip
		_support = layout.forend - layout.grip
	elif gun == Guns.SHOTGUN:
		art.position = -Guns.SHOTGUN_GRIP
		muzzle.position = Vector2(73, 5) - Guns.SHOTGUN_GRIP
		_support = Guns.PUMP_REST
		pump.position = _support
	elif gun == Guns.UZI:
		art.position = Vector2(-14, -15)
		muzzle.position = Vector2(24, -8)
	elif gun == Guns.REVOLVER:
		art.position = Vector2(-5, -11)
		muzzle.position = Vector2(20, -7)
	else:
		art.position = Vector2(-4, -8)
		muzzle.position = Vector2(16, -5)
	if _parts_view:
		_parts_view.hide()
		_parts_view.queue_free()
		_parts_view = null
	fitted = loadout.parts
	art.visible = fitted == 0
	if fitted:
		match gun:
			Guns.PISTOL:
				_parts_view = preload("res://buildings/ridge_arms/workbench/pistol_view.gd").new()
			Guns.REVOLVER:
				_parts_view = preload("res://buildings/ridge_arms/workbench/revolver/cylinder_view.gd").new()
				var barrel := Weapons.Rev.variant(fitted, Weapons.Rev.Slot.BARREL)
				muzzle.position.x = [20, 15, 27, 21][barrel]
			Guns.UZI:
				_parts_view = preload("res://buildings/ridge_arms/workbench/uzi/held_view.gd").new()
			Guns.CARBINE:
				_parts_view = preload("res://buildings/ridge_arms/workbench/carbine/held_view.gd").new()
				muzzle.position = loadout.fitted_stats.muzzle - Guns.RIFLE_ART[gun].grip
				_support = loadout.fitted_stats.support - Guns.RIFLE_ART[gun].grip
		weapon.add_child(_parts_view)
		if gun == Guns.REVOLVER:
			_parts_view.configure(fitted)
		else:
			_parts_view.configure(fitted, false)
	rest_hand(Hand.LEFT)
	equipped = gun


func aim_weapon(loadout: Weapons, target: Vector2) -> Vector2:
	if equipped != loadout.gun or fitted != loadout.parts:
		_equip(loadout)
	var direction := (to_local(target) - aim_center).normalized()
	facing = preload("res://characters/melee_range.gd").facing(direction)
	weapon.scale.y = -1.0 if direction.x < 0 else 1.0
	if _support.is_zero_approx():
		aim_hand_at(Hand.RIGHT, target)
	else:
		var shoulder := aim_center + Vector2(-16.0 * direction.y, 0)
		var behind := facing == Facing.BACK
		pose_hand(Hand.RIGHT, (shoulder + direction * 12).round(), direction.angle(), behind)
		pose_hand(Hand.LEFT, to_local(weapon.to_global(_support)).round(), 0.0, behind)
	weapon.show()
	return weapon.get_node("Muzzle").global_position


func holster_weapon() -> void:
	if weapon and weapon.visible:
		weapon.hide()
		weapon.get_node("Muzzle").clear_flash()
		if combat.current == combat.Action.IDLE and not combat.fallen():
			rest_hand(Hand.RIGHT)
			rest_hand(Hand.LEFT)


func fire_weapon() -> void:
	weapon.get_node("Muzzle").flash(2.0 if equipped == Guns.UZI else 1.0)
	weapon.get_node("Shot").play()
