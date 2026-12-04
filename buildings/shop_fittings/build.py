"""Rebuild the packed atlas and drag-in Godot scenes from their native pixel sources."""

from PIL import Image
from pixel_parts import HERE
from furniture import furniture
from counter import counter
from merchandise import merchandise
from walls import walls, broken_security_camera
from service import service


def pack(groups):
    atlas = Image.new("RGBA", (512, 512))
    regions = {}
    x, y, row_height = 1, 1, 0
    for pieces in groups.values():
        for piece in pieces:
            layers = [(piece.name, piece.image)]
            if piece.front is not None:
                layers.append((piece.name + "Lip", piece.front))
            for name, image in layers:
                w, h = image.size
                if x + w + 1 > atlas.width:
                    y += row_height + 2
                    x, row_height = 1, 0
                if y + h + 1 > atlas.height:
                    raise ValueError("Insufficient atlas space for " + name)
                atlas.paste(image, (x, y))
                regions[name] = (x, y, w, h)
                x += w + 2
                row_height = max(row_height, h)
    atlas.crop((0, 0, atlas.width, y + row_height + 1)).save(HERE / "fittings.png")
    return regions


def sprite_properties(regions, key):
    x, y, w, h = regions[key]
    return [
        'texture = ExtResource("atlas")',
        "centered = false",
        f"offset = Vector2({-(w // 2)}, {-h})",
        "region_enabled = true",
        f"region_rect = Rect2({x}, {y}, {w}, {h})",
    ]


def scene(piece, regions):
    w, h = piece.image.size
    lines = [
        "[gd_scene format=3]",
        "",
        '[ext_resource type="Texture2D" path="res://buildings/shop_fittings/fittings.png" id="atlas"]',
        "",
    ]
    if piece.name == "SecurityCamera":
        lines.insert(-1, '[ext_resource type="AudioStream" path="res://buildings/shop_fittings/walls/camera_spark.wav" id="spark"]')
    if piece.foot:
        width, depth = piece.foot
        lines += [
            '[sub_resource type="RectangleShape2D" id="feet"]',
            f"size = Vector2({width}, {depth})",
            "",
        ]
    lines += [
        f'[node name="{piece.name}" type="Sprite2D"]',
        "texture_filter = 1",
        *sprite_properties(regions, piece.name),
    ]
    if piece.pixels_per_unit != 1:
        scale = 1 / piece.pixels_per_unit
        lines.append(f"scale = Vector2({scale:.9g}, {scale:.9g})")
    if piece.foot:
        lines += [
            "",
            '[node name="Footprint" type="StaticBody2D" parent="."]',
            "collision_layer = 268435456",
            "collision_mask = 0",
            "",
            '[node name="Feet" type="CollisionShape2D" parent="Footprint"]',
            f"position = Vector2(0, {-depth / 2:g})",
            'shape = SubResource("feet")',
        ]
    for key, (x, y) in piece.sockets.items():
        lines += [
            "",
            f'[node name="{key}" type="Marker2D" parent="."]',
            f"position = Vector2({x - w // 2}, {y - h})",
        ]
    if piece.front is not None:
        lines += [
            "",
            '[node name="FrontEdge" type="Sprite2D" parent="."]',
            *sprite_properties(regions, piece.name + "Lip"),
        ]
    if piece.name == "SecurityCamera":
        lines += [
            "",
            '[node name="SparkSound" type="AudioStreamPlayer" parent="."]',
            'stream = ExtResource("spark")',
            'volume_db = -7.5',
        ]
    return "\n".join(lines) + "\n"


def build():
    groups = {
        "furniture": furniture(),
        "counter": counter(),
        "goods": merchandise(),
        "walls": walls(),
        "service": service(),
    }
    regions = pack(groups)
    for category, pieces in groups.items():
        dest = HERE / category
        dest.mkdir(exist_ok=True)
        for piece in pieces:
            (dest / (piece.name + ".tscn")).write_text(scene(piece, regions))
    broken_security_camera().save(HERE / "walls" / "broken_camera.png")
    return groups


if __name__ == "__main__":
    build()
