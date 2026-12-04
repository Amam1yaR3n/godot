"""Native-pixel construction and Godot export for commercial street furniture."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

INK = "#434e4c"
STEEL = "#697c7c"
SILVER = "#a6b2a7"
CREAM = "#efe1bf"
PAPER = "#f5edd5"
TEAL = "#507e81"
BLUE = "#5e8fa2"
CORAL = "#ca8068"
GOLD = "#d1ab70"
WOOD = "#ad8968"
DARK = "#364d52"


class Prop:
    def __init__(self, width, height, anchor):
        self.art = Image.new("RGBA", (width, height))
        self.d = ImageDraw.Draw(self.art)
        self.glow = Image.new("RGBA", self.art.size)
        self.emit = ImageDraw.Draw(self.glow)
        self.overhead = Image.new("RGBA", self.art.size)
        self.cast_outline = []
        self.anchor = anchor

    def panel(self, box, color, depth=3, top=SILVER, side=STEEL):
        """South-facing bevelled slab with a shallow, orthographic top plane."""
        x,y,r,b = box
        self.d.rectangle((x,y+depth,r,b), fill=color, outline=INK)
        self.d.polygon([(x,y+depth),(x+1,y),(r-1,y),(r,y+depth)],fill=top,outline=INK)
        self.d.line((x+1,y+depth,r-1,y+depth),fill=side)
        self.d.line((r-1,y+depth+1,r-1,b-1),fill=side)

    def save(self, name, foot=None, *, light=None, street_lamp_pool=None, ground=False, shadow=True, extra_feet=()):
        if not ground:
            ink_silhouette(self.art, INK)
        ax,ay = self.anchor
        layers = [("Art", self.art, 0)]
        if self.overhead.getbbox():
            ink_silhouette(self.overhead, INK)
            layers.append(("Overhead", self.overhead, 1))
        if shadow:
            shade = Image.new("RGBA", self.art.size)
            pen = ImageDraw.Draw(shade)
            w,h = foot or (6,4)
            reach = max(5,min(self.art.width-ax-2,round(ay*.43)))
            pen.polygon([(ax-w//2,ay),(ax,ay-h//2),(ax+reach-3,ay-h//2),
                         (ax+reach,ay+1),(ax+reach-3,ay+h//2+2),(ax,ay+h//2)],
                        fill=(61,65,56,49))
            if self.cast_outline:
                pen.polygon(self.cast_outline, fill=(61,65,56,49))
            pen.ellipse((ax-w//2,ay-h//2,ax+w//2,ay+h//2),fill=(56,60,52,66))
            layers.insert(0,("SunShadow",shade,-1))
        if light or street_lamp_pool:
            layers.append(("Glow",self.glow,0))
        resources, nodes, shapes = [], [], []
        for label,img,z in layers:
            bounds = img.getbbox()
            if not bounds:
                raise ValueError(f"{name}/{label} has no painted pixels")
            file = f"{name}_{label}.png"
            img.crop(bounds).save(HERE/file)
            resources.append(f'[ext_resource type="Texture2D" path="res://street_props/commercial/{file}" id="{label}"]')
            nodes.extend([f'[node name="{label}" type="Sprite2D" parent="."]',
                          f'z_index = {z}', 'centered = false',
                          f'offset = Vector2({bounds[0]-ax}, {bounds[1]-ay})',
                          f'texture = ExtResource("{label}")'])
            if label == "Glow":
                nodes.extend(['visible = false','material = SubResource("emissive")'])
            nodes.append('')
        if light or street_lamp_pool:
            shapes.extend(['[sub_resource type="CanvasItemMaterial" id="emissive"]','light_mode = 1',''])
        if street_lamp_pool:
            resources.append('[ext_resource type="PackedScene" path="res://street_props/StreetLampLight.tscn" id="light"]')
            x, y = street_lamp_pool
            nodes.extend(['[node name="Lamp" parent="." node_paths=PackedStringArray("emission", "day_shadow") instance=ExtResource("light")]',
                          f'position = Vector2({x}, {y})', 'emission = NodePath("../Glow")',
                          'day_shadow = NodePath("../SunShadow")', ''])
        elif light:
            resources.append('[ext_resource type="PackedScene" path="res://street_props/nightlife/VenueLight.tscn" id="light"]')
            lx,ly,scale = light
            nodes.extend(['[node name="Lamp" parent="." node_paths=PackedStringArray("emission") groups=["street_beacons"] instance=ExtResource("light")]',
                          f'position = Vector2({lx-ax}, {ly-ay})',f'texture_scale = {scale}',
                          'color = Color(1, 0.86, 0.66, 1)','peak_energy = 0.55',
                          'emission = NodePath("../Glow")',''])
        feet = ([(0,0,*foot)] if foot else []) + list(extra_feet)
        for i,(x,y,w,h) in enumerate(feet):
            shapes.extend([f'[sub_resource type="RectangleShape2D" id="foot{i}"]',
                           f'size = Vector2({w}, {h})',''])
            nodes.extend([f'[node name="Foot{i}" type="CollisionShape2D" parent="."]',
                          f'position = Vector2({x}, {y})',f'shape = SubResource("foot{i}")',''])
        kind = 'StaticBody2D' if feet else 'Node2D'
        prop_group = {
            "EmptyCycleDock": "available_cycle_docks", "DockWithBike": "occupied_cycle_docks",
            "DeliveryScooterEast": "motor_scooters", "DeliveryScooterSouth": "motor_scooters",
        }.get(name)
        groups = f' groups=["{prop_group}"]' if prop_group else ''
        scene = ['[gd_scene format=3]','',*resources,'',*shapes,
                 f'[node name="{name}" type="{kind}"{groups}]','texture_filter = 1',
                 f'z_index = {1 if ground else 2}','',*nodes]
        (HERE/f'{name}.tscn').write_text('\n'.join(scene))
