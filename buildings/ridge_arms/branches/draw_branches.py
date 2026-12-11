"""Bake each tenant at the existing street and interior pixel scales."""

import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
RIDGE = HERE.parent
BUILDINGS = RIDGE.parent
sys.path.insert(0, str(BUILDINGS.parent / "art_tools"))
from swing_door import swing_sheet

GLYPHS = {
    "R": (30, 17, 30, 20, 18),
    "I": (14, 4, 4, 4, 14),
    "D": (30, 17, 17, 17, 30),
    "G": (14, 16, 23, 17, 14),
    "E": (31, 16, 30, 16, 31),
    "A": (14, 17, 31, 17, 17),
    "M": (17, 27, 21, 17, 17),
    "S": (15, 16, 14, 1, 30),
}
EDGE = "#464c48"
PAPER = "#eed9ac"
GOLD = "#d8aa67"
BRANCHES = {
    "harbor": {
        "host": "shop_row/ShopRowFront",
        "left": -50,
        "base": 31,
        "width": 100,
        "door": 82,
        "palette": ("#4e666f", "#819397", "#ad7155", "#c09175", "#b1aca1"),
        "outline": [(20, 92), (380, 92), (380, 228), (133, 228), (133, 182), (20, 182)],
        "extras": [
            ("service/NestedCrates", 357, 161),
            ("service/StackedCartons", 360, 190),
            ("service/EmptyCrate", 348, 176),
        ],
        "exit_x": 285,
        "customer": (304, 126),
        "positions": {
            "Checkout": (138, 133),
            "HandgunCase": (86, 133),
            "Clerk": (152, 111),
            "LongGunBoard": (91, 82),
            "SideShelf": (323, 104),
            "WindowDisplay": (62, 179),
            "PackDisplay": (342, 195),
            "FittingBench": (197, 213),
        },
    },
    "central": {
        "host": "shop_row/ShopRowFront",
        "left": -50,
        "base": 31,
        "width": 100,
        "door": 18,
        "palette": ("#604a45", "#9a8470", "#845550", "#c8a579", "#b29c84"),
        "outline": [(115, 69), (285, 69), (285, 240), (115, 240)],
        "exit_x": 198,
        "positions": {
            "Clerk": (218, 91),
            "Checkout": (205, 111),
            "HandgunCase": (153, 111),
            "SideShelf": (252, 152),
            "ArmorStand": (145, 169),
            "RidgeLandscape": (142, 59),
        },
        "extras": [("walls/WallLamp", 145, 88), ("walls/FloorPlant", 139, 218)],
    },
    "beach": {
        "host": "shopfront_flats/ShopfrontFlatsFront",
        "left": -70,
        "base": 36,
        "width": 157,
        "door": 134,
        "palette": ("#537577", "#9bb2a1", "#bd8269", "#e6d3af", "#d6bfa4"),
        "outline": [
            (36, 90),
            (364, 90),
            (364, 188),
            (264, 188),
            (264, 235),
            (150, 235),
            (150, 188),
            (36, 188),
        ],
        "exit_x": 231,
        "customer": (274, 144),
        "positions": {
            "Checkout": (304, 123),
            "Clerk": (316, 102),
            "SideShelf": (72, 106),
            "WindowDisplay": (187, 175),
            "HandgunCase": (90, 171),
            "LongGunBoard": (205, 82),
        },
        "extras": [("walls/FloorPlant", 129, 103), ("walls/FloorPlant", 347, 174)],
    },
}


def brand(draw, x, y, ink):
    draw.line([(x, y + 5), (x + 5, y), (x + 8, y + 3), (x + 11, y - 1), (x + 17, y + 5)], GOLD, 2)
    x += 22
    for ch in "RIDGE ARMS":
        for row, bits in enumerate(GLYPHS.get(ch, ())):
            for col in range(5):
                if bits & (16 >> col):
                    draw.point((x + col, y + row), ink)
        x += 4 if ch == " " else 6


def storefront(key, cfg):
    dest = HERE / key
    dark, light, accent, rim, _ = cfg["palette"]
    width, door = cfg["width"], cfg["door"]
    image = Image.new("RGBA", (width, 65))
    d = ImageDraw.Draw(image)
    rect, line = d.rectangle, d.line
    rect((0, 4, width - 1, 64), light, EDGE)
    rect((1, 59, width - 2, 63), dark, EDGE)
    for x in (1, width - 5):
        rect((x, 9, x + 3, 59), rim, dark)
    # The stock and shelf continue into the recessed door behind the animated leaf.
    rect((door - 13, 21, door + 13, 63), rim, EDGE)
    rect((door - 11, 24, door + 10, 60), "#485852", dark)
    rect((door - 10, 41, door + 9, 43), "#a78161", "#6c6354")
    rect((door - 8, 36, door - 1, 40), "#a79b76", "#6c6354")
    line((door - 10, 56, door + 9, 56), light)
    a, b = (6, door - 17) if door > width // 2 else (door + 17, width - 7)
    rect((a, 21, b, 57), rim, dark)
    rect((a + 2, 23, b - 2, 54), "#677a76", EDGE)
    rect((a + 3, 47, b - 3, 49), "#a78b66", dark)
    stock = Image.open(RIDGE / "interior/stock.png")
    muffs = stock.crop((0, 30, 18, 47))
    case = stock.crop((40, 30, 67, 49))
    image.alpha_composite(muffs, (a + 4, 30))
    image.alpha_composite(case, (b - 29, 47 - case.height))
    rect((a + (b - a) // 2, 22, a + (b - a) // 2 + 2, 55), dark)
    line((a + 3, 26, a + 7, 23), "#a8b6aa")
    rect((2, 0, width - 3, 13), dark, EDGE)
    line((4, 1, width - 5, 1), rim)
    ink = Image.new("RGBA", image.size)
    brand(ImageDraw.Draw(ink), (width - 72) // 2, 4, PAPER)
    image.alpha_composite(ink)
    d.polygon([(4, 14), (width - 5, 14), (width - 1, 21), (0, 21)], accent, EDGE)
    for x in range(8, width - 6, 12):
        line((x, 15, x - 2, 20), rim, 3 if key == "beach" else 1)
    rect((1, 21, width - 2, 23), accent, EDGE)
    if key == "central":
        # Brass edged stone pilasters and a clipped lintel fit inside the host bay.
        for post in (0, width - 6):
            rect((post, 0, post + 5, 63), "#988e73", EDGE)
            for level in (7, 25, 53):
                rect((post, level, post + 5, level + 2), "#c5b38d", dark)
        rect((6, 13, width - 7, 22), accent, EDGE)
        line((7, 15, width - 9, 15), rim)
        d.polygon(
            [
                (door - 13, 28),
                (door - 13, 21),
                (door - 8, 16),
                (door + 8, 16),
                (door + 13, 21),
                (door + 13, 28),
                (door + 8, 22),
                (door - 8, 22),
            ],
            rim,
            EDGE,
        )
        rect((b - 18, 25, b - 4, 41), PAPER, dark)
        d.ellipse((b - 16, 27, b - 6, 38), outline=accent)
        d.ellipse((b - 13, 30, b - 9, 35), outline=accent)
        for left in range(a + 2, b - 6, 15):
            rect((left, 57, min(left + 12, b - 1), 63), accent, dark)
    elif key == "beach":
        # The two bays share one striped canvas awning, with a cut-out timber sign.
        rect((0, 0, width - 1, 13), fill=(0, 0, 0, 0))
        d.rounded_rectangle((width // 2 - 44, 0, width // 2 + 44, 14), radius=6, fill=accent, outline=EDGE)
        d.rounded_rectangle((width // 2 - 42, 2, width // 2 + 42, 12), radius=4, outline=rim)
        image.alpha_composite(ink)
        for x in range(2, width - 5, 18):
            d.polygon([(x + 4, 15), (x + 12, 15), (x + 10, 22), (x + 1, 22)], rim)
        for x in range(2, width - 8, 9):
            d.rounded_rectangle(
                (x, 21, x + 8, 25), radius=2, fill=rim if ((x - 2) // 9) % 2 == 0 else dark, outline=dark
            )
        rect((a + 26, 28, a + 43, 47), rim, dark)
        for radius in (6, 3):
            d.ellipse((a + 35 - radius, 37 - radius, a + 35 + radius, 37 + radius), outline=accent)
        for radius in (6, 4, 2):
            d.ellipse((b - 39 - radius, 35 - radius, b - 39 + radius, 39 + radius), outline=GOLD)
        for left in range(a + 3, b - 10, 22):
            rect((left, 58, min(left + 18, b - 2), 62), light, dark)
    image.save(dest / "front.png")
    ink.save(dest / "lettering.png")

    def leaf(s):
        s.panel(0, 0, 21, 37, dark, EDGE)
        s.panel(3, 3, 18, 22, "#99a9a3", EDGE)
        s.line([(4, 6), (16, 6)], "#b7c1b2")
        s.line([(10, 4), (10, 21)], dark)
        s.panel(3, 25, 18, 34, light, EDGE)
        s.line([(18, 21), (18, 25)], GOLD, 2)

    swing_sheet((28, 53), (2, 11), leaf).save(dest / "leaf.png")
    title = key.title()
    host = cfg["host"]
    left, base = cfg["left"], cfg["base"]
    scene = f'''[gd_scene format=3]

[ext_resource type="PackedScene" path="res://buildings/{host}.tscn" id="host"]
[ext_resource type="Texture2D" path="res://buildings/ridge_arms/branches/{key}/front.png" id="art"]
[ext_resource type="Texture2D" path="res://buildings/ridge_arms/branches/{key}/lettering.png" id="ink"]
[ext_resource type="Texture2D" path="res://buildings/ridge_arms/branches/{key}/leaf.png" id="leaf"]
[ext_resource type="PackedScene" path="res://buildings/ridge_arms/entrance/RidgeDoor.tscn" id="door"]

[sub_resource type="CanvasItemMaterial" id="letters"]
light_mode = 1

[node name="{title}ArmsFront" instance=ExtResource("host")]
metadata/host_facade = "res://buildings/{host}.tscn"

[node name="Storefront" type="Sprite2D" parent="."]
position = Vector2({left}, {base + 1})
centered = false
offset = Vector2(0, -65)
texture = ExtResource("art")

[node name="Letters" type="Sprite2D" parent="Storefront"]
centered = false
offset = Vector2(0, -65)
texture = ExtResource("ink")
material = SubResource("letters")

[node name="Entrance" parent="." instance=ExtResource("door")]
position = Vector2({left + door}, {base + 1})
interior_scene = "res://buildings/ridge_arms/branches/{key}/{title}Interior.tscn"

[node name="Leaf" parent="Entrance" index="0"]
texture = ExtResource("leaf")

[editable path="Entrance"]
'''
    (RIDGE / f"{title}ArmsFront.tscn").write_text(scene)


def room(key, cfg):
    dark, light, accent, rim, floor = cfg["palette"]
    points, exit_x = cfg["outline"], cfg["exit_x"]
    image = Image.new("RGBA", (400, 259))
    d = ImageDraw.Draw(image)
    d.polygon(points, floor)
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).polygon(points, 255)
    seams = Image.new("RGBA", image.size)
    sd = ImageDraw.Draw(seams)
    joint = {"harbor": "#a5a198", "central": "#ac9780", "beach": "#c4af91"}[key]
    pitch = {"harbor": 28, "central": 11, "beach": 19}[key]
    for row, y in enumerate(range(0, 259, pitch)):
        sd.line((0, y, 399, y), joint)
        for x in range((row % 3) * 22, 400, 76 if key != "beach" else 38):
            sd.line((x, y, x, y + pitch), joint)
    image.alpha_composite(Image.composite(seams, Image.new("RGBA", image.size), mask))
    walls = []

    def wall(x1, y1, x2, y2):
        walls.append((x1, y1, x2, y1, x2, y2, x1, y2))

    for (x, y), (u, v) in zip(points, points[1:] + points[:1]):
        if u > x:  # An exposed north wall rises behind the playable floor.
            d.rectangle((x, y - 59, u, y), light, EDGE)
            d.rectangle((x, y - 17, u, y - 2), dark, EDGE)
            d.rectangle((x, y - 59, u, y - 54), accent, EDGE)
            d.line((x + 1, y - 57, u - 1, y - 57), rim)
            for post in range(x + 6, u - 18, 68):
                d.rectangle((post, y - 52, post + 4, y - 2), dark, EDGE)
                d.line((post + 1, y - 51, post + 1, y - 3), rim)
                if post + 56 < u:
                    d.rectangle((post + 10, y - 47, post + 56, y - 32), rim, EDGE)
                    d.rectangle((post + 12, y - 45, post + 54, y - 34), "#a8bbb1", dark)
                    for bar in (post + 26, post + 40):
                        d.line((bar, y - 45, bar, y - 34), dark, 2)
            wall(x, y - 59, u, y)
        elif u < x:
            spans = [(u, x)]
            if y == max(p[1] for p in points) and u < exit_x < x:
                spans = [(u, exit_x - 21), (exit_x + 21, x)]
                d.rectangle((exit_x - 21, y - 2, exit_x + 21, y + 4), rim, EDGE)
                d.rectangle((exit_x - 19, y - 23, exit_x + 19, y - 9), dark, EDGE)
                for k in range(exit_x - 15, exit_x + 17, 4):
                    d.line((k, y - 20, k, y - 12), light)
                wall(exit_x - 22, y + 12, exit_x + 22, y + 18)
            for a, b in spans:
                d.rectangle((a, y - 10, b, y + 1), dark, EDGE)
                d.rectangle((a, y - 11, b, y - 8), rim, EDGE)
                wall(a, y - 9, b, y + 2)
        else:
            lo, hi = sorted((y, v))
            d.rectangle((x - 2, lo, x + 2, hi), dark, EDGE)
            d.line((x, lo + 1, x, hi - 1), rim)
            wall(x - 2, lo, x + 2, hi)
    if key == "harbor":
        for x in range(29, 369, 34):
            d.line((x, 36, x + 13, 44, x + 28, 36), accent, 2)
        d.line((22, 44, 378, 44), dark, 2)
        d.rectangle((168, 51, 254, 69), accent, EDGE)
        d.rectangle((170, 53, 252, 67), dark, rim)
        brand(d, 176, 58, PAPER)
    elif key == "central":
        # An arched rear niche and a long woven runner draw the eye to the till.
        d.rectangle((119, 13, 281, 65), accent, EDGE)
        d.rounded_rectangle((166, 15, 237, 84), radius=26, fill=rim, outline=dark)
        d.rounded_rectangle((169, 18, 234, 84), radius=23, fill="#76584e", outline=dark)
        d.rectangle((166, 51, 237, 64), "#8b6959")
        for rail in (42, 57):
            d.rectangle((175, rail, 228, rail + 2), rim, dark)
        d.rectangle((116, 63, 284, 68), rim, dark)
        d.rectangle((181, 132, 214, 211), accent, dark)
        d.rectangle((184, 135, 211, 208), outline=rim)
        for y in range(144, 199, 13):
            d.polygon([(197, y - 3), (200, y), (197, y + 3), (194, y)], fill=rim)
    elif key == "beach":
        for x in (56, 264):
            d.rectangle((x, 39, x + 74, 74), rim, EDGE)
            d.rectangle((x + 3, 42, x + 71, 71), "#9bb6ba", dark)
            for y in range(41, 57, 4):
                d.rectangle((x + 1, y, x + 73, y + 2), rim, "#aa9b83")
            d.line((x + 37, 56, x + 37, 71), rim, 2)
            d.line((x + 2, 72, x + 72, 72), dark)
        d.rectangle((259, 36, 344, 50), accent, EDGE)
        brand(d, 267, 41, PAPER)
        d.ellipse((239, 60, 255, 76), rim, dark)
        d.ellipse((243, 64, 251, 72), light, dark)
        for x, y in ((241, 62), (252, 62), (241, 73), (252, 73)):
            d.rectangle((x, y, x + 2, y + 2), accent)
    image.save(HERE / key / "room.png")
    return walls


def build(key):
    cfg = BRANCHES[key]
    (HERE / key / "art").mkdir(parents=True, exist_ok=True)
    (HERE / key / "art/.gdignore").touch()
    storefront(key, cfg)
    walls = room(key, cfg)
    # Reuse fully dressed fixtures and the shared counter HUD, with their socket children.
    template = (RIDGE / "interior/RidgeArmsInterior.tscn").read_text()
    head, *nodes = template.split("\n[node ")
    head = head.replace("ridge_arms/interior/room.png", f"ridge_arms/branches/{key}/room.png")
    head = head.replace("ridge_arms/interior/fitting_shadows.png", f"ridge_arms/branches/{key}/fitting_shadows.png")
    positions = dict(cfg["positions"])
    x = cfg["exit_x"]
    bottom = max(p[1] for p in cfg["outline"])
    positions["Player"] = (x, bottom - 25)
    cx, cy = positions["Checkout"]
    sx, sy = positions["SideShelf"]
    customer_x, customer_y = cfg.get("customer", (cx + 12, cy + 20))
    exit_y = bottom + 1
    output = []
    for node in nodes:
        name = re.match(r'name="([^"]+)"', node)[1]
        parent = re.search(r' parent="([^"]+)"', node.splitlines()[0])
        if not parent:
            node = node.split("ceiling_lamps")[0].replace("RidgeArmsInterior", key.title() + "Interior")
            node += f"""ceiling_lamps = PackedVector2Array({cx},{cy - 32},{sx},{sy},{x},{bottom - 35})
customer_spot = Vector2({customer_x},{customer_y})
exit_point = Vector2({x},{exit_y})
counter_area = Rect2({cx - 23},{cy},47,28)
shelf_area = Rect2({sx - 26},{sy},52,29)
"""
        elif parent[1] == "Room/Walls":
            continue
        elif parent[1] == "Room" and name not in ("Walls", "Shell", "FittingShadows"):
            if name not in positions:
                continue
            node = re.sub(
                r"^position = .*$", f"position = Vector2{positions[name]}", node, count=1, flags=re.MULTILINE
            )
        elif parent[1].startswith("Room/") and parent[1].split("/")[1] not in positions:
            continue
        output.append("[node " + node.strip())
    for idx, (fixture, fx, fy) in enumerate(cfg.get("extras", [])):
        rid = fixture.split("/")[-1]
        resource = f'[ext_resource type="PackedScene" path="res://buildings/shop_fittings/{fixture}.tscn" id="{rid}"]'
        if resource not in head:
            head = head.replace("[sub_resource", resource + "\n\n[sub_resource", 1)
        output.append(
            f'[node name="{rid}{idx}" parent="Room" instance=ExtResource("{rid}")]\nposition = Vector2({fx},{fy})'
        )
    if key == "central":
        for row, y in enumerate((35, 50), 1):
            for col, x in enumerate((178, 202), 1):
                u = 0 if col == 1 else 24
                output.append(
                    f'[node name="NicheBox{row}_{col}" type="Sprite2D" parent="Room/Shell"]\n'
                    f'position = Vector2({x}, {y})\ncentered = false\ntexture = ExtResource("stock")\n'
                    f'region_enabled = true\nregion_rect = Rect2({u}, 51, 20, 7)'
                )
    for i, wall in enumerate(walls):
        output.append(
            f'[node name="Wall{i + 1}" type="CollisionPolygon2D" parent="Room/Walls"]\npolygon = PackedVector2Array('
            + ", ".join(map(str, wall))
            + ")"
        )
    content = "\n\n".join(output)
    # Retain only the fixture resources that this particular floor plan uses.
    used = set(re.findall(r'ExtResource\("([^"]+)"\)', content))
    shapes = set(re.findall(r'SubResource\("([^"]+)"\)', content))
    head = re.sub(
        r'\[sub_resource [^\]]+id="([^"]+)"\][^\[]*',
        lambda match: match[0] if match[1] in shapes else "",
        head,
    )
    head = "\n".join(
        line
        for line in head.splitlines()
        if not line.startswith("[ext_resource") or re.search(r'id="([^"]+)"', line)[1] in used
    )
    (HERE / key / (key.title() + "Interior.tscn")).write_text(head.strip() + "\n\n" + content + "\n")


if __name__ == "__main__":
    for branch in sys.argv[1:] or BRANCHES:
        build(branch)
