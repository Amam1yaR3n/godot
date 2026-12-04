"""Draw at map scale. All coordinates are native pixels, including collision footprints."""

from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WOOD = "#ab805b"
HONEY = "#d4af7d"
TIMBER = "#6e5548"
WOOD_INK = "#54463d"
STEEL = "#70877b"
MINT = "#a6b6a0"
METAL_INK = "#43564e"
CORAL = "#c17d66"
RUST = "#965c4c"
RED_INK = "#6a4941"
CREAM = "#e8d8ae"
LEAF = "#769369"
GREEN = "#526e53"
DARK_GREEN = "#3d5644"


class Drawing:
    def __init__(self, size, anchor):
        self.im = Image.new("RGBA", size)
        self.d = ImageDraw.Draw(self.im)
        self.anchor = anchor

    def save(self, name, feet=(), shadows=(), ground=False, pressed_texture=None, wheel_contact=False):
        self.im.save(HERE / f"{name}.png")
        path = f"res://street_props/community_life/{name}.png"
        header = [
            "[gd_scene format=3]",
            "",
            f'[ext_resource type="Texture2D" path="{path}" id="art"]',
            "",
        ]
        if pressed_texture:
            header.extend([
                '[ext_resource type="Script" path="res://vegetation/flower_border/vehicle_tracks.gd" id="tracks"]',
                f'[ext_resource type="Texture2D" path="res://street_props/community_life/{pressed_texture}" id="pressed"]',
                "",
            ])
        kind = "StaticBody2D" if feet else "Node2D"
        nodes = [
            f'[node name="{name}" type="{kind}"]',
            "texture_filter = 1",
            f"z_index = {1 if ground else 2}",
            "",
        ]
        if wheel_contact:
            header += ['[ext_resource type="Script" path="res://street_props/conditional_wheel_contact.gd" id="wheels"]', ""]
            nodes.insert(1, 'script = ExtResource("wheels")')
        ax, ay = self.anchor
        for i, (x, y, w, h) in enumerate(feet):
            header += [
                f'[sub_resource type="RectangleShape2D" id="foot{i}"]',
                f"size = Vector2({w}, {h})",
                "",
            ]
            nodes += [
                f'[node name="Foot{i}" type="CollisionShape2D" parent="."]',
                f"position = Vector2({x - ax}, {y - ay})",
                f'shape = SubResource("foot{i}")',
                "",
            ]
        for i, polygon in enumerate(shadows):
            coords = ", ".join(f"{x - ax}, {y - ay}" for x, y in polygon)
            nodes += [
                f'[node name="SunShadow{i}" type="Polygon2D" parent="."]',
                "z_index = -1",
                "color = Color(0.27, 0.26, 0.23, 0.22)",
                f"polygon = PackedVector2Array({coords})",
                "",
            ]
        nodes += [
            '[node name="Art" type="Sprite2D" parent="."]',
            "centered = false",
            f"offset = Vector2({-ax}, {-ay})",
            'texture = ExtResource("art")',
            "",
        ]
        if pressed_texture:
            nodes[-1:] = ['script = ExtResource("tracks")', 'pressed_texture = ExtResource("pressed")', ""]
        (HERE / f"{name}.tscn").write_text("\n".join(header + nodes))
