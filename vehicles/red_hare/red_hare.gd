@tool
extends VehicleChassis

signal hoof_struck(at: Vector2, speed_ratio: float)

const IDLE := 8
const WALK := 8
const GALLOP := 12
const BANK := 14
const WALK_STRIDE := 62.0
const GALLOP_STRIDE := 136.0
# Hind left, hind right, fore left, fore right. Each marker is a planted drawing.
const WALK_STRIKES := [0.0, 0.5, 0.25, 0.75]
const GALLOP_STRIKES := [0.0, 2.0/12, 5.0/12, 7.0/12]

var pose := 0
var stride_phase := 0.0
var idle_phase := 0.0
var galloping := false
@onready var resting_height: float = $Sprite/DriverView.seat.z
@onready var grip_height: float = $Sprite/DriverView.wheel_grips.z
@onready var shadow: Sprite2D = $Sprite/SunShadow
@onready var foreground: Sprite2D = $Sprite/DriverView/Foreground
@onready var sensor: VisibleOnScreenNotifier2D = $VisibilitySensor
@onready var voice := $Voice


func _ready() -> void:
	super()
	set_process(false)
	if not Engine.is_editor_hint():
		sensor.screen_entered.connect(_update_idle)
		sensor.screen_exited.connect(_update_idle)


func _update_idle() -> void:
	set_process(not condition.wrecked and sensor.is_on_screen() and pose < IDLE)


func _process(delta: float) -> void:
	idle_phase = fposmod(idle_phase + delta / 2.2, 1.0)
	_show_pose(floori(idle_phase * IDLE))


func _advance_chassis(bounds: Rect2, delta: float, steering: int) -> void:
	var start := global_position
	super(bounds, delta, steering)
	var distance := global_position.distance_to(start)
	if distance < 0.02:
		_settle()
		return
	var starting := pose < IDLE
	var speed := distance / delta
	galloping = speed > (118.0 if galloping else 143.0)
	if player_driven:
		voice.track_gallop(galloping, delta)
	var stride := GALLOP_STRIDE if galloping else WALK_STRIDE
	var next_phase := stride_phase + distance / stride
	set_process(false)
	if player_driven:
		var strikes: Array = GALLOP_STRIKES if galloping else WALK_STRIKES
		for hoof in 4:
			var mark: float = strikes[hoof]
			if floori(next_phase-mark) > floori(stride_phase-mark) or (starting and hoof == 0):
				var side := -1 if hoof % 2 == 0 else 1
				var fore := hoof >= 2
				var base := Vector2(16 if fore else -18, -side * (9.1 if fore else 6.65))
				var forward := Vector2.from_angle(heading * SECTOR)
				var lead := stride * (0.23 if galloping else 0.49) * 0.5
				var at := base.rotated(heading * SECTOR) * GROUND_PROJECTION + forward * lead
				hoof_struck.emit(to_global(at), clampf(speed / drive_speed, 0.0, 1.0))
	stride_phase = fposmod(next_phase, 1.0)
	var frame_index := IDLE + floori(stride_phase * WALK)
	if galloping:
		frame_index = IDLE + WALK + floori(stride_phase * GALLOP)
	_show_pose(frame_index)


func show_driver(occupied: bool) -> void:
	var mounting: bool = occupied and player_driven and not driver_view.visible
	super(occupied)
	if mounting:
		voice.mount()
	elif not occupied:
		voice.dismount()


func park() -> void:
	super()
	if is_node_ready():
		_settle()


func _settle() -> void:
	if pose < IDLE:
		return
	voice.rest()
	stride_phase = 0.0
	idle_phase = 0.0
	galloping = false
	_show_pose(0)
	_update_idle()


func _show_pose(next: int) -> void:
	if next == pose:
		return
	pose = next
	for layer: Sprite2D in [sprite, foreground, shadow]:
		var region := layer.region_rect
		region.position = Vector2((pose % BANK) * region.size.x, (pose / BANK) * region.size.y)
		layer.region_rect = region
	var bob := 0.55 * sin(TAU * pose / IDLE)
	if pose >= IDLE + WALK:
		bob = 1.6 - 2.3 * cos(TAU * (pose-IDLE-WALK) / GALLOP - 0.9)
	elif pose >= IDLE:
		bob = 0.75 * sin(2.0 * TAU * (pose-IDLE) / WALK)
	driver_view.seat.z = resting_height + 2.0 * bob
	driver_view.wheel_grips.z = grip_height + 2.0 * bob
	if driver_view.visible:
		driver_view.turn(heading)


func wheel_contacts() -> PackedVector2Array:
	return PackedVector2Array()
