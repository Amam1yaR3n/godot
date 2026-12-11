extends "res://buildings/city_bank/interior/branch_interior.gd"

var machine_time := 0.0
var service_time := 6.0
var leaving_counter := false
@onready var queue: Array[CharacterRig] = [$Room/CounterCustomer, $Room/WaitingCustomer]


func _customer_at_entry() -> bool:
	return leaving_counter and not queue.is_empty() and queue[0].position.distance_to(exit_point) < 54


func _physics_process(delta: float) -> void:
	super(delta)
	if not robbery.incident:
		_serve_queue(delta)
	machine_time = fmod(machine_time + delta, 4.0)
	# Run short counting cycles with a rest between batches.
	var phase := 0 if robbery.incident or machine_time >= 1.5 else 1 + int(machine_time * 10) % 4
	$Room/Counter1/Machine.frame = phase
	$Room/Worktable/Machine.frame = 0 if phase == 0 else 1 + phase % 4


func _serve_queue(delta: float) -> void:
	if queue.is_empty():
		return
	var actor := queue.front() as CharacterRig
	var combat: Security.Combat = actor.get_node("Combat")
	if combat.busy():
		return
	var window := Vector2(153, 157)
	if not leaving_counter and actor.position.distance_to(window) < 1.0:
		actor.facing = CharacterRig.Facing.BACK
		service_time -= delta
		leaving_counter = service_time <= 0.0
		return
	var target := exit_point if leaving_counter else window
	var start := actor.position
	actor.move_and_collide((target - start).limit_length(34.0 * delta))
	var moved := actor.position - start
	if not moved.is_zero_approx():
		actor.facing = Direction.walking_facing(moved, actor.facing)
		actor.advance_walk(moved.length())
	if leaving_counter and actor.position.distance_to(exit_point) < 1.0:
		queue.pop_front()
		robbery.people.erase(combat)
		actor.queue_free()
		leaving_counter = false
		service_time = 6.0
