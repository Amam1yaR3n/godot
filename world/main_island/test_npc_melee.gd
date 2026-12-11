extends SceneTree
## Run headless with --fixed-fps 60 --script res://world/main_island/test_npc_melee.gd.

const Combat := preload("res://characters/npc_combat.gd")
const Poses := preload("res://characters/polo_man/action_poses.gd")
const Appearance := preload("res://characters/crowd/resident_appearance.gd")
const Resident := preload("res://characters/crowd/Resident.tscn")
var game
var player: CharacterRig
var failed := false
var counters := 0


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func ticks(count: int) -> void:
	for i in count:
		await physics_frame


func punch() -> void:
	var event := InputEventAction.new()
	event.action = &"melee_attack"
	event.pressed = true
	game._unhandled_input(event)


func spawn_resident(offset: Vector2) -> Combat:
	var actor: CharacterRig = Resident.instantiate()
	actor.position = player.global_position + offset
	game.get_node("Objects").add_child(actor)
	return actor.get_node("Combat")


func test_witnesses() -> void:
	player.position = Vector2(-2200, -2200)
	var victim := spawn_resident(Vector2(21, 0))
	var watcher := spawn_resident(Vector2(-60, 0))
	var blocked := spawn_resident(Vector2(0, -70))
	var distant := spawn_resident(Vector2(-170, 0))
	var wall := StaticBody2D.new()
	var collider := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(30, 6)
	collider.shape = shape
	wall.add_child(collider)
	wall.position = player.position + Vector2(0, -40)
	game.add_child(wall)
	await ticks(2)
	game.melee_help_chance = 0.0
	player.facing = CharacterRig.Facing.BACK
	game._strike_npc(0)
	check(watcher.behavior == Combat.Behavior.CALM, "A missed punch leaves witnesses alone")
	player.facing = CharacterRig.Facing.RIGHT
	game._strike_npc(0)
	check(watcher.behavior == Combat.Behavior.WATCHING and watcher.rig.facing == CharacterRig.Facing.RIGHT,
			"A witness stops and faces the player on contact")
	check(blocked.behavior == Combat.Behavior.CALM and distant.behavior == Combat.Behavior.CALM,
			"Only nearby witnesses with a clear view notice the fight")
	game.melee_help_chance = 1.0
	game._strike_npc(0)
	check(watcher.behavior == Combat.Behavior.WATCHING, "A combo does not reroll an existing witness")
	var helper := spawn_resident(Vector2(0, 64))
	var other := spawn_resident(Vector2(-85, 0))
	victim.health = 2
	game._strike_npc(0)
	check(victim.fallen() and helper.behavior == Combat.Behavior.COUNTER and other.behavior == Combat.Behavior.WATCHING,
			"One new witness can intervene even on a knockout blow")
	var hits_before := counters
	await ticks(95)
	check(counters > hits_before, "The helper approaches and lands a punch on the player")
	await ticks(75)
	check(watcher.behavior == Combat.Behavior.CALM, "A passive witness resumes normal activity")
	for npc in [victim, watcher, blocked, distant, helper, other]:
		npc.rig.free()
	wall.free()
	game.melee_help_chance = 0.0
	counters = 0
	await ticks(35)


func test_roster() -> void:
	var health_values := {}
	for entry in Appearance.CATALOG.data.parts:
		var id: String = entry.id
		var actor: CharacterRig = load("res://characters/%s/%s.tscn" % [id,id.to_pascal_case()]).instantiate()
		game.get_node("Objects").add_child(actor)
		var npc: Combat = actor.get_node("Combat")
		health_values[npc.max_health] = true
		for direction in 4:
			actor.facing = direction
			npc.play(Poses.Action.MELEE)
			npc.queue_punch()
			npc.queue_punch()
			for stage in 3:
				npc.advance(0.18)
				check(npc._punch == stage and actor.body.texture != Poses.MELEE_BODY, id+" punch")
				npc.advance([0.106,0.091,0.32][stage])
			npc.play(Poses.Action.HIT)
			npc.advance(0.08)
			check(actor.body.texture != Poses.HIT_BODY and actor.body.flip_h == (direction==3), id+" hit")
			npc.advance(0.5)
			npc._fall_side = -1.0 if direction == CharacterRig.Facing.RIGHT else 1.0
			npc._knock_out(false)
			var idle := actor.body.texture
			npc._physics_process(0.23)
			var tipping := actor.body.texture
			npc._physics_process(0.3)
			check(actor.body.texture != tipping and tipping != idle, id+" distinct fall drawings")
			var final_image := actor.body.texture.get_image()
			var bounds := final_image.get_used_rect()
			check(bounds.size.x > bounds.size.y and bounds.grow(1).intersection(Rect2i(Vector2i.ZERO,final_image.get_size())) == bounds.grow(1), id+" unclipped reclining silhouette")
			check(actor.hands[0].position != actor.hands[1].position, id+" independent resting hands")
		actor.free()
	check(health_values.size() > 8,"Varied resident health")


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	var population = game.get_node("Pedestrians")
	population.set_physics_process(false)
	while game._leaving_hospital:
		await physics_frame
	player = game.player
	player.melee_hit.connect(func(): counters += 1)
	player.melee_hit.emit()
	check(game.actions.current == Poses.Action.IDLE, "A hit leaves the player free to act immediately")
	punch()
	player.melee_hit.emit()
	check(game.actions.current == Poses.Action.MELEE, "Another hit does not interrupt the player's punch")
	game.actions.advance(1)
	counters = 0
	test_roster()
	await test_witnesses()

	var spawn := Vector2(-2600, -2200) # Outside randomized parking and active traffic.
	player.global_position = spawn
	var actor: CharacterRig = game.get_node("Objects/BakeryWorker")
	var npc: Combat = actor.get_node("Combat")
	npc.counter_chance = 1
	actor.global_position = spawn + Vector2(21,0)
	await ticks(4)
	player.facing = CharacterRig.Facing.LEFT
	punch()
	await ticks(32)
	check(npc.health == npc.max_health,"Cannot hit behind the player")
	player.facing = CharacterRig.Facing.RIGHT
	var wall := StaticBody2D.new()
	var collider := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(3,24)
	collider.shape = shape
	wall.add_child(collider)
	game.add_child(wall)
	wall.position = spawn + Vector2(10,0)
	await ticks(2)
	punch()
	await ticks(34)
	check(npc.health == npc.max_health,"Cannot hit through a wall")
	wall.queue_free()
	await ticks(3)
	punch()
	await ticks(5)
	check(npc.health == npc.max_health,"No damage in windup")
	await ticks(11)
	check(npc.health == npc.max_health-14 and npc.behavior == Combat.Behavior.COUNTER,"One contact per punch")
	await ticks(75)
	check(counters > 0,"Shopkeeper counterattack reaches player")

	# A second target on the same line should become eligible only once the first is down.
	var mixed: CharacterRig = Resident.instantiate()
	mixed.position = spawn + Vector2(27,0)
	game.get_node("Objects").add_child(mixed)
	var other: Combat = mixed.get_node("Combat")
	other.counter_chance = 0
	await ticks(2)
	npc.health = ceili(npc.max_health * 0.2) + 5
	game.actions.advance(1)
	punch()
	await ticks(13)
	check(npc.behavior == Combat.Behavior.DOWN and other.health == other.max_health, "Nearest target falls")
	await ticks(30)
	var remaining := npc.health
	var fallen := actor.body.transform
	punch()
	await ticks(55)
	check(other.health < other.max_health and other.behavior == Combat.Behavior.FLEE, "Downed target bypassed")
	check(mixed.position.distance_to(spawn) > 45,"Fleeing resident moves away")
	npc.take_hit(player,1000)
	check(npc.health == remaining and actor.body.transform.is_equal_approx(fallen), "Further contact cannot affect a downed resident")

	# Wake with the player in sight and verify movement through the normal physics loop.
	player.position = Vector2(-2000, -2000)
	actor.position = player.position + Vector2(40, 0)
	npc._physics_process(npc.save_condition().wake_in - 0.5)
	check(npc.behavior == Combat.Behavior.DOWN, "The shopkeeper remains unconscious before the timer expires")
	await ticks(32)
	check(npc.behavior == Combat.Behavior.FLEE, "A waking shopkeeper recognizes the nearby player")
	await ticks(15)
	check(actor.position.distance_to(player.position) > 50 and actor.get_node("Feet").shape is CircleShape2D,
			"The shopkeeper stands and moves away")

	# Exercise retirement and restoration through the real population manager.
	spawn = Vector2(-3200, -2000)
	var route := preload("res://world/main_island/pedestrians.gd").Walkway.new()
	route.points = PackedVector2Array([spawn, spawn + Vector2(200, 0)])
	route.distances = PackedFloat64Array([0, 200])
	route.length = 200
	population._spawn([route, 100.0], spawn)
	var w = population.active.back()
	var down_position: Vector2 = w.actor.position + Vector2(3,2)
	w.actor.position = down_position
	var original: Combat = w.actor.get_node("Combat")
	original.take_hit(player,200)
	original._physics_process(Combat.FALL_DURATION)
	var resting_pixels := original.rig.body.texture.get_image().get_data()
	var resting_hand := original.rig.hands[0].position
	var distant := Rect2(spawn+Vector2(4500,0),Vector2(576,320))
	for i in 10:
		population._update_population(distant,distant.grow(280))
	check(population.sleeping.has(w),"Downed resident streams out")
	population._elapsed += 5
	await ticks(2)
	var view := Rect2(down_position-Vector2(520,160),Vector2(350,320))
	population._update_population(view,view.grow(280))
	check(population.active.has(w),"Downed resident streams back")
	if w.actor:
		var restored: Combat = w.actor.get_node("Combat")
		check(restored.rig.body.texture.get_image().get_data() == resting_pixels and restored.rig.hands[0].position == resting_hand, "Restored resident keeps the settled drawing and hand pose")
		check(restored.behavior == Combat.Behavior.DOWN and w.actor.position == down_position and restored.health == 1,"Downed location and health restored")
		check(is_equal_approx(restored.save_condition().wake_in, Combat.KNOCKOUT_SECONDS - Combat.FALL_DURATION - 5),
				"Time outside the active area counts toward waking")
		for i in 10:
			population._update_population(distant, distant.grow(280))
		population._elapsed += float(w.condition.wake_in) + 0.02
		await ticks(2)
		population._update_population(view, view.grow(280))
		check(population.active.has(w) and not w.actor.get_node("Combat").busy(), "Resident wakes while streamed out")
		if w.actor:
			var survivor: Combat = w.actor.get_node("Combat")
			w.actor.position = Vector2(-2400, -2000)
			player.position = w.actor.position + Vector2(70, 0)
			var cover := StaticBody2D.new()
			var barrier := CollisionShape2D.new()
			var cover_shape := RectangleShape2D.new()
			cover_shape.size = Vector2(8, 80)
			barrier.shape = cover_shape
			cover.add_child(barrier)
			cover.position = w.actor.position + Vector2(35, 0)
			game.add_child(cover)
			await ticks(20)
			check(survivor.behavior == Combat.Behavior.CALM, "A wall conceals the player from the survivor")
			cover.queue_free()
			await ticks(30)
			check(survivor.behavior == Combat.Behavior.FLEE and w.actor.position.distance_to(player.position) > 80,
					"Returning to sight after an offscreen recovery makes the resident flee")
	if not failed:
		print("NPC melee, knockout, recovery, recognition and streaming passed.")
	quit(int(failed))
