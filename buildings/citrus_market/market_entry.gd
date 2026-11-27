extends StaticBody2D

@export var span := Vector2(48, 0)
var opening := 0.0


func _physics_process(delta: float) -> void:
    var occupied := false
    for visitor in $Approach.get_overlapping_bodies():
        if visitor is CharacterBody2D:
            occupied = true
            break
    var next := move_toward(opening, float(occupied), 2.6 * delta)
    if next != opening:
        opening = next
        $Threshold.disabled = opening > 0.72
        $Threshold.visible = not $Threshold.disabled
        queue_redraw()


func _draw() -> void:
    for dir: float in [-1.0, 1.0]:
        var inner := (dir * span * 0.5 * opening).round()
        var outer := inner + dir * span * 0.5
        var top := Vector2(0, -38)
        if absf(span.x) < 1:
            draw_line(inner, inner + top, Color("#58756d"), 2)
            draw_line(inner + top, outer + top, Color("#81958a"), 2)
        else:
            var points := PackedVector2Array([inner, outer, outer + top, inner + top])
            draw_colored_polygon(points, Color("#7c9f96"))
            points.append(inner)
            draw_polyline(points, Color("#465e58"), 2)
            var grip := inner + dir * Vector2(4, 0)
            draw_line(grip + Vector2.UP * 10, grip + Vector2.UP * 20, Color("#e6d4b2"), 2)
