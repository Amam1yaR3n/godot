"""Placeable fruit and slats for the three trays in art/citrus_trays_concept.png."""
from pathlib import Path

from PIL import Image, ImageDraw


def tile(width, height):
    image = Image.new("RGBA", (width, height))
    return image, ImageDraw.Draw(image)


def draw_parts():
    back, d = tile(43, 19)
    edge, wood = "#866747", "#b88c60"
    d.polygon([(0,10),(3,3),(38,3),(42,9),(42,17),(0,17)], wood, edge)
    d.polygon([(2,10),(5,5),(37,5),(40,10),(39,15),(3,15)], "#927552", edge)
    d.line((4,4,37,4), "#dbb583")
    lip, d = tile(43, 7)
    d.polygon([(0,1),(2,0),(40,0),(42,1),(42,6),(0,6)], wood, edge)
    d.line((2,1,40,1), "#e3bd86")
    d.line((2,5,40,5), "#aa7c53")
    for x in (3,39):
        d.point((x,3), "#775d47")

    lemon, d = tile(12, 9)
    d.polygon([(0,5),(1,4),(2,4),(3,2),(6,0),(8,0),(9,1),(11,1),
               (11,3),(10,4),(9,6),(6,8),(3,8),(2,7),(0,7)], "#dda94f", "#967440")
    d.line([(2,5),(4,3),(6,2),(8,2)], "#f7da86")
    d.line([(5,7),(7,6),(9,4)], "#c79043")
    lime, d = tile(10, 9)
    d.polygon([(0,3),(2,1),(5,0),(7,0),(9,2),(9,6),(7,8),(3,8),(0,6)],
              "#90a34e", "#576e43")
    d.line([(1,4),(3,2),(5,2)], "#bfcb79")
    d.line([(3,7),(6,7),(8,5)], "#748c4c")
    whole, d = tile(13, 12)
    d.ellipse((0,0,12,11), "#dd9761", "#956444")
    d.arc((2,1,10,9), 185, 270, "#f4c58a")
    d.arc((1,1,11,10), 8, 105, "#c58356")
    d.point((8,2), "#a77e48")
    half, d = tile(14, 13)
    d.ellipse((0,0,13,12), "#eab278", "#a76f4d")
    d.ellipse((1,0,12,10), "#f8d4a3", "#c18b66")
    d.ellipse((2,1,11,9), "#d77c69")
    for tip in ((5,1),(10,2),(11,7),(6,9),(2,7),(2,3)):
        d.line(((7,5),tip), "#f5bc91")
    d.point((7,5), "#f8d8ac")
    return {"Tray":back, "Lip":lip, "Lemon":lemon, "Lime":lime,
            "Whole":whole, "Half":half}


def save_trays(folder: Path):
    parts = draw_parts()
    atlas = Image.new("RGBA", (sum(im.width+1 for im in parts.values()), 19))
    regions = {}
    left = 0
    for name, im in parts.items():
        atlas.paste(im, (left,0))
        regions[name] = f"Rect2({left}, 0, {im.width}, {im.height})"
        left += im.width+1
    atlas.save(folder/"citrus.png")
    layouts = {
        "Lemons": [("Lemon",x,y) for x,y in [(3,1),(15,0),(27,1),(1,7),(13,6),(26,6)]],
        "Limes": [("Lime",x,y) for x,y in [(5,1),(16,0),(28,1),(1,7),(12,6),(22,7),(32,6)]],
        "Grapefruit": [("Whole",2,1),("Whole",14,0),("Whole",28,1),("Whole",6,6),("Half",22,4)],
    }
    for name, placements in layouts.items():
        nodes = ['[gd_scene format=3]', '',
                 '[ext_resource type="Texture2D" path="res://buildings/citrus_market/interior/fittings/citrus.png" id="atlas"]',
                 '', f'[node name="{name}" type="Sprite2D"]', 'texture_filter = 1',
                 'centered = false', 'offset = Vector2(-21, -18)', 'texture = ExtResource("atlas")',
                 'region_enabled = true', 'region_rect = '+regions["Tray"]]
        for i, (piece,x,y) in enumerate(placements+[("Lip",0,12)]):
            node_name = "FrontSlat" if piece == "Lip" else piece+str(i+1)
            nodes.extend(['',f'[node name="{node_name}" type="Sprite2D" parent="."]',
                          f'position = Vector2({x-21}, {y-18})','centered = false',
                          'texture = ExtResource("atlas")', 'region_enabled = true',
                          'region_rect = '+regions[piece]])
        (folder/(name+".tscn")).write_text("\n".join(nodes)+"\n")
