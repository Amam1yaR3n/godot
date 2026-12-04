@tool
extends "res://street_props/traffic/traffic_prop.gd"

# Both pedestrian approaches read the same curb signal.
@export var signal_offset := 0
@export var arm_left := false
@export var meter_crosswalk := false
@export var lens_path := NodePath("Art/Lens")
@export var left_lens_shift := 0
@export var phase_textures: Array[Texture2D]
var displayed_phase := -1
@onready var lens: Sprite2D = get_node(lens_path)

const RED := 0
const AMBER := 1
const GREEN := 2
const VEHICLE_AMBER := 12
const VEHICLE_STOP := 15
const WALK_START := 18
const WALK_END := 30
const CYCLE := 34

var clock: Node


static func vehicle_phase(second: int, offset: int) -> int:
	var t := posmod(second + offset, CYCLE)
	if t < VEHICLE_AMBER:
		return GREEN
	if t < VEHICLE_STOP:
		return AMBER
	return RED


static func walk_open(second: int, offset: int) -> bool:
	var t := posmod(second + offset, CYCLE)
	return t >= WALK_START and t < WALK_END


func _ready() -> void:
	super()
	if Engine.is_editor_hint():
		return
	clock = get_tree().get_first_node_in_group(&"island_signal_clock")
	if clock:
		clock.signal_second.connect(update_phase)
		update_phase(clock.signal_time)


func _update_sprites() -> void:
	if not phase_textures.is_empty():
		super()
		lens.visible = facing == Facing.FRONT
	else:
		lens.position.x = left_lens_shift if arm_left else 0
		$Art.frame_coords = Vector2i(maxi(0, displayed_phase), int(arm_left))
		$SunShadow.frame = int(arm_left)


func update_phase(second: int) -> void:
	var local_second: int = clock.crossing_time(second, signal_offset) if clock else second
	var phase := GREEN if walk_open(local_second, signal_offset) else RED
	if meter_crosswalk and has_node("PedestrianSignal"):
		var pedestrian := $PedestrianSignal
		pedestrian.cycle = false
		pedestrian.set_process(false)
		pedestrian.walk = phase == GREEN
	if phase == displayed_phase or has_meta(&"conditional_damage"):
		return
	displayed_phase = phase
	lens.frame = phase
	if phase_textures.size() == 3:
		$Overhead.texture = phase_textures[phase]
	else:
		$Art.frame_coords.x = phase
