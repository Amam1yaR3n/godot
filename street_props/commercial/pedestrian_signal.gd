@tool
extends Node2D

@export var walk := false:
    set(value):
        walk = value
        if is_node_ready():
            $Walk.visible = walk
            $Stop.visible = not walk

@export var cycle := true
var elapsed := 0.0

func _ready() -> void:
    walk = walk

func _process(delta: float) -> void:
    if Engine.is_editor_hint() or not cycle:
        return
    elapsed += delta
    if elapsed >= (6.0 if walk else 9.0):
        elapsed = 0.0
        walk = not walk
