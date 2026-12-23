extends Sprite2D

## Each row is a native-pixel pose. The column is the orientation chosen by the prop.
@export var cycle_seconds := 2.4
var phase := 0.0
var period := 1.0

func _ready() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(Vector2i(get_parent().global_position.round())) ^ hash(texture.resource_path.get_file().get_slice("_", 0).get_slice(".", 0))
	period = cycle_seconds * rng.randf_range(0.86, 1.16)
	phase = rng.randf()
	_update_pose()
	AmbientTick.gate(self)

func _process(delta: float) -> void:
	phase = fposmod(phase + delta / period, 1.0)
	_update_pose()

func _update_pose() -> void:
	frame_coords = Vector2i(frame_coords.x, mini(int(phase * vframes), vframes - 1))
