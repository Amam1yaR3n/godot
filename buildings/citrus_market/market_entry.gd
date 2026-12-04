extends StaticBody2D

signal travel_changed(amount: float)

@export var span := Vector2(48, 0)
var opening := 0.0
var _requested_seconds := 0.0


func request_open() -> void:
    _requested_seconds = 1.0


func _physics_process(delta: float) -> void:
    var occupied := false
    for visitor in $Approach.get_overlapping_bodies():
        if visitor is CharacterBody2D:
            occupied = true
            break
    _requested_seconds = maxf(0.0, _requested_seconds - delta)
    var next := move_toward(opening, float(occupied or _requested_seconds > 0.0), 2.6 * delta)
    if next != opening:
        opening = next
        $Threshold.disabled = opening > 0.72
        $Threshold.visible = not $Threshold.disabled
        travel_changed.emit(opening)
        queue_redraw()


func _draw() -> void:
    # Both panes travel behind the fixed casing. Only their leading portions
    # remain visible between the meeting line and the corresponding jamb.
    var top := Vector2(0, -36)
    var sill := Vector2(0, -2)
    for direction: float in [-1.0, 1.0]:
        var pocket := (direction * span * 0.5).round()
        if absf(span.x) >= 1:
            pocket.x -= signf(pocket.x)
        var lead := (pocket * opening).round()
        if lead == pocket:
            continue
        if absf(span.x) < 1:
            draw_line(lead + sill, lead + top, Color("#58756d"), 1)
            draw_line(lead + top, pocket + top, Color("#81958a"), 1)
            continue
        var points := PackedVector2Array([lead + sill, pocket + sill, pocket + top, lead + top])
        draw_colored_polygon(points, Color("#7c9f96"))
        draw_line(lead + top, pocket + top, Color("#465e58"), 1)
        draw_line(lead + sill, pocket + sill, Color("#465e58"), 1)
        draw_line(lead + top, lead + sill, Color("#465e58"), 1)
        var grip := lead + Vector2(signf(pocket.x) * 4, 0)
        if absf(grip.x) < absf(pocket.x):
            draw_line(grip + Vector2.UP * 10, grip + Vector2.UP * 20, Color("#e6d4b2"), 2)
