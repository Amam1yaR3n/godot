"""Native-size public fittings for the town beach access."""

from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent


def towel_rail():
    im = Image.new("RGBA", (35, 24))
    d = ImageDraw.Draw(im)
    for x in (3, 31):
        d.rounded_rectangle((x - 3, 19, x + 3, 23), 1, fill="#796954")
        d.rectangle((x - 2, 20, x + 2, 21), fill="#b3966d")
        d.rectangle((x - 1, 4, x + 1, 20), fill="#50645e")
        d.line((x, 6, x, 19), fill="#9dae9e")
    d.rounded_rectangle((2, 2, 32, 6), 2, fill="#52635d")
    d.line((5, 3, 29, 3), fill="#adb6a5")
    d.polygon([(12, 2), (13, 1), (23, 1), (24, 3), (23, 14), (12, 14)], fill="#915f51")
    d.rectangle((13, 3, 22, 13), fill="#cc8870")
    d.line((14, 2, 22, 2), fill="#e1a38a")
    d.line((13, 11, 22, 11), fill="#e9cfaa")
    im.save(OUT / "towel_rail.png")


def lifebuoy():
    im = Image.new("RGBA", (26, 35))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((7, 29, 18, 34), 2, fill="#6e7369")
    d.rectangle((8, 30, 17, 32), fill="#b7af99")
    d.rectangle((10, 1, 15, 30), fill="#746856")
    d.rectangle((11, 1, 13, 29), fill="#b8a788")
    d.line((11, 1, 14, 1), fill="#d8c4a3")
    ring = Image.new("RGBA", im.size)
    r = ImageDraw.Draw(ring)
    r.ellipse((2, 5, 23, 24), fill="#855c4e")
    r.ellipse((3, 6, 22, 22), fill="#d88465")
    for angle in (0, 90, 180, 270):
        r.pieslice((3, 6, 22, 22), angle - 12, angle + 12, fill="#efddbb")
    r.ellipse((7, 9, 18, 19), fill="#936958")
    r.ellipse((8, 10, 17, 18), fill=(0, 0, 0, 0))
    d.line(
        [
            (6, 6),
            (2, 9),
            (0, 15),
            (2, 20),
            (6, 23),
            (10, 25),
            (16, 25),
            (20, 23),
            (24, 19),
            (25, 13),
            (22, 8),
            (18, 5),
        ],
        fill="#93826a",
    )
    im.alpha_composite(ring)
    im.save(OUT / "lifebuoy.png")


if __name__ == "__main__":
    towel_rail()
    lifebuoy()
