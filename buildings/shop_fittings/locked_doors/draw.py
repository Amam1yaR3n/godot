"""Native shop door artwork. Coordinates are in Godot room pixels, origin at the lintel."""

from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


# Omit these single native scanlines from long rails and flat panels to fit each
# tenant's actual skirting-to-cornice span. The locks, sills and lintels stay intact.
RAIL_ROWS = {
    "bay_pantry": (11, 15, 23, 38, 42),
    "citrus_market": (12, 22, 36, 41),
    "corner_mart": (12, 16, 36, 43),
    "cuban_bakery": (10, 12, 14, 17, 20, 22, 35, 37, 40, 43),
    "diner": (10, 13, 16, 19, 22, 37, 40, 43),
    "fresh_supermarket": (10, 12, 14, 16, 18, 20, 25, 27, 38, 39, 44, 46),
    "magpie_silver": (4, 22, 24, 35, 38, 43, 46),
    "morrow_trinkets": (12, 22, 34, 37, 41),
    "orla_gold": (4, 8, 22, 34, 35, 37, 38, 40, 41, 43, 45),
    "produce_market": (11, 15, 36, 42),
    "red_roost": (10, 14, 17, 21, 39, 44),
    "shell_gallery": (4, 9, 23, 36, 37, 41, 44, 46),
    "taven": (8, 15, 24, 25, 34, 35, 38, 40, 42, 44),
}


class Door:
    def __init__(self, width, height, colors):
        self.width, self.height = width, height
        self.image = Image.new("RGBA", (width, height))
        self.draw = ImageDraw.Draw(self.image)
        self.ink, self.dark, self.body, self.light, self.trim = colors.split()

    def panel(self, box, face=None):
        x, y, r, b = box
        self.draw.rectangle(box, fill=self.dark)
        self.draw.rectangle((x + 1, y + 1, r - 1, b - 1), fill=face or self.body)
        self.draw.line((x + 1, b, r, b), self.light)
        self.draw.line((r, y + 1, r, b), self.light)

    def casing(self):
        w, h = self.width, self.height
        p = self.draw
        p.rectangle((1, 1, w - 2, h - 2), self.body, self.ink)
        p.rectangle((3, 3, w - 4, h - 3), self.dark, self.ink)
        p.rectangle((5, 5, w - 6, h - 4), self.body)
        p.line((2, 3, 2, h - 3), self.light)
        p.line((1, 1, w - 2, 1), self.light)
        p.line((4, h - 2, w - 5, h - 2), self.trim)
        p.line((1, h - 1, w - 2, h - 1), self.ink)

    def mortise(self, x, y, metal, gleam, left=False):
        p = self.draw
        p.rectangle((x, y, x + 3, y + 7), self.dark, self.ink)
        p.line((x + 1, y + 1, x + 2, y + 1), gleam)
        p.line((x + 1, y + 2, x + 1, y + 6), metal)
        end = x + 6 if left else x - 3
        p.line((x + 1, y + 4, end, y + 4), self.ink)
        p.line((x + 1, y + 3, end, y + 3), gleam)
        p.point((x + 2, y + 6), self.ink)

    def save(self, tenant):
        omit = RAIL_ROWS.get(tenant, ())
        fitted = Image.new("RGBA", (self.width, self.height - len(omit)))
        row = 0
        for y in range(self.height):
            if y not in omit:
                fitted.paste(self.image.crop((0, y, self.width, y + 1)), (0, row))
                row += 1
        fitted.save(HERE / (tenant + ".png"))


def taven():
    d = Door(29, 53, "#44362f #694832 #956648 #b38a61 #bf985d")
    d.casing()
    p = d.draw
    p.polygon(
        [(0, 4), (0, 2), (3, 2), (4, 0), (24, 0), (25, 2), (28, 2), (28, 4)],
        fill=d.body,
        outline=d.ink,
    )
    p.line((4, 1, 24, 1), d.light)
    p.line((2, 4, 26, 4), d.dark)
    shoulder = [
        (6, 32),
        (6, 15),
        (8, 12),
        (10, 10),
        (13, 9),
        (16, 9),
        (19, 10),
        (22, 14),
        (22, 32),
    ]
    p.polygon(shoulder, fill="#81583f", outline=d.dark)
    p.line([(7, 30), (7, 15), (10, 12), (13, 10), (16, 10)], d.light)
    p.ellipse((11, 17, 17, 23), fill=d.dark, outline=d.ink)
    p.ellipse((12, 18, 16, 22), fill="#af864b", outline="#d4ad68")
    p.point((13, 19), "#edca83")
    d.panel((7, 36, 21, 46), "#81583f")
    for x in (2, 25):
        p.line((x, 7, x + 1, 7), d.trim)
        p.rectangle((x - 1, 48, x + 1, 51), fill=d.body, outline=d.dark)
    d.mortise(20, 26, "#c39856", "#ebcd88")
    d.save("taven")


def morrow_trinkets():
    d = Door(29, 49, "#49453a #596556 #798878 #9ca28a #ae8e62")
    d.casing()
    p = d.draw
    p.rectangle((1, 1, 27, 3), "#aa865d", outline="#69533e")
    for x in (1, 26):
        p.line((x, 4, x, 46), "#b38e62")
    for x in (5, 10, 15, 20):
        p.rectangle((x, 7, x + 3, 16), "#899b92", outline=d.dark)
        p.line((x + 1, 13, x + 2, 12), "#c9c4ab")
    for x in (6, 12, 18):
        d.panel((x, 20, x + 4, 44), "#708170")
    p.line((6, 43, 6, 44), "#aa906e")
    d.mortise(21, 24, "#b48b57", "#d5b277")
    d.save("morrow_trinkets")


def magpie_silver():
    d = Door(29, 51, "#49443e #685642 #a27b54 #b79269 #92968c")
    p = d.draw
    p.rectangle((0, 1, 28, 50), "#636e6b", outline="#494d48")
    p.line((1, 2, 26, 2), "#999e90")
    p.rectangle((3, 3, 25, 49), d.body, outline=d.dark)
    for y in (11, 18, 26, 34, 41, 47):
        p.line((4, y, 24, y), d.dark)
        p.line((5, y + 1, 23, y + 1), d.light)
    p.rectangle((5, 6, 15, 20), "#81857a", outline=d.ink)
    p.rectangle((7, 8, 13, 18), "#c0b79b", outline=d.dark)
    for y in (11, 15):
        p.line((5, y, 15, y), d.ink)
        p.line((6, y, 14, y), "#797e74")
    for x, y in ((23, 5), (4, 39), (21, 46)):
        p.line((x - 1, y, x, y), d.light)
    d.mortise(21, 25, "#9d9b86", "#d3c7a9")
    d.save("magpie_silver")


def orla_gold():
    d = Door(29, 51, "#59463e #714641 #925751 #b67c65 #caab6f")
    d.casing()
    p = d.draw
    p.rectangle((1, 1, 27, 3), "#d6bd94", outline="#92765d")
    p.line((2, 4, 2, 48), "#d7c3a0")
    p.line((26, 4, 26, 48), "#c5a782")
    p.rectangle((6, 6, 22, 21), outline=d.trim)
    p.line((7, 18, 21, 18), d.trim)
    p.pieslice((11, 15, 17, 21), 180, 360, fill=d.trim)
    for x, y, a, b in [
        (14, 9, 14, 14),
        (9, 10, 12, 14),
        (19, 10, 16, 14),
        (8, 14, 10, 15),
        (20, 14, 18, 15),
    ]:
        p.line((x, y, a, b), d.trim)
    d.panel((6, 24, 22, 46), "#884f4c")
    p.line((7, 25, 20, 25), "#b59465")
    d.mortise(21, 25, "#bf9559", "#e5c781")
    d.save("orla_gold")


def shell_gallery():
    d = Door(29, 52, "#52605b #6d8982 #99afa3 #c4ceba #c5bba5")
    d.casing()
    p = d.draw
    for x in (1, 26):
        p.line((x, 3, x, 50), "#ddcdb1")
    p.rectangle((0, 1, 28, 3), fill="#e4d5bc", outline="#9b8b77")
    profile = [
        (6, 16),
        (6, 13),
        (8, 12),
        (8, 10),
        (10, 10),
        (11, 8),
        (13, 8),
        (14, 7),
        (16, 8),
        (18, 8),
        (19, 10),
        (21, 10),
        (21, 12),
        (23, 13),
        (23, 16),
        (20, 17),
        (20, 19),
        (17, 20),
        (16, 22),
        (12, 22),
        (11, 20),
        (8, 19),
        (8, 17),
    ]
    p.polygon(profile, fill="#bbccc1", outline=d.dark)
    for start in [(9, 12), (14, 9), (20, 12)]:
        p.line([start, (14, 20)], "#ebe0c8")
    d.panel((6, 25, 22, 35), "#8da69c")
    d.panel((6, 39, 22, 47), "#8da69c")
    d.mortise(21, 26, "#c4b7a0", "#e6d7c0")
    d.save("shell_gallery")


if __name__ == "__main__":
    import argparse
    from shop_models import MODELS

    jewelers = {
        fn.__name__: fn
        for fn in (taven, magpie_silver, morrow_trinkets, orla_gold, shell_gallery)
    }
    shops = {fn.__name__: fn for fn in MODELS}
    parser = argparse.ArgumentParser(
        description="Redraw a shop's locked staff door at native size."
    )
    parser.add_argument("tenant", choices=sorted(shops.keys() | jewelers.keys()))
    tenant = parser.parse_args().tenant
    if tenant in jewelers:
        jewelers[tenant]()
    else:
        shops[tenant]().save(tenant)
