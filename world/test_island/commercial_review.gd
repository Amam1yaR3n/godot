extends Node

# Controls for this test scene only. All variants occupy their actual island lot.
const VIEWS := ["Front", "Back", "Side"]
@onready var district: Node2D = $"../Objects/CommercialBuildings"
@onready var player: CharacterBody2D = $"../Objects/PoloMan"
var current := 0


func _unhandled_key_input(event: InputEvent) -> void:
    if not event is InputEventKey or not event.pressed or event.echo or not player.visible:
        return
    match event.keycode:
        KEY_PAGEDOWN: current = wrapi(current + 1, 0, district.get_child_count())
        KEY_PAGEUP: current = wrapi(current - 1, 0, district.get_child_count())
        KEY_HOME:
            var old := district.get_child(current) as Node2D
            var location := old.scene_file_path.trim_suffix(".tscn")
            for i in VIEWS.size():
                if location.ends_with(VIEWS[i]):
                    var path := location.trim_suffix(VIEWS[i]) + str(VIEWS[(i+1)%VIEWS.size()]) + ".tscn"
                    var variant := (load(path) as PackedScene).instantiate() as Node2D
                    variant.position = old.position
                    var old_name := old.name
                    district.remove_child(old)
                    old.queue_free()
                    variant.name = old_name
                    district.add_child(variant)
                    district.move_child(variant,current)
                    break
        _: return
    var building := district.get_child(current) as Node2D
    var south := 0.0
    for shape in building.get_node("Footprint").get_children():
        if shape is CollisionPolygon2D:
            for corner in shape.polygon:
                south = maxf(south, corner.y)
    player.global_position = building.global_position + Vector2(0,south+24)
    player.velocity = Vector2.ZERO
    player.get_node("FollowCamera").reset_smoothing()
    get_viewport().set_input_as_handled()
