"""Fit the featured stock to its actual cabinet. All coordinates are cabinet pixels.

The strip holds the stocked backing, its near-side fittings, and the empty backing.
The game inserts the untouched fine-pixel master between the first two layers.
"""
import re
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
STORES = {
    "TavenInterior": "taven", "MagpieInterior": "magpie_silver",
    "NacreInterior": "shell_gallery", "OrlaInterior": "orla_gold",
    "MorrowInterior": "morrow_trinkets",
}


def cabinet_for(shop, cabinet):
    room = HERE.parents[1] / STORES[shop] / "interior"
    sheet = Image.open(room / (cabinet + ".png")).convert("RGBA")
    width = sheet.width // 3
    return sheet.crop((2 * width, 0, 3 * width, sheet.height))


def shadow(back, box):
    layer = Image.new("RGBA", back.size)
    ImageDraw.Draw(layer).ellipse(box, fill=(45, 29, 39, 77))
    back.alpha_composite(layer)


def fit(item, shop, cabinet, at):
    base = cabinet_for(shop, cabinet)
    d = ImageDraw.Draw(base)
    # Only mark solid parts on the near side. Glass has its own damage state.
    mask = Image.new("1", base.size)
    near = ImageDraw.Draw(mask)
    w, h = base.size
    def lip(y):
        near.rectangle((0, y, w - 1, h - 1), fill=1)

    def keeper(points, metal, highlight):
        d.line(points, metal, width=2)
        d.point(points[0], highlight)
        near.line(points, 1, width=2)

    foot_shadow = None
    flush = False
    if item == "evenstar":
        # Preserve the roll's original side straps. Its middle ticket would sit under the pendant.
        d.rounded_rectangle((20, 3, 46, 26), 3, "#59444d", "#785f56")
        d.line((23, 5, 43, 5), "#896e73")
        keeper([(33, 3), (33, 5)], "#947652", "#d7bb85")
        lip(27)
        flush = True
    elif item == "arkenstone":
        d.ellipse((12, 27, 42, 34), "#514345", "#684f42")
        d.ellipse((13, 25, 41, 32), "#636778", "#494651")
        d.arc((14, 25, 40, 31), 10, 165, "#8a8c92")
        keeper([(21, 30), (22, 31), (24, 32)], "#8b7658", "#c7b081")
        keeper([(34, 31), (32, 32)], "#857154", "#c7b081")
        lip(34)
        foot_shadow = (17, 28, 38, 32)
    elif item == "cullinan_brooch":
        d.rounded_rectangle((30, 12, 46, 35), 2, "#455366", "#454450")
        d.line((33, 13, 43, 13), "#708093")
        keeper([(38, 13), (38, 14)], "#918579", "#ccc4ae")
        lip(35)
        flush = True
    elif item == "dragonfly_hairpin":
        # A sloping pin tray occupies the axle sockets. Preserve the surrounding brass hood.
        tray = [(6,26),(11,10),(15,7),(76,7),(80,10),(85,26),(82,29),(9,29)]
        d.polygon(tray, "#a87948", "#6f503d")
        d.polygon([(9,25),(14,10),(76,10),(82,25),(80,27),(11,27)], "#703e47", "#513a3c")
        d.line([(12,24),(16,12),(74,12)], "#976065")
        # The needle slips diagonally under this stitched loop.
        keeper([(36,21),(36,22),(38,24)], "#ad8654", "#ecd3a0")
        lip(28)
        flush = True
    elif item == "golden_cup":
        d.ellipse((20, 37, 56, 45), "#6c433e", "#795744")
        d.ellipse((20, 35, 56, 43), "#a76b60", "#684044")
        d.arc((21, 35, 55, 42), 12, 162, "#cb9076")
        lip(45)
        foot_shadow = (27, 38, 49, 43)
    elif item == "hutton_jadeite":
        keeper([(26,18),(26,20)], "#976c47", "#e2b77b")
        keeper([(50,18),(50,20)], "#976c47", "#e2b77b")
        lip(45)
        flush = True
    elif item == "sunrise_ruby":
        d.line([(49,26),(54,27),(60,27),(64,25)], "#5d3a3d", 2)
        d.line([(52,27),(59,27),(62,26)], "#a96562")
        near.line([(52,27),(59,27),(62,26)], 1)
        lip(34)
        flush = True
    elif item == "pink_star":
        d.rounded_rectangle((42, 14, 65, 27), 4, "#775167", "#604859")
        d.line([(47,23),(52,25),(60,25),(63,22)], "#513c4d", 2)
        d.line([(51,25),(60,25),(62,24)], "#a57885")
        near.line([(51,25),(60,25),(62,24)], 1)
        lip(30)
        flush = True
    elif item == "apollo_artemis":
        for x, top, bottom in [(25,8,32),(53,4,28)]:
            d.polygon([(x-7,top+2),(x-5,top),(x+5,top),(x+7,top+2),
                       (x+9,bottom-2),(x+7,bottom),(x-8,bottom),(x-9,bottom-2)],
                      "#764f66", "#614c58")
            d.line((x-6,bottom-1,x+6,bottom-1), "#986e7c")
        lip(35)
        flush = True
    elif shop == "NacreInterior" and cabinet == "case2":
        # The bust shoulders occlude the unseen return of each necklace.
        lip(50)
        flush = True
    elif shop == "NacreInterior" and cabinet == "case3":
        # The brooches pin to small velvet easels inset in the scallop's original pad.
        if item in ("bird_on_a_rock", "windsor_panther"):
            d.polygon([(33,51),(36,39),(39,35),(51,35),(55,39),(58,51),
                       (55,54),(36,54)], "#795368", "#624855")
            d.line([(35,49),(38,39),(40,37),(50,37)], "#936d7a")
            for x in (39,53):
                keeper([(x,53),(x,52)], "#aa8e69", "#d5bb8a")
        else:
            d.arc((28,44,63,56), 23, 155, "#a07481", 2)
        lip(60)
        foot_shadow = {
            "bird_on_a_rock": (36, 51, 57, 55), "windsor_panther": (34, 50, 57, 55),
            "marie_louise": (29, 52, 63, 56),
        }[item]
    elif item == "zip_necklace":
        for x in (17,47):
            d.line((x,14,x,17), "#70583d", 2)
            keeper([(x,16),(x,17)], "#ab8550", "#d8b778")
        lip(43)
        flush = True
    elif cabinet == "case8" and shop == "TavenInterior":
        if item == "serpenti_watch":
            d.rounded_rectangle((16,19,32,36), 5, "#694554", "#533c45")
            d.arc((17,18,31,26), 190, 332, "#916371")
        lip(41)
        foot_shadow = (12, 33, 36, 38)
    elif item == "five_gem_crown":
        lip(34)
        foot_shadow = (19, 28, 49, 33)
    elif item == "coronation_egg":
        lip(34)
        foot_shadow = (15, 29, 42, 33)
    elif item == "chaos_emeralds":
        lip(23)  # The individual sockets are already painted in emerald_tray.
        foot_shadow = (22, 17, 64, 21)
    else:
        raise ValueError(f"No cabinet fitting for {item}")

    facing = Image.new("RGBA", base.size)
    facing.paste(base, mask=mask)
    stocked = base.copy()
    if foot_shadow:
        shadow(stocked, foot_shadow)
    if flush:
        # One cabinet pixel down/right on the backing. Bake once, leaving the jewel at full density.
        silhouette = Image.open(HERE / (item+".png")).convert("RGBA").getchannel("A")
        small = (round(silhouette.width/3), round(silhouette.height/3))
        alpha = silhouette.resize(small, Image.Resampling.BOX).point(lambda a: a*85//255)
        shade = Image.new("RGBA", small, (46,33,45))
        shade.putalpha(alpha)
        x = round((w+1)//2 + at[0] - small[0]/2)
        y = round(h-2 + at[1] - small[1]/2)
        stocked.alpha_composite(shade, (x+1,y+1))
    if shop == "NacreInterior" and cabinet == "case2":
        # Continue the cropped rear chain up to the silhouette of each sloping shoulder.
        # Only the stocked backing carries these returns.
        draw = ImageDraw.Draw(stocked)
        start_x, start_y, end_x, end_y = {
            "ocean_heart": (27, 12, 27, 14), "hope_diamond": (27, 12, 28, 13),
            "la_peregrina": (26, 13, 25, 16), "taylor_emeralds": (23, 15, 22, 17),
            "toussaint": (22, 15, 21, 18),
        }[item]
        for side in (-1, 1):
            start = (39 + side*(39-start_x), start_y)
            end = (39 + side*(39-end_x), end_y)
            draw.line([start, end], "#aa91a0" if item == "taylor_emeralds" else "#aca1aa")
    sheet = Image.new("RGBA", (w * 3, h))
    for i, frame in enumerate((stocked, facing, base)):
        sheet.paste(frame, (i*w, 0))
    sheet.save(HERE / "mounts" / (item+".png"))


if __name__ == "__main__":
    catalog = (HERE.parent / "treasures.gd").read_text()
    entries = re.findall(r'^\s*"(\w+)": \{[^\n]*?"shop": "(\w+)", "case": &"(case\d+)", "at": Vector2\((-?\d+), (-?\d+)\)', catalog, re.M)
    assert entries and len(entries) == catalog.count('"case":'), "Unsupported treasure placement"
    for key, shop, cabinet, x, y in entries:
        fit(key, shop, cabinet, (int(x), int(y)))
