extends Line2D

## Shared by the swash material and birds foraging at its edge.
const PERIOD := 7.2
var phase := 0.0
var level := 0.5
@onready var swash := material as ShaderMaterial

func _ready() -> void:
	process_priority = -1
	swash.set_shader_parameter("beach_phase", phase)

func _process(delta: float) -> void:
	phase = fmod(phase + delta * TAU / PERIOD, TAU)
	level = 0.5 + 0.5 * sin(phase)
	swash.set_shader_parameter("beach_phase", phase)
