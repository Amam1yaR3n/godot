extends Sprite2D

# Centre of the second lens in model coordinates; the red lens mirrors its X.
@export var lamp_mount: Vector3
@export var red_light: Color
@export var second_light: Color
@export var red_energy: float
@export var second_energy: float
@export var siren_requires_dispatch := false

var elapsed := 0.0
var _ambient_factor := 0.18
@onready var body: Sprite2D = get_parent()
@onready var spill: PointLight2D = $Spill
@onready var siren := get_node_or_null("Siren") as AudioStreamPlayer2D


func _ready() -> void:
	set_process(false)


func set_active(active: bool, dispatched := false) -> void:
	visible = active
	spill.enabled = active
	var audible := active and (dispatched or not siren_requires_dispatch)
	if siren and siren.playing != audible:
		if audible:
			siren.play()
		else:
			siren.stop()
	elapsed = 0.0
	set_process(active)
	if active:
		_apply_phase(0, body.frame_coords.y)


# Use the street lighting's dusk ramp for reflected light; the lenses flash all day.
func set_strength(dusk: float) -> void:
	_ambient_factor = lerpf(0.18, 1.0, dusk)
	_update_energy(frame_coords.x)


func _update_energy(phase: int) -> void:
	spill.energy = (red_energy if phase == 0 else second_energy) * _ambient_factor


func _process(delta: float) -> void:
	elapsed = fmod(elapsed + delta, 0.8)
	var phase := int(elapsed >= 0.4)
	if frame_coords != Vector2i(phase, body.frame_coords.y):
		_apply_phase(phase, body.frame_coords.y)


func _apply_phase(phase: int, heading: int) -> void:
	frame_coords = Vector2i(phase, heading)
	var x := -lamp_mount.x if phase == 0 else lamp_mount.x
	var ground := Vector2(x, lamp_mount.y).rotated((heading - 2) * PI / 4)
	var lens := Vector2(ground.x, 0.6 * ground.y - 0.8 * lamp_mount.z)
	spill.position = (lens / body.scale).round()
	spill.color = red_light if phase == 0 else second_light
	_update_energy(phase)
