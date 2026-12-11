"""Native pixel layers and matching collision geometry for south-facing private garages."""

from pathlib import Path
import sys
from PIL import Image, ImageDraw


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from weapon_case import place_weapon_case


class Layer:
    def __init__(self, width, height, origin):
        self.im = Image.new("RGBA", (width, height))
        self.draw = ImageDraw.Draw(self.im)
        self.ox, self.oy = origin

    def rect(self, l, t, r, b, fill, edge=None):
        self.draw.rectangle((self.ox + l, self.oy + t, self.ox + r, self.oy + b), fill, edge)

    def line(self, points, color):
        self.draw.line([(self.ox + x, self.oy + y) for x, y in points], color)

    def poly(self, points, fill, edge=None):
        self.draw.polygon([(self.ox + x, self.oy + y) for x, y in points], fill, edge)

    def oval(self, l, t, r, b, fill, edge=None):
        self.draw.ellipse((self.ox + l, self.oy + t, self.ox + r, self.oy + b), fill, edge)


def vec(x, y):
    return f"Vector2({x:g}, {y:g})"


class Garage:
    def __init__(self, directory, name, width, depth, door_width, door_height):
        self.directory = Path(directory)
        self.name = name
        self.w, self.d = width // 2, depth
        self.gate, self.h = door_width // 2, door_height
        self.origin = (self.w + 14, depth + 110)
        self.width = 2 * self.origin[0] + 1
        self.layers = []
        self.feet = []
        self.props = []
        self.floor = self.layer("Slab", 0, -1)
        self.inside = self.layer("Interior", -depth)
        self.front = self.layer("Piers", 1)
        self.roof = self.layer("Roof", 2)
        self.glass = self.layer("LampGlass", 1)
        self.shutter = Image.new("RGBA", (door_width, door_height))

    def layer(self, name, sort_y, z=0):
        layer = Layer(self.width, self.origin[1] + 40, self.origin)
        self.layers.append((name, sort_y, z, layer))
        return layer

    def foot(self, name, left, top, right, bottom, group="Walls"):
        self.feet.append((name, left, top, right, bottom, group))

    def shell(self, slab, shade, back, trim, wall, edge):
        w, d, g, h = self.w, self.d, self.gate, self.h
        f = self.floor
        f.rect(-w, -d, w, 1, slab, edge)
        f.poly(
            [(-w + 3, -d + 2), (w - 3, -d + 2), (w - 3, -38), (g // 2, -30), (-g // 2, -22), (-w + 3, -22)],
            shade,
        )
        f.line([(-w + 4, -d // 2), (w - 4, -d // 2)], "#858579")
        # Only the threshold belongs to the slab. Each street supplies its own approach.
        for left, right in ((-w - 2, -g), (g, w + 2)):
            f.rect(left, 0, right, 3, slab, trim)
        f.rect(-g, -2, g, 2, "#77786d")
        f.line([(-g + 1, -1), (g - 1, -1)], "#c6c2af")
        sun = self.layer("SunShadow", 1, -1)
        sun.poly([(w, -d), (w + 11, -d + 7), (w + 11, 8), (-w + 9, 8),
                  (-w, 1), (w, 1)], (54, 54, 47, 50))
        for left, right in ((-w, -g), (g, w)):
            sun.poly([(left, 3), (right, 3), (right + 4, 6), (left + 4, 6)],
                     (53, 49, 40, 67))
        f.rect(-19, -d + 17, 19, -d + 21, "#a49b82", "#746f60")
        f.line([(-18, -d + 18), (18, -d + 18)], "#cec09e")
        # Low ledges can be walked on, but guide a single car between their inner edges.
        for side in (-1, 1):
            x1, x2 = sorted((side * (w - 3), side * 31))
            f.rect(x1, -d + 20, x2, -d // 3, "#a7a390", "#827e6e")
            f.line([(x1 + 1, -d + 21), (x2 - 1, -d + 21)], "#bfb9a0")
            self.foot("WestGuide" if side < 0 else "EastGuide", x1, -d + 20, x2, -d // 3, "WheelGuides")
        a = self.inside
        a.rect(-w, -d - h, w, -d, back, edge)
        a.rect(-w + 2, -d - 6, w - 2, -d + 1, trim, edge)
        for x in (-w, w - 3):
            a.rect(x, -d, x + 3, -2, wall, edge)
            a.line([(x + 1, -d + 2), (x + 1, -3)], trim)
        self.foot("West", -w, -d, -w + 4, 0)
        self.foot("East", w - 4, -d, w, 0)
        self.foot("North", -w, -d, w, -d + 4)
        self.foot("WestPier", -w, -4, -g, 1)
        self.foot("EastPier", g, -4, w, 1)

    def roller(self, bottom, shade, light, pitch):
        g, h = self.gate, self.h
        d = ImageDraw.Draw(self.shutter)
        d.rectangle((0, 0, g * 2 - 1, h - 1), bottom)
        for y in range(1, h - 3, pitch):
            d.line((0, y, g * 2 - 1, y), fill=shade)
            d.line((1, y + 1, g * 2 - 2, y + 1), fill=light)
        d.line((0, 0, 0, h - 1), fill=shade)
        d.rectangle((0, h - 2, g * 2 - 1, h - 1), fill=shade)
        d.rectangle((g - 6, h - 9, g + 5, h - 7), fill=shade)
        d.line((g - 5, h - 9, g + 4, h - 9), fill=light)

    def save(self, *, case_parent=None, case_position=None, case_frame=0):
        # Crop transparent margins before packing so the GPU only draws the inked area.
        strips = []
        for name, sort_y, z, layer in self.layers:
            box = layer.im.getbbox()
            if box:
                strips.append((name, sort_y, z, box, layer.im.crop(box)))
        width = max(sprite.width for *_, sprite in strips)
        atlas = Image.new("RGBA", (width, sum(sprite.height + 2 for *_, sprite in strips)))
        base = "res://buildings/" + self.directory.name + "/"
        resources = [
            "[gd_scene format=3]",
            f'[ext_resource type="Texture2D" path="{base}garage.png" id="atlas"]',
            f'[ext_resource type="Texture2D" path="{base}shutter.png" id="slats"]',
            '[ext_resource type="Script" path="res://buildings/single_garage/garage_door.gd" id="door"]',
            '[sub_resource type="CanvasItemMaterial" id="lamp"]\nlight_mode = 1',
        ]
        nodes = [
            f'[node name="{self.name}" type="Node2D"]\ntexture_filter = 1\ny_sort_enabled = true\nz_index = 2'
        ]
        y = 0
        for name, sort_y, z, box, sprite in strips:
            atlas.paste(sprite, (0, y))
            offset = vec(box[0] - self.origin[0], box[1] - self.origin[1] - sort_y)
            nodes.append(
                f'[node name="{name}" type="Sprite2D" parent="."]\nposition = {vec(0, sort_y)}\nz_index = {z}\ncentered = false\noffset = {offset}\ntexture = ExtResource("atlas")\nregion_enabled = true\nregion_rect = Rect2(0, {y}, {sprite.width}, {sprite.height})'
            )
            if name == "LampGlass":
                nodes[-1] += '\nmaterial = SubResource("lamp")'
            y += sprite.height + 2
        atlas.save(self.directory / "garage.png")
        self.shutter.save(self.directory / "shutter.png")

        def shape(name, width, height):
            resources.append(
                f'[sub_resource type="RectangleShape2D" id="{name}"]\nsize = {vec(width, height)}'
            )

        for group in ("Walls", "WheelGuides"):
            nodes.append(f'[node name="{group}" type="StaticBody2D" parent="."]')
            if group == "WheelGuides":
                nodes[-1] += "\ncollision_layer = 2\ncollision_mask = 0"
            for name, l, t, r, b, owner in self.feet:
                if owner != group:
                    continue
                shape(name, r - l, b - t)
                nodes.append(
                    f'[node name="{name}" type="CollisionShape2D" parent="{group}"]\nposition = {vec((l + r) / 2, (t + b) / 2)}\nshape = SubResource("{name}")'
                )
                if group == "WheelGuides":
                    nodes[-1] += "\nvisible = false"
        for name, path, x, y in self.props:
            resources.insert(1, f'[ext_resource type="PackedScene" path="{path}" id="{name}"]')
            nodes.append(
                f'[node name="{name}" parent="." instance=ExtResource("{name}")]\nposition = {vec(x, y)}\nz_index = 0'
            )
        g, h, w, d = self.gate, self.h, self.w, self.d
        shape("Barrier", 2 * g, 4)
        shape("Threshold", 2 * g + 1, 12)
        nodes.extend(
            [
                f'[node name="RollerDoor" type="StaticBody2D" parent="."]\nscript = ExtResource("door")\ntravel_seconds = 0.65\napproach = Rect2({-g - 4}, {-d}, {2 * g + 8}, {d + 57})\ninterior = Rect2({-w + 2}, {-d}, {2 * w - 4}, {d - 1})',
                '[node name="Barrier" type="CollisionShape2D" parent="RollerDoor"]\nshape = SubResource("Barrier")',
                f'[node name="Slats" type="Sprite2D" parent="RollerDoor"]\ncentered = false\noffset = {vec(-g, -h)}\ntexture = ExtResource("slats")\nregion_enabled = true\nregion_rect = Rect2(0, 0, {2 * g}, {h})',
                '[node name="Threshold" type="Area2D" parent="RollerDoor"]\ncollision_layer = 0\ncollision_mask = 3\nmonitorable = false',
                '[node name="Clearance" type="CollisionShape2D" parent="RollerDoor/Threshold"]\nshape = SubResource("Threshold")',
            ]
        )
        scene = "\n\n".join(resources + nodes)
        if case_parent is not None:
            scene = place_weapon_case(scene, case_parent, *case_position, case_frame)
        (self.directory / (self.name + ".tscn")).write_text(scene)
