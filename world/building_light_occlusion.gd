extends Node2D

@export var window_lighting: Node

# Street lamps and headlights illuminate ground-level receivers (mask 1).
# Venue lights can also illuminate elevated building artwork (mask 4).
const ShadowCaster := preload("res://world/shadow_caster.gd")
const FixedWall := preload("res://world/fixed_wall_caster.gd")
const BUILDING_LIGHT_MASK := 4
const LOW_BARRIER_MASK := 8
var frontages := preload("res://world/frontage_surfaces.gd").new()
var wall_material := ShaderMaterial.new()


func _init() -> void:
	wall_material.shader = preload("res://world/frontage_light.gdshader")
	wall_material.set_shader_parameter("front_y", 1.0)
	wall_material.set_shader_parameter("lit_height", 36.0)


func _enter_tree() -> void:
	get_tree().node_added.connect(_on_node_added)


func _exit_tree() -> void:
	get_tree().node_added.disconnect(_on_node_added)


func _on_node_added(node: Node) -> void:
	if node.is_in_group(&"standalone_walls") and is_ancestor_of(node):
		node.ready.connect(_prepare_wall.bind(node), CONNECT_ONE_SHOT)
	elif node.scene_file_path.begins_with("res://buildings/") and is_ancestor_of(node):
		node.ready.connect(_prepare_building.bind(node), CONNECT_ONE_SHOT)


func _prepare_wall(wall: StaticBody2D) -> void:
	for foot in wall.get_children():
		if foot is CollisionPolygon2D or foot is CollisionShape2D:
			_add_wall_shadow(foot, LOW_BARRIER_MASK)
	for sprite: Sprite2D in wall.find_children("*", "Sprite2D", true, false):
		if sprite.z_index >= 0 and not sprite.material:
			sprite.material = wall_material


func _prepare_building(building: Node2D) -> void:
	var feet: Array[LightOccluder2D] = []
	var parts := building.find_children("*", "Node2D", true, false)
	for item in parts:
		if item.owner != building or not item.get_parent() is StaticBody2D:
			continue
		if item is CollisionPolygon2D or item is CollisionShape2D:
			var caster := _add_wall_shadow(item, BUILDING_LIGHT_MASK, building)
			if caster and item.disabled:
				item.hide()
			if caster and not item.get_parent().get_script():
				feet.append(caster)
	for item in parts:
		if item.owner != building or item.has_meta(&"day_parts") or not (item is Sprite2D or item is AnimatedSprite2D):
			continue
		var z := 0
		var layer := item as CanvasItem
		while layer != building:
			z += layer.z_index
			layer = layer.get_parent() as CanvasItem
		if z < 0 or not (item.light_mask & 1):
			continue
		# Detached roof art and elevated signs keep their own lighting and emission.
		if item is Sprite2D and not "roof" in String(item.name).to_lower() and not item.material:
			frontages.install(building, item, feet)
		else:
			item.light_mask = (item.light_mask & ~1) | BUILDING_LIGHT_MASK
	window_lighting.install(building)


func _add_wall_shadow(footprint: Node2D, mask: int, building: Node2D = null) -> LightOccluder2D:
	var points := PackedVector2Array()
	if footprint is CollisionPolygon2D:
		points = footprint.polygon
	elif footprint is CollisionShape2D and footprint.shape is RectangleShape2D:
		var rect: Rect2 = footprint.shape.get_rect()
		points = PackedVector2Array([rect.position, Vector2(rect.end.x, rect.position.y),
				rect.end, Vector2(rect.position.x, rect.end.y)])
	elif footprint is CollisionShape2D and footprint.shape is CircleShape2D:
		var radius: float = footprint.shape.radius
		for i in 12:
			points.append(Vector2.from_angle(TAU * i / 12) * radius)
	if points.size() < 3:
		return null
	var outline := OccluderPolygon2D.new()
	outline.polygon = points
	var fixed_wall: bool = building != null and not footprint.get_parent().get_script()
	if fixed_wall:
		var art := building.get_node_or_null(NodePath(String(footprint.name))) as Sprite2D
		if art:
			var bounds := Rect2(points[0], Vector2.ZERO)
			for point in points:
				bounds = bounds.expand(point)
			if art.get_rect().size.y - bounds.size.y < 28.0:
				mask = LOW_BARRIER_MASK
	var wall: LightOccluder2D = FixedWall.new() if fixed_wall and not footprint.get_script() and mask == BUILDING_LIGHT_MASK else ShadowCaster.new()
	wall.occluder = outline
	wall.occluder_light_mask = mask
	wall.sdf_collision = false
	wall.name = "LightBarrier"
	footprint.add_child(wall)
	return wall
