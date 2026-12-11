"""Native pixels for Citrus Market counter stock. Rebuild the atlas and placeable scenes."""
from pathlib import Path

from PIL import Image, ImageDraw

from draw_citrus_trays import save_trays

OUT = Path(__file__).resolve().parent / "fittings"


def canvas(width, height):
    image = Image.new("RGBA", (width, height))
    return image, ImageDraw.Draw(image)


def juice_press():
    image, d = canvas(29, 34)
    rim, dark, sage, light = "#827662", "#455c52", "#789684", "#b1c2a6"
    # Two feet and the enamel plinth carry the left-hand upright.
    d.rounded_rectangle((1,27,24,33), 2, fill=sage, outline=dark)
    d.rectangle((5,32,20,33), fill=(0,0,0,0))
    d.rounded_rectangle((2,25,24,30), 2, fill="#dfd1ae", outline=rim)
    d.line((4,26,21,26), "#f2e2be")
    d.rectangle((4,9,8,27), fill=sage, outline=dark)
    d.line((5,12,5,25), light)
    d.line((6,26,8,26), "#5a7869")
    # Lever pivots on the rear upright; daylight under its raised handle.
    d.rounded_rectangle((3,6,9,12), 2, fill=sage, outline=dark)
    d.polygon([(5,9),(6,7),(22,1),(24,4),(9,11),(6,11)], "#d0bc99", rim)
    d.line((9,7,21,2), "#ebd9b7")
    d.rounded_rectangle((21,0,28,4), 1, fill="#b68860", outline="#795b48")
    d.line((23,1,26,1), "#d7af7d")
    d.point((7,9), dark)
    d.rectangle((14,7,16,11), fill=sage, outline=dark)
    d.polygon([(10,13),(12,10),(17,10),(20,13),(20,15),(10,15)],
              "#d7c9aa", rim)
    d.line((11,14,19,14), "#8ba28f")
    # Fixed lower cone, catcher and lip.
    d.polygon([(10,20),(14,16),(16,16),(19,20)], "#d5c29b", rim)
    d.line((14,18,15,17), "#f1dcb1")
    d.polygon([(8,19),(22,19),(20,22),(17,23),(16,25),(15,23),(11,23)],
              "#adae99", "#67766e")
    d.line((10,20,20,20), "#e1dec8")
    return image


def juice_cup():
    image, d = canvas(20,15)
    d.rounded_rectangle((12,3,19,10),3,outline="#6d8176",width=2)
    d.line((16,4,17,4),"#c1cfc0")
    d.rounded_rectangle((0,2,14,14),3,fill="#c9d4c2",outline="#73877e")
    d.rounded_rectangle((2,6,12,12),2,fill="#dda14e")
    d.line((4,11,10,11), "#edb55e")
    d.ellipse((0,0,14,5),fill="#a2b4a7",outline="#73877e")
    d.line((2,2,8,1), "#e7e7ce")
    d.line((2,5,2,9), "#e9dfb8")
    return image


def oranges(upright):
    image, d = canvas(19,23) if upright else canvas(30,16)
    skin, twine, edge = "#dd994f", "#ab7756", "#885e49"
    if upright:
        contour = [(7,5),(11,5),(13,9),(16,12),(18,17),(17,20),(14,22),
                   (4,22),(1,20),(0,17),(2,12),(5,9)]
        fruits = [(9,11),(5,16),(12,16),(7,20)]
    else:
        contour = [(1,6),(4,3),(9,2),(16,2),(20,3),(24,6),(25,10),
                   (22,13),(17,15),(6,15),(2,13),(0,10)]
        fruits = [(6,7),(13,6),(20,8),(8,12),(16,12)]
    d.polygon(contour, "#bb794b", edge)
    for x,y in fruits:
        d.ellipse((x-3,y-3,x+3,y+2), fill=skin)
        d.line((x-2,y-1,x-1,y-2), "#edb971")
    # Mesh only crosses the fruit-filled part of the sack.
    mesh, ink = canvas(*image.size)
    w,h = image.size
    for x in range(-h,w+h,9):
        ink.line((x,0,x+h,h), fill=twine)
        ink.line((x,0,x-h,h), fill=twine)
    image.paste(mesh, mask=Image.composite(mesh.getchannel("A"), Image.new("L",image.size), image.getchannel("A")))
    d.line(contour+[contour[0]], edge)
    if upright:
        d.polygon([(7,5),(4,1),(7,0),(9,2),(12,0),(13,1),(10,5)], "#b17c61", edge)
        d.line((7,5,11,5), "#e6ca94")
        d.polygon([(12,5),(16,7),(14,11),(11,9)], "#e6cf9e", "#977c57")
    else:
        d.polygon([(23,7),(27,3),(29,4),(28,7),(25,9)], "#b17c61", edge)
        d.line((23,7,25,10), "#e5c792")
        d.polygon([(25,9),(28,9),(29,13),(26,14)], "#e8d1a5", "#977c57")
    return image


def deli_pan():
    image, d = canvas(19, 12)
    edge = "#626f6a"
    d.rounded_rectangle((0,2,18,11), 2, fill="#94a099", outline=edge)
    d.rounded_rectangle((0,1,18,9), 2, fill="#d8d7c2", outline=edge)
    d.rounded_rectangle((2,3,16,8), 1, fill="#a0ada4", outline="#84958a")
    d.line((2,2,15,2), "#ebead6")
    return image


def deli_serving(potato):
    image, d = canvas(29,15)
    if potato:
        for x,y in [(8,0),(17,1),(3,4),(12,5),(20,6),(7,8)]:
            d.polygon([(x,y+3),(x+3,y),(x+6,y),(x+8,y+3),(x+7,y+6),
                       (x+2,y+6),(x,y+5)], fill="#dbc492",outline="#ad936d")
            d.line((x+2,y+2,x+5,y+1),"#f3dbac")
            d.point((x+4,y+4),"#869266")
    else:
        for x,y,skin,flesh in [(1,4,"#798954","#bac480"),(8,1,"#ac6e49","#dea056"),
                               (16,2,"#7d8b54","#c6c889"),(4,8,"#aa704c","#e4a761"),
                               (13,7,"#798951","#b5c57c"),(20,8,"#a96748","#e3a462")]:
            d.polygon([(x,y+3),(x+3,y),(x+6,y),(x+7,y+2),(x+4,y+5),
                       (x+1,y+5)],fill=flesh,outline=skin)
            d.line((x+3,y+1,x+4,y+2),skin)
    return image


def serving_tongs():
    image, d = canvas(15,12)
    edge, steel, light = "#647168","#a7b1a3","#dfe2cc"
    d.line([(1,8),(4,6),(11,1),(13,1),(14,3),(6,9),(5,11)],edge,width=2)
    d.line((2,8,12,1),steel)
    d.line((6,9,13,3),light)
    d.ellipse((0,6,4,9),fill=steel,outline=edge)
    d.ellipse((3,9,7,11),fill=light,outline=edge)
    return image


def label_scale():
    image, d = canvas(28, 16)
    outline = "#6d7269"
    d.rounded_rectangle((0,7,27,14), 2, fill="#c1bbac", outline=outline)
    d.line((2,14,25,14), "#8b8c7e")
    d.rounded_rectangle((1,4,17,10),2,fill="#9ca8a2", outline="#62756e")
    d.polygon([(2,8),(3,5),(15,5),(16,8)],fill="#c9d1c5")
    d.line((4,5,14,5), "#e7e6d7")
    d.line((5,7,7,5), "#e5e4d4")
    d.rectangle((21,4,23,7),fill="#929587",outline=outline)
    d.rounded_rectangle((17,0,27,5),1,fill="#d2cabb",outline=outline)
    d.rectangle((19,1,25,3),fill="#4c665d")
    d.line((22,2,24,2), "#afc494")
    d.line((3,12,12,12), "#698376")
    d.point((15,11), "#867a67")
    d.point((17,11), "#a77d61")
    d.rectangle((20,10,26,12),fill="#716e63")
    d.polygon([(21,11),(25,11),(25,14),(24,15),(20,15),(21,13)],fill="#ede1c9",outline="#a99e87")
    d.line((22,12,24,12), "#f6ead4")
    return image


def takeout_box():
    image, d = canvas(23,12)
    # The clear skirt transmits the color of the food and countertop.
    d.rounded_rectangle((1,4,21,11),2,fill=(178,191,176,114),outline="#819185")
    d.rounded_rectangle((3,6,19,9),1,fill="#c4a579")
    d.line((4,9,15,9), "#d8bf90")
    d.rounded_rectangle((0,0,22,8),2,fill=(214,223,201,148),outline="#73847b")
    d.rounded_rectangle((2,1,20,7),1,fill="#c9bc9e")
    d.polygon([(3,5),(5,2),(9,2),(11,4),(8,6),(3,6)],fill="#c98c53")
    d.line((5,4,8,2), "#e6bc7d")
    d.line((8,5,10,3), "#e9bd7e")
    d.ellipse((12,1,18,4), fill="#91a16d")
    d.line((14,2,16,2), "#adbb7e")
    d.ellipse((12,5,18,7), fill="#d9ad64")
    d.line((2,2,3,1,9,1), "#f1ecda")
    d.line((2,7,17,7), "#dfdfcb")
    d.rectangle((9,7,12,9),fill="#b5beb2",outline="#859289")
    d.polygon([(18,4),(21,3),(21,8),(19,10),(17,10),(17,6)],
              fill="#c58366",outline="#946e5c")
    d.line((18,6,20,4), "#e1a282")

    return image


def save_fittings():
    # One shared texture and bottom-centre anchors for placement on existing fixtures.
    rows = [
        [("JuicePress", juice_press()), ("OrangeNetFlat", oranges(False)),
         ("OrangeNetTied", oranges(True)), ("LabelScale", label_scale())],
        [("PanBody", deli_pan()), ("MixedVegetables", deli_serving(False)),
         ("PotatoSalad", deli_serving(True)), ("ServingTongs", serving_tongs())],
        [("LunchBox", takeout_box()), ("JuiceCup", juice_cup())],
    ]
    row_heights = [max(sprite.height for _,sprite in row)+2 for row in rows]
    width = max(sum(sprite.width+2 for _,sprite in row) for row in rows)
    atlas = Image.new("RGBA", (width, sum(row_heights)))
    y = 1
    OUT.mkdir(exist_ok=True)
    regions = {}
    for row,height in zip(rows,row_heights):
        x = 1
        for name,sprite in row:
            atlas.paste(sprite, (x,y))
            w,h = sprite.size
            regions[name] = (x,y,w,h)
            x += w+2
        y += height
    atlas.save(OUT / "market_goods.png")
    # Positions are bottom-centre anchors in the parent fixture's local space.
    displays = {
        "JuicePress": ("JuicePress", [("JuiceCup", 3, -3, 0.5)]),
        "PanEmpty": ("PanBody", [("ServingTongs", 6, -3, 0.5)]),
        "PanVegetables": ("PanBody", [("MixedVegetables", 0, -3, 0.5), ("ServingTongs", 6, -3, 0.5)]),
        "PanPotato": ("PanBody", [("PotatoSalad", 0, -3, 0.5), ("ServingTongs", 6, -3, 0.5)]),
        "LunchBoxStack": ("LunchBox", [("LunchBox", 1, -6, 1)]),
    }
    for name in ("OrangeNetFlat","OrangeNetTied","LabelScale","LunchBox"):
        displays[name] = (name, [])
    for name,(base,contents) in displays.items():
        scene = ['[gd_scene format=3]', '',
                 '[ext_resource type="Texture2D" path="res://buildings/citrus_market/interior/fittings/market_goods.png" id="atlas"]']
        def add_sprite(node, key, parent="", placement=()):
            x,y,w,h = regions[key]
            scene.extend(["", f'[node name="{node}" type="Sprite2D"{parent}]'])
            if placement:
                dx,dy,scale = placement
                scene.extend([f'position = Vector2({dx}, {dy})', f'scale = Vector2({scale}, {scale})'])
            scene.extend(['texture_filter = 1', 'texture = ExtResource("atlas")', 'centered = false',
                          f'offset = Vector2({-(w//2)}, {1-h})', 'region_enabled = true',
                          f'region_rect = Rect2({x}, {y}, {w}, {h})'])
        add_sprite(name,base)
        for part,dx,dy,scale in contents:
            add_sprite(part,part,' parent="."', (dx,dy,scale))
        (OUT / (name+".tscn")).write_text("\n".join(scene)+"\n")
    save_trays(OUT)


if __name__ == "__main__":
    save_fittings()
