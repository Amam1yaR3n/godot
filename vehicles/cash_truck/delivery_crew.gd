extends RefCounted
## One member of a delivery. Distances are measured along connected walks on each side of the street door.
const GuardRig := preload("res://characters/police/officer.gd")
const Guard := preload("res://characters/security/SecurityGuard.tscn")
const Case := preload("res://vehicles/cash_truck/cash_case.png")
const Facing := preload("res://characters/melee_range.gd")
const Routes := preload("res://vehicles/cash_truck/delivery_routes.gd")
const ESCORT_RANK := 5
const WALK_SPEED := 83.0
const SPACING := 32.0

var slot: int
var actor: GuardRig
var firearm := preload("res://characters/police/officer_firearm.gd").new()
var file_order: int
var case_art: Sprite2D
var street := Curve2D.new()
var hall := Curve2D.new()
var vault := Curve2D.new()
var bank_room
var last_direction := Vector2.UP
var carrying := false

func _init(index: int, curb: Vector2, entrance: Vector2) -> void:
	slot = index
	carrying = slot == 0
	file_order = [1,0,2,3][slot]
	# Start each pair on the pavement side of the parked vehicle.
	if entrance == Routes.HIGHWAY:
		street.add_point(curb + Vector2(30, -25 if slot < 2 else 40))
	elif entrance in [Routes.BLUFF, Routes.MEADOW]:
		street.add_point(curb + Vector2(36 if slot < 2 else -65,-18))
	elif slot < 2:
		street.add_point(curb + Vector2(-36,-17))
	else:
		street.add_point(curb + Vector2(68,0))
		street.add_point(curb + Vector2(68,-16))
		street.add_point(curb + Vector2(0,-19))
	for point in Routes.street(entrance):
		street.add_point(point)
	for point: Vector2 in Routes.HALLS[entrance]:
		hall.add_point(point)
	if entrance == Routes.CITY:
		var line_x: int = [440,418,462,484][slot]
		hall.add_point(Vector2(line_x,192))
		vault.add_point(Vector2(line_x,192))
		vault.add_point(Vector2(line_x,104))
		vault.add_point(Vector2([448,394,499,535][slot], [57,67,69,96][slot]))
	else:
		var x: float = Routes.DOOR_X[entrance]
		var bounds: Rect2 = Routes.VAULTS[entrance]
		var line := hall.get_point_position(hall.point_count-1) + Vector2([-7,-17,8,18][slot], 0)
		hall.add_point(line)
		vault.add_point(line)
		vault.add_point(Vector2(line.x,bounds.end.y-20))
		var shelf_x: float = {Routes.BAY:607, Routes.BLUFF:60, Routes.MEADOW:417, Routes.HIGHWAY:114}[entrance]
		vault.add_point(Vector2([shelf_x,x-30,x+23,x-12][slot], [55,61,66,78][slot]))



func approach_length() -> float:
	return file_order * SPACING + street.get_baked_length() + hall.get_baked_length()


func approach(distance: float, leaving: bool, game, bank) -> void:
	var at := distance - file_order * SPACING
	if at <= 0:
		unmount()
		return
	var outside := at <= street.get_baked_length()
	var path := street if outside else hall
	var parent: Node2D
	if outside and not game._shop and game.player.position.distance_to(street.get_point_position(0)) < 1050:
		parent = game.get_node("Objects")
	elif not outside and bank:
		parent = bank.get_node("Room")
	if outside and parent and at > street.get_baked_length() - 40:
		for door: StorefrontDoor in game.get_tree().get_nodes_in_group(&"enterable_doors"):
			if door.global_position.distance_squared_to(street.get_point_position(street.point_count-1)) < 100 and not door.opened:
				door.toggle()
	if not outside:
		at -= street.get_baked_length()
	pose(parent, bank if not outside else null, path, at, leaving)


func inside(distance: float, leaving: bool, bank) -> void:
	pose(bank.get_node("Room") if bank else null, bank, vault, distance, leaving)


func pose(parent: Node2D, bank, path: Curve2D, at: float, returning: bool) -> void:
	if not parent:
		unmount()
		return
	var p := path.sample_baked(clampf(at, 0, path.get_baked_length()))
	var moved := 0.0
	if not actor or actor.get_parent() != parent:
		mount(parent,bank,p)
	else:
		moved = actor.position.distance_to(p)
	if actor.combat.fallen():
		return
	if GuardRig.Combat.force_gun_counter and actor.combat.behavior in [GuardRig.Combat.Behavior.ARMED_COUNTER, GuardRig.Combat.Behavior.POLICE_DUTY]:
		return
	if GuardRig.Combat.force_melee_counter and actor.combat.behavior == GuardRig.Combat.Behavior.COUNTER:
		actor.holster_weapon()
		return
	actor.position = p
	if moved > 0.01 or (at > 0 and at < path.get_baked_length()):
		last_direction = path.sample_baked(maxf(0,at-1)).direction_to(path.sample_baked(minf(path.get_baked_length(),at+1)))
		if returning:
			last_direction = -last_direction
	if last_direction.is_zero_approx():
		last_direction = Vector2.UP
	if is_zero_approx(moved) and (at <= 0 or at >= path.get_baked_length()):
		last_direction = [Vector2.RIGHT, Vector2.LEFT, Vector2.RIGHT, Vector2.DOWN][slot]
	actor.facing = Facing.facing(last_direction)
	actor.advance_walk(moved)
	pose_equipment(bank)


func mount(parent: Node2D, bank, point: Vector2) -> void:
	unmount()
	if not actor:
		actor = Guard.instantiate()
		actor.fixed_equipment_rank = ESCORT_RANK
		actor.prepare_appearance()
	actor.name = "DeliveryGuard%d" % slot
	parent.add_child(actor)
	actor.get_node("Stroll").set_physics_process(false)
	actor.interacting = true # This escort already has a controller on both sides of the door.
	if slot > 0:
		firearm.issue(actor, ESCORT_RANK, false)
	actor.position = point
	bank_room = bank
	actor.z_index = bank.visitor.z_index if bank else 2
	actor.collision_layer = bank.visitor.collision_mask if bank else 2
	actor.collision_mask = bank.visitor.collision_mask if bank else 1
	actor.get_node("SunShadow").visible = not bank
	actor.get_node("BodyOccluder").visible = not bank
	if bank:
		bank.robbery.people.append(actor.combat)
		if not actor.has_node("IndoorShadow"):
			bank._add_indoor_shadow(actor)
	if actor.has_node("IndoorShadow"):
		actor.get_node("IndoorShadow").visible = bank != null
	if carrying and not case_art:
		case_art = Sprite2D.new()
		case_art.texture = Case
		case_art.hframes = 3
		case_art.centered = false
		case_art.offset = Vector2(-12,-3)
		case_art.show_behind_parent = true
		actor.grip(CharacterRig.Hand.RIGHT).add_child(case_art)


func pose_equipment(bank) -> void:
	if carrying:
		if actor.facing in [CharacterRig.Facing.LEFT, CharacterRig.Facing.RIGHT]:
			actor.pose_hand(CharacterRig.Hand.RIGHT, Vector2(15*signf(last_direction.x),-12),0,false)
		else:
			actor.rest_hand(CharacterRig.Hand.RIGHT)
	else:
		actor.aim_weapon(firearm.loadout, actor.to_global(actor.aim_center) + last_direction * 60)
		if bank and bank.robbery.incident and bank.vitals.health > 0 and not actor.combat.fallen():
			if GuardRig.Combat.force_melee_counter:
				actor.holster_weapon()
				actor.combat.notice_melee(bank.visitor, true)
				return
			var target: Vector2 = bank.visitor.to_global(bank.visitor.aim_center)
			var chest := actor.to_global(actor.aim_center)
			var reach: float = bank.robbery.game.firearm_range(firearm.loadout.gun,target,target.direction_to(chest),bank.visitor)*GuardRig.Weapons.RANGE_FACTOR
			if chest.distance_to(target) <= reach and GuardRig.Combat.sight_clear(actor,bank.visitor,bank.visitor.collision_mask):
				firearm.aim_and_fire(actor, actor.get_physics_process_delta_time(), target, reach,
						bank.vitals, bank.robbery.guard_shot)
		elif not bank:
			var wanted = actor.get_tree().get_first_node_in_group(&"wanted_reports")
			if wanted and wanted.level > 0 and actor.position.distance_to(wanted.game.player.position) < 300:
				if GuardRig.Combat.force_melee_counter:
					actor.holster_weapon()
					actor.combat.notice_melee(wanted.game.player, true)
					return
				wanted.try_return_fire(actor,firearm,actor.get_physics_process_delta_time())


func unmount() -> void:
	if not actor or not actor.get_parent():
		return
	if is_instance_valid(bank_room):
		bank_room.robbery.people.erase(actor.combat)
	bank_room = null
	actor.get_parent().remove_child(actor)


func dispose() -> void:
	unmount()
	if is_instance_valid(actor):
		actor.free()
	actor = null
