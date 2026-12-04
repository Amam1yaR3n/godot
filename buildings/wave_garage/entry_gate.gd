extends StaticBody2D

@export var closed_span := Vector2(66,0)
var lift := 0.0
var registry: Node


func _physics_process(delta: float) -> void:
    if not is_instance_valid(registry):
        registry = get_tree().get_first_node_in_group(&"garage_registry")
    var allowed := registry == null or bool(registry.can_enter(get_parent().name))
    if not allowed and lift == 0:
        return
    var occupied := false
    for visitor in $Approach.get_overlapping_bodies():
        if visitor is CharacterBody2D and (allowed or (lift > 0 and absf(to_local(visitor.global_position).y) < 25)):
            occupied = true
            break
    var next := move_toward(lift, float(occupied), delta * 2.5)
    if next != lift:
        lift = next
        $Arm.disabled = lift > 0.82
        $Arm.visible = not $Arm.disabled
        queue_redraw()


func _draw() -> void:
    var angle := lift * PI * 0.5
    var start := Vector2(0,-10)
    var end := start + closed_span*cos(angle) + Vector2.UP*roundf(50*sin(angle))
    draw_line(start.round(),end.round(),Color("#706355"),5)
    draw_line(start.round(),end.round(),Color("#efcfaa"),3)
    for i in range(1,12,2):
        draw_line(start.lerp(end,i/12.0).round(),start.lerp(end,(i+1)/12.0).round(),Color("#c87d65"),3)
    draw_rect(Rect2(-3,-16,7,17),Color("#756952"))
    draw_rect(Rect2(-2,-15,5,13),Color("#d8b075"))
    draw_rect(Rect2(-1,-14,3,3),Color("#52665d"))
