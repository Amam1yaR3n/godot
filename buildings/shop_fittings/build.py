"""Rebuild the packed atlas and drag-in Godot scenes from their native pixel sources."""

from PIL import Image
from pixel_parts import HERE
from furniture import furniture, wire_bin_front, display_trays
from counter import cash_register, counter, impulse_goods, open_cash_register
from merchandise import merchandise
from shelf_sets import shelf_parts
from walls import walls, broken_security_camera, wall_details
from service import service, service_parts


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


def scene(piece, regions, stock_scenes):
    w, h = piece.image.size
    lines = [
        "[gd_scene format=3]",
        "",
        '[ext_resource type="Texture2D" path="res://buildings/shop_fittings/fittings.png" id="atlas"]',
        "",
    ]
    for product in dict.fromkeys(product for product, _, _ in piece.stock):
        if product in stock_scenes:
            category, _ = stock_scenes[product]
            lines.insert(-1, f'[ext_resource type="PackedScene" path="res://buildings/shop_fittings/{category}/{product}.tscn" id="{product}"]')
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
    if piece.stock:
        lines += ["", '[node name="Stock" type="Node2D" parent="."]',
                  f"position = Vector2({-(w // 2)}, {-h})"]
        for index, (product, x, y) in enumerate(piece.stock):
            rx, ry, rw, rh = regions[product]
            if product in stock_scenes:
                _, density = stock_scenes[product]
                # Stock positions specify the upper left. A packed item anchors at its foot.
                px = x + (rw // 2) / density
                py = y + rh / density
                lines += ["", f'[node name="{product}{index + 1}" parent="Stock" instance=ExtResource("{product}")]',
                          f"position = Vector2({px:.9g}, {py:.9g})"]
                continue
            lines += ["", f'[node name="{product}{index + 1}" type="Sprite2D" parent="Stock"]',
                      f"position = Vector2({x}, {y})", 'texture = ExtResource("atlas")',
                      "centered = false", "region_enabled = true",
                      f"region_rect = Rect2({rx}, {ry}, {rw}, {rh})"]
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


def loose_parts():
    return [wire_bin_front(), *service_parts(), *impulse_goods(), *display_trays(), *shelf_parts(), *wall_details()]


def build():
    groups = {
        "furniture": furniture(),
        "counter": counter(),
        "goods": merchandise(),
        "walls": walls(),
        "service": service(),
        "parts": loose_parts(),
    }
    regions = pack(groups)
    stock_scenes = {piece.name: (category, piece.pixels_per_unit)
                    for category, pieces in groups.items() for piece in pieces
                    if piece.stock or piece.pixels_per_unit != 1}
    for category, pieces in groups.items():
        dest = HERE / category
        dest.mkdir(exist_ok=True)
        for piece in pieces:
            (dest / (piece.name + ".tscn")).write_text(scene(piece, regions, stock_scenes))
    open_cash_register(cash_register(), empty=True).image.save(HERE / "counter" / "cash_register_empty.png")
    broken_security_camera().save(HERE / "walls" / "broken_camera.png")
    return groups


if __name__ == "__main__":
    build()
