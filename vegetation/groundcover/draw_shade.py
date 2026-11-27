"""Shade variants of the broadleaf and finegrass reference designs in art/."""
from pathlib import Path

from PIL import Image, ImageDraw

from draw_groundcover import atlas, leaf_spray

OUT = Path(__file__).parent


def dark_carpet(draw, x, y, mirror):
    leaf_spray(draw, x, y, mirror, ("#536448", "#71885e", "#92a475"))


def wall_grass():
    from random import Random
    from draw_groundcover import grass_fan

    strips = Image.new("RGBA", (96, 64))
    for col in range(3):
        for row in range(2):
            tile = Image.new("RGBA", (32, 32))
            d = ImageDraw.Draw(tile)
            rng = Random(299 + col * 41 + row)
            for start in range(3, 30, 5):
                along = start + rng.randrange(-2, 2)
                across = 16 + rng.randrange(0, 4)
                x, y = (along, across) if row == 0 else (across, along)
                grass_fan(d, x, y, rng.choice((False, True)))
            strips.paste(tile, (32 * col, 32 * row))
    strips.save(OUT / "wall_grass.png")


def shade_gap():
    from random import Random

    image = Image.new("RGBA", (64, 32))
    d = ImageDraw.Draw(image)
    d.polygon([(8, 12), (15, 9), (23, 10), (30, 6), (43, 7), (51, 12),
               (56, 13), (55, 19), (49, 23), (39, 22), (31, 26), (18, 24),
               (12, 21), (7, 18)], fill="#a8ab88")
    d.polygon([(10, 14), (19, 10), (26, 12), (31, 8), (43, 9), (52, 14),
               (51, 19), (43, 21), (36, 21), (30, 24), (20, 22), (10, 18)],
              fill="#b8a88a")
    rng = Random(241)
    for _ in range(22):
        x, y = rng.randrange(14, 49), rng.randrange(12, 21)
        if image.getpixel((x, y))[3]:
            d.line((x, y, x + 1, y), fill=rng.choice(("#ad9c7f", "#c2b093")))
    for x, y, mirror in ((9, 14, False), (17, 9, True), (40, 7, False),
                          (53, 13, True), (47, 23, True), (17, 23, False)):
        dark_carpet(d, x, y, mirror)
    image.save(OUT / "shade_gap.png")


if __name__ == "__main__":
    atlas(dark_carpet).save(OUT / "dark_carpet.png")
    wall_grass()
    shade_gap()
