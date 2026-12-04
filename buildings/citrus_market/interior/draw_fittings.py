"""Native pixels for Citrus Market counter stock. Rebuild the atlas and placeable scenes."""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "fittings"


def canvas(width, height):
    image = Image.new("RGBA", (width, height))
    return image, ImageDraw.Draw(image)


def fruit_tray(kind):
    image, d = canvas(43, 19)
    wood, seam = "#bc976d", "#866b50"
    d.rectangle((0, 9, 42, 18), fill=wood, outline=seam)

    def lemon(x, y):
        shape = [(-6, 1), (-5, 0), (-4, -3), (0, -4), (3, -3),
                 (5, -4), (5, -1), (3, 2), (0, 4), (-4, 4), (-5, 3), (-6, 3)]
        d.polygon([(x+dx, y+dy) for dx,dy in shape], "#dcb65b", "#9e8244")
        d.line((x-3,y-1,x-1,y-3,x+1,y-3), "#f2d789")
        d.line((x-2,y+3,x+1,y+2), "#c5a04e")

    def lime(x, y):
        d.ellipse((x-4,y-4,x+4,y+3), "#8ca054", "#5b7049")
        d.line((x-2,y-2,x,y-3,x+1,y-3), "#b8c581")
        d.line((x+1,y+2,x+3,y), "#75884b")

    if kind == "Lemons":
        for x,y in [(8,6),(20,5),(32,6),(6,11),(17,10),(28,11),(36,10)]:
            lemon(x,y)
    elif kind == "Limes":
        for x,y in [(7,7),(15,5),(24,6),(33,5),(38,9),(5,11),(14,11),(22,11),(31,10)]:
            lime(x,y)
        d.polygon([(16,4),(13,4),(11,1),(14,1),(17,3)], "#60764c")
        d.line((12,2,15,3), "#92a16a")
    else:
        for x,y in [(8,8),(18,6),(33,8),(13,12)]:
            d.ellipse((x-6,y-5,x+6,y+5), "#dea468", "#ab7a50")
            d.line((x-4,y-1,x-3,y-3,x-1,y-3), "#f1c18b")
        d.ellipse((20,2,36,17), "#f3d49c", "#a77d58")
        d.ellipse((22,4,34,15), "#da856d")
        for tip in [(23,6),(29,4),(33,7),(32,13),(26,14),(22,10)]:
            d.line([(28,9),tip], "#f0b896")
        d.point((28,9), "#f9dec0")
    d.rectangle((0,13,42,18), fill=wood, outline=seam)
    d.line((1,14,41,14), "#dfbd8a")
    for x in (3,39):
        d.point((x,16), fill="#997756")
    return image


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
    # Fixed lower cone, catcher and lip. Mug handle remains open in the middle.
    d.polygon([(10,20),(14,16),(16,16),(19,20)], "#d5c29b", rim)
    d.line((14,18,15,17), "#f1dcb1")
    d.polygon([(8,19),(22,19),(20,22),(17,23),(16,25),(15,23),(11,23)],
              "#adae99", "#67766e")
    d.line((10,20,20,20), "#e1dec8")
    d.rounded_rectangle((19,25,22,28), 1, outline="#7c8d81")
    d.rounded_rectangle((12,24,19,29), 1, fill="#cfdbcb", outline="#73877e")
    d.rectangle((14,26,17,28), fill="#dba04f")
    d.line((13,25,16,25), "#edf0d7")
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


def deli_pan(filling):
    image, d = canvas(19, 12)
    edge = "#626f6a"
    d.rounded_rectangle((0,2,18,11), 2, fill="#94a099", outline=edge)
    d.rounded_rectangle((0,1,18,9), 2, fill="#d8d7c2", outline=edge)
    d.rounded_rectangle((2,3,16,8), 1, fill="#a0ada4", outline="#84958a")
    d.line((2,2,15,2), "#ebead6")
    if filling == "Vegetables":
        for x,y,lit,shade in [(4,5,"#dfad60","#a97745"),(9,4,"#8ca36b","#66794e"),
                              (13,5,"#d38458","#a26748"),(7,7,"#b98770","#906358"),
                              (10,7,"#d1ad5c","#98864e")]:
            d.ellipse((x-2,y-1,x+2,y+1), fill=lit)
            d.line((x,y+1,x+1,y), shade)
    elif filling == "Potato":
        for x,y in [(4,5),(8,4),(12,4),(6,7),(10,7),(14,6)]:
            d.rounded_rectangle((x-2,y-1,x+1,y+1),1, fill="#c6a670")
            d.line((x-1,y-1,x+1,y-1), "#efd6a2")
            d.point((x-1,y), "#e6c590")
        for spot in [(5,5),(10,6),(14,7)]:
            d.point(spot, "#88925e")
    # Both arms of the tongs meet on the far rim.
    d.line((14,7,17,3,18,3,17,5,14,8), "#67766c")
    d.line((14,6,17,3), "#dddccb")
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


def takeout_box(stacked):
    image, d = canvas(23,18 if stacked else 12)

    def layer(y):
        # The clear skirt transmits the color of the food and countertop.
        d.rounded_rectangle((1,y+4,21,y+11),2,fill=(178,191,176,114),outline="#819185")
        d.rounded_rectangle((3,y+6,19,y+9),1,fill="#c4a579")
        d.line((4,y+9,15,y+9), "#d8bf90")
        d.rounded_rectangle((0,y,22,y+8),2,fill=(214,223,201,148),outline="#73847b")
        d.rounded_rectangle((2,y+1,20,y+7),1,fill="#c9bc9e")
        d.polygon([(3,y+5),(5,y+2),(9,y+2),(11,y+4),(8,y+6),(3,y+6)],fill="#c98c53")
        d.line((5,y+4,8,y+2), "#e6bc7d")
        d.line((8,y+5,10,y+3), "#e9bd7e")
        d.ellipse((12,y+1,18,y+4), fill="#91a16d")
        d.line((14,y+2,16,y+2), "#adbb7e")
        d.ellipse((12,y+5,18,y+7), fill="#d9ad64")
        d.line((2,y+2,3,y+1,9,y+1), "#f1ecda")
        d.line((2,y+7,17,y+7), "#dfdfcb")
        d.rectangle((9,y+7,12,y+9),fill="#b5beb2",outline="#859289")
        d.polygon([(18,y+4),(21,y+3),(21,y+8),(19,y+10),(17,y+10),(17,y+6)],
                  fill="#c58366",outline="#946e5c")
        d.line((18,y+6,20,y+4), "#e1a282")

    if stacked:
        layer(6)
    layer(0)
    return image


def save_fittings():
    # One shared texture and bottom-centre anchors for placement on existing fixtures.
    rows = [
        [(name, fruit_tray(name)) for name in ("Lemons", "Limes", "Grapefruit")],
        [("JuicePress", juice_press()), ("OrangeNetFlat", oranges(False)),
         ("OrangeNetTied", oranges(True)), ("LabelScale", label_scale())],
        [("Pan"+state, deli_pan(state)) for state in ("Empty", "Vegetables", "Potato")]
        + [("LunchBox", takeout_box(False)), ("LunchBoxStack", takeout_box(True))]
    ]
    row_heights = [max(sprite.height for _,sprite in row)+2 for row in rows]
    width = max(sum(sprite.width+2 for _,sprite in row) for row in rows)
    atlas = Image.new("RGBA", (width, sum(row_heights)))
    y = 1
    OUT.mkdir(exist_ok=True)
    for row,height in zip(rows,row_heights):
        x = 1
        for name,sprite in row:
            atlas.paste(sprite, (x,y))
            w,h = sprite.size
            (OUT / (name+".tscn")).write_text(f'''[gd_scene format=3]

[ext_resource type="Texture2D" path="res://buildings/citrus_market/interior/fittings/market_goods.png" id="atlas"]

[node name="{name}" type="Sprite2D"]
texture_filter = 1
texture = ExtResource("atlas")
centered = false
offset = Vector2({-(w//2)}, {1-h})
region_enabled = true
region_rect = Rect2({x}, {y}, {w}, {h})
''')
            x += w+2
        y += height
    atlas.save(OUT / "market_goods.png")


if __name__ == "__main__":
    save_fittings()
