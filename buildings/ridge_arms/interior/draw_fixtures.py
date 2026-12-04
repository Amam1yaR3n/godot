"""Native-pixel shop displays. Shape references are in the adjacent art directory."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WOOD_EDGE, WOOD, LIGHT_WOOD = "#58483e", "#9c735a", "#c19a75"
BRASS, BRASS_LIGHT = "#b38b55", "#e5c58a"


def cabinet():
    image = Image.new("RGBA", (49, 70))
    d = ImageDraw.Draw(image)
    for x in (4, 37):
        d.rectangle((x, 65, x + 7, 69), fill="#705b4c", outline=WOOD_EDGE)
    d.rectangle((2, 6, 46, 65), fill=WOOD, outline=WOOD_EDGE)
    d.polygon([(0, 5), (3, 0), (45, 0), (48, 5), (48, 8), (0, 8)],
              fill="#b48c6c", outline=WOOD_EDGE)
    d.line((3, 4, 45, 4), fill="#d0ad85")
    d.line((1, 7, 47, 7), fill="#82624e")
    for left in (4, 25):
        d.rectangle((left, 9, left + 19, 50), fill="#ad8263", outline="#745744")
        d.rectangle((left + 2, 11, left + 17, 48), fill="#99a99b", outline="#696e61")
        d.line((left + 3, 12, left + 16, 12), fill="#87988a")
        d.line((left + 3, 32, left + 16, 32), fill="#778777")
        d.line((left + 3, 46, left + 16, 46), fill="#758475")
    # Upright sporting silhouettes behind the panes, softened by the tinted glass.
    for x, y in ((8, 16), (16, 18), (30, 16)):
        d.line([(x + 4, y), (x + 4, 26), (x + 3, 31)], fill="#495451", width=2)
        d.line((x + 4, y + 1, x + 4, 25), fill="#778380")
        d.polygon([(x + 2, 28), (x + 4, 28), (x + 4, 34), (x + 2, 36),
                   (x + 3, 43), (x + 1, 45), (x - 2, 45), (x - 1, 40),
                   (x + 1, 36)], fill="#987b60", outline="#635e50")
        d.line((x + 2, 29, x + 2, 32), fill="#b39978")
    for x in (3, 24, 45):
        d.line((x, 9, x, 50), fill="#735542")
    for x in (21, 26):
        d.line((x, 33, x, 39), fill=WOOD_EDGE, width=2)
        d.line((x, 33, x, 37), fill=BRASS_LIGHT)
    for x in (7, 29):
        d.line((x, 17, x + 4, 13), fill="#cbd5c7")
    d.rectangle((1, 51, 47, 54), fill=WOOD, outline=WOOD_EDGE)
    d.line((3, 52, 45, 52), fill=LIGHT_WOOD)
    d.rectangle((5, 55, 43, 63), fill="#a77e61", outline="#795c4c")
    for x in (12, 30):
        d.line([(x, 57), (x, 60), (x + 5, 60), (x + 5, 57)], fill="#795e43")
        d.line((x + 1, 59, x + 4, 59), fill=BRASS_LIGHT)
    d.rectangle((1, 64, 47, 67), fill=WOOD, outline=WOOD_EDGE)
    d.line((3, 65, 45, 65), fill=LIGHT_WOOD)
    return image


def vest(d, x, y, palette):
    edge, seam, cloth, panel, lit = palette
    def poly(points, color, outline=None):
        d.polygon([(x + u, y + v) for u, v in points], fill=color, outline=outline)
    # A little air separates the hanger from the neck opening.
    d.line([(x + 10, y - 2), (x + 10, y - 5), (x + 12, y - 6),
            (x + 12, y - 8), (x + 10, y - 8)], fill="#59615c")
    poly([(1, 3), (8, -2), (11, -3), (19, 2), (19, 4), (10, 0), (2, 5)],
         LIGHT_WOOD, "#8a7057")
    poly([(3, 1), (6, 0), (8, 5), (13, 5), (15, 0), (18, 1), (17, 6),
          (17, 9), (20, 12), (20, 22), (18, 24), (3, 24), (1, 22),
          (1, 12), (4, 9), (4, 6)], cloth, edge)
    poly([(4, 2), (6, 1), (8, 6), (5, 7)], lit, seam)
    poly([(15, 1), (17, 2), (16, 7), (13, 6)], lit, seam)
    for top, bottom in ((9, 15), (16, 22)):
        poly([(5, top), (16, top), (18, top + 2), (18, bottom - 1),
              (16, bottom), (4, bottom), (3, bottom - 1), (3, top + 2)], panel, seam)
        d.line((x + 6, y + top + 1, x + 14, y + top + 1), fill=lit)


def vest_stand():
    image = Image.new("RGBA", (49, 49))
    d = ImageDraw.Draw(image)
    for x in (3, 40):
        d.rectangle((x, 43, x + 5, 48), fill=WOOD, outline=WOOD_EDGE)
    d.polygon([(1, 40), (3, 37), (45, 37), (47, 40), (47, 45), (1, 45)],
              fill=WOOD, outline=WOOD_EDGE)
    d.line((3, 40, 45, 40), fill=LIGHT_WOOD)
    d.line((2, 42, 46, 42), fill="#82624e")
    for x in (4, 42):
        d.rectangle((x, 1, x + 2, 40), fill="#84908c", outline="#545f5d")
        d.line((x + 1, 6, x + 1, 37), fill="#a2aaa0")
        d.rectangle((x - 1, 38, x + 3, 40), fill="#747d75", outline="#55605b")
    d.rounded_rectangle((1, 3, 47, 6), 1, fill=LIGHT_WOOD, outline=WOOD_EDGE)
    vest(d, 22, 11, ("#6b6053","#9a896e","#b5a388","#c2af90","#d1c2a3"))
    vest(d, 6, 12, ("#424950","#555f66","#6b7882","#798892","#96a2a6"))
    return image


def trail_pack():
    image = Image.new("RGBA", (22, 27))
    d = ImageDraw.Draw(image)
    d.line([(7, 6), (7, 3), (9, 1), (13, 1), (15, 3), (15, 6)], fill=WOOD_EDGE, width=2)
    d.line((9, 2, 13, 2), fill=LIGHT_WOOD)
    d.rounded_rectangle((1, 7, 20, 26), 3, fill="#864f42", outline="#4f4940")
    d.rounded_rectangle((1, 8, 20, 24), 3, fill="#788473", outline="#525e50")
    d.rounded_rectangle((3, 16, 18, 23), 2, fill="#85927e", outline="#5e695b")
    d.line((5, 18, 16, 18), fill="#9da78f")
    d.rounded_rectangle((1, 5, 20, 14), 3, fill="#aa705c", outline="#79564b")
    d.line((4, 6, 17, 6), fill="#c68a70")
    for x in (5, 14):
        d.rectangle((x, 10, x + 2, 16), fill="#ae895e", outline="#80674e")
        d.line((x, 13, x + 2, 13), fill=BRASS_LIGHT)
    return image


def ridge_print():
    image = Image.new("RGBA", (46, 29))
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 45, 28), fill=WOOD, outline=WOOD_EDGE)
    d.line((2, 1, 43, 1), fill=LIGHT_WOOD)
    d.rectangle((2, 2, 43, 26), fill="#e3cfad", outline="#88745e")
    d.rectangle((4, 4, 41, 24), fill="#cf9984")
    d.ellipse((24, 6, 33, 15), fill="#ebc58c")
    d.polygon([(4, 14), (12, 10), (17, 13), (20, 11), (28, 15),
               (41, 11), (41, 24), (4, 24)], fill="#849e91")
    d.polygon([(13, 16), (22, 14), (27, 14), (35, 10), (41, 9),
               (41, 17), (13, 17)], fill="#607f76")
    d.rectangle((4, 17, 41, 24), fill="#82a59c")
    d.polygon([(4, 17), (19, 17), (11, 20), (10, 21), (20, 24),
               (4, 24)], fill="#d4c19e")
    d.line((25, 18, 30, 18), fill="#d9c599")
    for x, y in ((8, 9), (13, 13)):
        d.line((x, y + 3, x, 22), fill="#485f53")
        d.polygon([(x, y), (x + 3, y + 4), (x + 1, y + 4), (x + 4, y + 7),
                   (x - 4, y + 7), (x - 1, y + 4), (x - 3, y + 4)], fill="#4c6a5c")
    return image


if __name__ == "__main__":
    atlas = Image.new("RGBA", (124, 80))
    for tile, pos in ((cabinet(), (0, 0)), (vest_stand(), (50, 0)),
                      (ridge_print(), (50, 50)), (trail_pack(), (101, 0))):
        atlas.alpha_composite(tile, pos)
    atlas.save(HERE / "fixtures.png")
