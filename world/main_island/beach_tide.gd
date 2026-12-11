extends Line2D

## Shared by the swash material and birds foraging at its edge.
const PERIOD := 7.2
var phase := 0.0
var level := 0.5
var _shore_sections: Array[Rect2] = []
@onready var swash := material as ShaderMaterial

func _ready() -> void:
	item_rect_changed.connect(_clear_sections)
	process_priority = -1
	swash.set_shader_parameter("beach_phase", phase)

func _process(delta: float) -> void:
	phase = fmod(phase + delta * TAU / PERIOD, TAU)
	level = 0.5 + 0.5 * sin(phase)
	swash.set_shader_parameter("beach_phase", phase)

func _clear_sections() -> void:
	_shore_sections.clear()


## The shoreline bends around the island. A single bounding box includes inland streets.
func intersects_view(world_view: Rect2) -> bool:
	if _shore_sections.is_empty():
		var path := points
		for first in range(0, path.size() - 1, 12):
			var box := Rect2(path[first], Vector2.ZERO)
			for i in range(first + 1, mini(first + 13, path.size())):
				box = box.expand(path[i])
			_shore_sections.append(box)
	var local_view := (global_transform.affine_inverse() * world_view).grow(width)
	for section in _shore_sections:
		if local_view.intersects(section, true):
			return true
	return false
