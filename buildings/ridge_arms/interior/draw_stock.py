"""Static display stock. Each cell has its own native-pixel silhouette.

The long and short display pieces follow characters/items. Window stock follows
../art/front_concept.png. Box sleeves follow art/boxes_concept.png.
"""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
INK, STEEL, SILVER = "#44464a", "#68767a", "#a7b4af"
WALNUT, WOOD, HONEY = "#634c40", "#a67955", "#c99e71"
CREAM, BRASS = "#ead4ab", "#af9468"


def long_display(carbine):
    image = Image.new("RGBA", (46, 16))
    d = ImageDraw.Draw(image)
    for x in (9, 33):
        d.rectangle((x, 8, x + 2, 11), fill="#867259")
        d.point((x + 1, 9), fill=CREAM)
    if carbine:
        d.polygon([(2, 6), (11, 5), (16, 6), (17, 9), (12, 9),
                   (6, 12), (2, 12)], fill=WOOD, outline=WALNUT)
        d.line((4, 7, 10, 6), fill=HONEY)
        d.polygon([(17, 8), (20, 9), (18, 13), (15, 13)], fill=INK)
        d.polygon([(22, 8), (26, 8), (27, 11), (30, 13), (27, 15),
                   (23, 12)], fill=STEEL, outline=INK)
        d.rectangle((14, 4, 36, 8), fill=STEEL, outline=INK)
        d.rectangle((25, 5, 35, 7), fill=WOOD)
        d.line((16, 4, 23, 4), fill=SILVER)
        d.rectangle((36, 5, 44, 6), fill=INK)
        d.line((37, 2, 37, 5), fill=INK)
    else:
        d.polygon([(1, 7), (3, 5), (10, 5), (14, 7), (18, 6), (17, 10),
                   (11, 10), (3, 14), (1, 14)], fill=WOOD, outline=WALNUT)
        d.line((3, 6, 9, 6), fill=HONEY)
        d.rectangle((14, 3, 23, 8), fill=STEEL, outline=INK)
        d.rectangle((23, 3, 45, 5), fill=INK)
        d.line((16, 4, 43, 4), fill=SILVER)
        d.rectangle((23, 6, 37, 8), fill=STEEL, outline=INK)
        d.rounded_rectangle((25, 6, 34, 9), radius=1, fill=WOOD, outline=WALNUT)
        d.line((27, 7, 32, 7), fill=HONEY)
    for x in (9, 33):
        d.line([(x, 9), (x, 10), (x + 1, 10)], fill=BRASS)
    return image


def short_display(revolver):
    image = Image.new("RGBA", (19, 11))
    d = ImageDraw.Draw(image)
    d.polygon([(4, 4), (9, 5), (6, 10), (2, 10), (1, 9)],
              fill=WOOD if revolver else STEEL, outline=INK)
    if revolver:
        d.rectangle((8, 2, 17, 4), fill=STEEL, outline=INK)
        d.rounded_rectangle((5, 1, 11, 6), 2, fill=STEEL, outline=INK)
        d.line((7, 2, 10, 2), fill=SILVER)
        d.point((13, 3), fill=SILVER)
    else:
        d.rectangle((3, 1, 16, 4), fill=STEEL, outline=INK)
        d.line((5, 2, 14, 2), fill=SILVER)
    d.line([(8, 7), (10, 7), (11, 5)], fill=INK)
    return image


def window_goods():
    phones = Image.new("RGBA", (18, 17))
    d = ImageDraw.Draw(phones)
    d.arc((2, 1, 15, 18), 180, 359, fill=INK, width=3)
    d.arc((3, 2, 14, 16), 198, 340, fill="#85847a")
    for x in (1, 11):
        d.rounded_rectangle((x, 8, x + 5, 15), 2, fill="#bd8d55", outline=WALNUT)
        d.line((x + 2, 10, x + 2, 13), fill="#e2b978")
    target = Image.new("RGBA", (18, 19))
    d = ImageDraw.Draw(target)
    d.rectangle((0, 0, 17, 18), fill=CREAM, outline="#947e64")
    for inset in (3, 6):
        d.ellipse((inset, inset + 1, 17 - inset, 18 - inset), outline="#b47152")
    d.rectangle((8, 9, 9, 10), fill="#b47152")
    case = Image.open(HERE.parents[1] / "shop_fittings/weapon_case/art/window_case.png")
    return phones, target, case


def boxed_stock(red):
    image = Image.new("RGBA", (20, 7))
    d = ImageDraw.Draw(image)
    lid, light, front = (("#b87860", "#d69a7b", "#995e4f") if red else
                         ("#82927b", "#acb99a", "#65745f"))
    d.polygon([(1, 0), (17, 0), (19, 2), (19, 5), (18, 6),
               (0, 6), (0, 2)], fill="#c7a47a", outline="#71644e")
    d.rectangle((3, 2, 16, 5), fill=front)
    d.line((2, 1, 16, 1), fill=light)
    d.line((2, 2, 17, 2), fill=lid)
    d.line((7, 4, 12, 4), fill=CREAM)
    return image


def build():
    atlas = Image.new("RGBA", (96, 68))
    for tile, pos in (
        (long_display(False), (0, 0)), (long_display(True), (48, 0)),
        (short_display(False), (0, 17)), (short_display(True), (20, 17)),
        *zip(window_goods(), [(0, 30), (20, 30), (40, 30)]),
        (boxed_stock(True), (0, 51)), (boxed_stock(False), (24, 51)),
    ):
        atlas.alpha_composite(tile, pos)
    atlas.save(HERE / "stock.png")


if __name__ == "__main__":
    build()
