@tool
extends VehicleChassis

signal footfall(at: Vector2, speed_ratio: float)

const IDLE_FRAMES := 8
const RUN_FRAMES := 12
const IDLE_SECONDS := 1.6
# Map distance from one touchdown to the next touchdown of the same foot.
const STRIDE_LENGTH := 112.0
# Foot placement at the start of the planted part of the baked run cycle.
const TOUCHDOWN_LEAD := STRIDE_LENGTH * 0.29 / 2.0
const FOOT_SPACING := 6.4

var pose := 0
var stride_phase := 0.0
var idle_phase := 0.0
@onready var resting_seat_height: float = $Sprite/DriverView.seat.z
@onready var sun_shadow: Sprite2D = $Sprite/SunShadow
@onready var foreground: Sprite2D = $Sprite/DriverView/Foreground
@onready var visibility_sensor: VisibleOnScreenNotifier2D = $VisibilitySensor


func _ready() -> void:
	super()
	set_process(false)
	if not Engine.is_editor_hint():
		visibility_sensor.screen_entered.connect(_update_idle_processing)
		visibility_sensor.screen_exited.connect(_update_idle_processing)


func _update_idle_processing() -> void:
	set_process(not condition.wrecked and visibility_sensor.is_on_screen() and pose < IDLE_FRAMES)


func _process(delta: float) -> void:
	idle_phase = fposmod(idle_phase + delta / IDLE_SECONDS, 1.0)
	_show_pose(floori(idle_phase * IDLE_FRAMES))


func _advance_chassis(bounds: Rect2, delta: float, steering: int) -> void:
	var start := global_position
	super(bounds, delta, steering)
	var distance := global_position.distance_to(start)
	if distance < 0.02:
		_settle()
		return
	var next_phase := stride_phase + distance / STRIDE_LENGTH
	var touchdown := pose < IDLE_FRAMES or floori(next_phase * 2.0) != floori(stride_phase * 2.0)
	stride_phase = fposmod(next_phase, 1.0)
	set_process(false)
	_show_pose(IDLE_FRAMES + floori(stride_phase * RUN_FRAMES))
	if touchdown and player_driven:
		var forward := Vector2.from_angle(heading * SECTOR)
		var side := -1.0 if stride_phase < 0.5 else 1.0
		var claw := forward * TOUCHDOWN_LEAD + forward.orthogonal() * GROUND_PROJECTION * FOOT_SPACING * side
		footfall.emit(to_global(claw), clampf(distance / (drive_speed * delta), 0.0, 1.0))


func park() -> void:
	super()
	if is_node_ready():
		_settle()


func _settle() -> void:
	if pose < IDLE_FRAMES:
		return
	stride_phase = 0.0
	idle_phase = 0.0
	_show_pose(0)
	_update_idle_processing()


func _show_pose(next: int) -> void:
	if next == pose:
		return
	pose = next
	for layer: Sprite2D in [sprite, foreground, sun_shadow]:
		var region := layer.region_rect
		region.position.x = region.size.x * pose
		layer.region_rect = region
	# Keep the rider's hem on the saddle through each baked pose.
	var bob := 0.8 * sin(TAU * pose / IDLE_FRAMES)
	if pose >= IDLE_FRAMES:
		bob = 1.45 * (1.0 - cos(2.0 * TAU * (pose-IDLE_FRAMES) / RUN_FRAMES))
	driver_view.seat.z = resting_seat_height + 2.0 * bob
	driver_view.wheel_grips.z = 86.0 + 2.0 * bob
	if driver_view.visible:
		driver_view.turn(heading)


func wheel_contacts() -> PackedVector2Array:
	return PackedVector2Array()
