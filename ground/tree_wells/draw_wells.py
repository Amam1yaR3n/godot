"""Surface details drawn at the native footprint of the sidewalk trees."""

from pathlib import Path
from PIL import Image, ImageDraw
from math import cos, sin, radians

OUT = Path(__file__).parent


def radial():
    im = Image.new("RGBA", (36, 22))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 35, 21), 1, fill="#565f59", outline="#424d47")
    d.rectangle((1, 1, 34, 20), outline="#909485")
    d.line((17, 2, 17, 19), fill="#424943")
    d.line((2, 10, 33, 10), fill="#424943")
    for a in range(0, 360, 18):
        t = radians(a)
        d.line(
            [(17 + round(r * cos(t)), 10 + round(r * 0.6 * sin(t))) for r in (8, 12)],
            fill="#383f39",
        )
    for y in (4, 8, 12, 16):
        for x in (3, 29):
            d.line((x, y, x + 3, y), fill="#3f4740")
    d.ellipse((11, 6, 23, 14), fill="#826a53", outline="#a0987e")
    for x in (2, 33):
        for y in (2, 19):
            d.point((x, y), fill="#b6b09c")
    im.save(OUT / "radial.png")


def slim():
    import random

    rng = random.Random(630)
    im = Image.new("RGBA", (22, 40))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 21, 39), 1, fill="#b8ab91", outline="#7b7969")
    d.line((2, 1, 19, 1), fill="#dacfaf")
    d.rectangle((3, 3, 18, 36), fill="#927254", outline="#716451")
    for y in (13, 27):
        d.line((0, y, 2, y), fill="#878170")
        d.line((19, y, 21, y), fill="#878170")
    for i in range(39):
        x, y = rng.randint(4, 16), rng.randint(4, 34)
        d.line((x, y, x + 1 + i % 2, y - i % 2), fill=("#af8962", "#81674e")[i % 2])
    d.ellipse((6, 15, 15, 23), fill="#856a51", outline="#795f4c")
    im.save(OUT / "slim.png")


def empty():
    im = Image.new("RGBA", (36, 22))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 35, 21), 1, fill="#bcb3a0", outline="#817d70")
    d.line((2, 1, 32, 1), fill="#dfd1b7")
    d.rectangle((3, 3, 32, 18), fill="#9b7d60", outline="#796651")
    d.line([(10, 6), (14, 8), (17, 10), (22, 10), (25, 8)], fill="#907358")
    d.line([(13, 14), (17, 10), (18, 12), (23, 14)], fill="#8e745a")
    for x, y in ((6, 7), (26, 13), (21, 4), (10, 16)):
        d.line((x, y, x + 1, y), fill="#b69c79")
    im.save(OUT / "empty.png")


if __name__ == "__main__":
    radial()
    slim()
    empty()
