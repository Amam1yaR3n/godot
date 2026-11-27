"""Small transit stop fittings at the existing pole's native scale."""

from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent


def narrow_base():
    image = Image.open(OUT / "sprite.png").convert("RGBA")
    d = ImageDraw.Draw(image)
    d.rectangle((2, 43, 10, 51), fill=(0, 0, 0, 0))
    d.rectangle((5, 43, 7, 47), fill="#50635d")
    d.point((6, 43), fill="#9ca899")
    d.rectangle((4, 47, 8, 49), fill="#65756b")
    d.line((5, 47, 7, 47), fill="#b1b6a7")
    d.line((4, 49, 8, 49), fill="#55635b")
    image.save(OUT / "slim_base.png")


def lean_rail():
    image = Image.new("RGBA", (31, 24))
    d = ImageDraw.Draw(image)
    for x in (4, 24):
        d.rectangle((x, 4, x + 2, 21), fill="#4f625d")
        d.line((x + 1, 6, x + 1, 20), fill="#86968a")
        d.rectangle((x - 1, 20, x + 3, 22), fill="#63746c")
        d.line((x, 20, x + 2, 20), fill="#a1ab9b")
    d.rounded_rectangle((0, 1, 30, 7), 2, fill="#785e4b")
    d.rounded_rectangle((1, 2, 29, 5), 1, fill="#b28a64")
    d.line((3, 2, 26, 2), fill="#d4ae81")
    for x in (4, 24):
        d.line((x, 6, x + 2, 6), fill="#a3a38b")
    image.save(OUT / "lean_rail.png")


def hanging_bin():
    image = Image.new("RGBA", (12, 15))
    d = ImageDraw.Draw(image)
    for y in (4, 9):
        d.rectangle((7, y, 11, y + 2), fill="#465c55")
        d.line((8, y, 11, y), fill="#9ba997")
    d.polygon(
        [(0, 3), (2, 1), (6, 1), (8, 3), (8, 11), (6, 13), (2, 13), (0, 11)],
        fill="#46564c",
    )
    d.rectangle((1, 4, 7, 10), fill="#8f9c86")
    d.rectangle((6, 5, 7, 10), fill="#738472")
    d.line((2, 11, 6, 11), fill="#768673")
    for x in (2, 4, 6):
        d.point((x, 7), fill="#475d53")
        d.point((x, 9), fill="#475d53")
    d.ellipse((0, 0, 8, 5), fill="#4d574c")
    d.ellipse((1, 1, 7, 4), fill="#cfad77")
    d.line((2, 2, 6, 2), fill="#47554a")
    image.save(OUT / "hanging_bin.png")


if __name__ == "__main__":
    narrow_base()
    lean_rail()
    hanging_bin()
