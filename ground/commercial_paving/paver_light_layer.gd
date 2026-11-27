extends TileMapLayer

# Matching lens masks occupy the lower two rows of the same atlas.
const GLOW_OFFSET := Vector2i(0, 2)
var emission: TileMapLayer

func _ready() -> void:
    add_to_group(&"street_beacons")
    emission = TileMapLayer.new()
    emission.tile_set = tile_set
    var lens_material := CanvasItemMaterial.new()
    lens_material.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
    emission.material = lens_material
    for cell in get_used_cells():
        emission.set_cell(cell, get_cell_source_id(cell),
            get_cell_atlas_coords(cell) + GLOW_OFFSET, get_cell_alternative_tile(cell))
    add_child(emission)
    set_strength(0.0)

func set_strength(strength: float) -> void:
    emission.visible = strength > 0.001
    emission.self_modulate.a = strength
