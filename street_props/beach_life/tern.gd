extends Node2D

const PASS_SECONDS := 7.0
@export var inland := Vector2.UP
@onready var bird: Sprite2D = $Art
@onready var shade: Sprite2D = $WaterShadow
var elapsed := 0.0
var interval := 16.0

func _ready() -> void:
	var seed_value := absi(hash(global_position))
	interval += seed_value % 7
	elapsed = fmod(seed_value * 0.01, interval)
	AmbientTick.gate(self)

func _process(delta: float) -> void:
	elapsed = fmod(elapsed + delta, interval)
	visible = elapsed < PASS_SECONDS
	if not visible:
		return
	var t := elapsed / PASS_SECONDS
	var tangent := Vector2(inland.y, -inland.x)
	var path := tangent * lerpf(-205.0,205.0,t) - inland * (8.0*sin(PI*t))
	var height := 11.0 + 5.0*sin(TAU*t)
	bird.position = (path - Vector2(0,height)).round()
	bird.flip_h = tangent.x < 0.0
	var beat := fmod(elapsed,1.8)
	bird.frame = [1,0,2,0][floori(beat*8.0)%4] if beat < 0.5 else 0
	shade.position = (path + Vector2(4, 3)).round()
	shade.flip_h = bird.flip_h
	shade.frame = bird.frame
	modulate.a = smoothstep(0.0,0.09,t) * (1.0-smoothstep(0.91,1.0,t))
