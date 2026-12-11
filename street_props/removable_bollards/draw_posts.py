"""Native pixel components for a removable and a chained plaza bollard."""

from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent
EDGE = "#50534e"
STEEL = "#a6a89c"
LIGHT = "#d5d2bc"


def locking():
    im = Image.new("RGBA", (14, 28))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 21, 12, 27), fill=STEEL, outline=EDGE)
    d.rounded_rectangle((3, 2, 9, 24), 2, fill=STEEL, outline=EDGE)
    d.line((4, 4, 4, 22), fill=LIGHT)
    d.line((8, 4, 8, 22), fill="#838a7e")
    d.rectangle((4, 6, 8, 8), fill="#9a5a4c")
    d.point((4, 6), fill="#c1836c")
    d.ellipse((3, 0, 9, 4), fill="#c0c0ac", outline=EDGE)
    d.point((6, 25), fill=EDGE)
    d.line([(4,15),(6,14),(8,14)],fill="#947865")
    d.line((4,16,6,15),fill="#c4b199")
    im.save(OUT / "post.png")


def chained():
    im = Image.new("RGBA", (59, 27))
    d = ImageDraw.Draw(im)
    for x in (5, 53):
        d.ellipse((x - 5, 21, x + 5, 26), fill=STEEL, outline=EDGE)
        d.rounded_rectangle((x - 3, 5, x + 3, 24), 2, fill="#577066", outline="#394e48")
        d.line((x - 2, 9, x - 2, 21), fill="#8a9e8a")
        d.line((x - 3, 6, x + 3, 6), fill="#b4b19a")
        d.ellipse((x - 4, 0, x + 4, 6), fill="#667e70", outline="#3b4e43")
        d.line((x - 2, 2, x, 1), fill=LIGHT)
    # Seaward post gets rust below the chain bolt and a painted replacement foot.
    d.line([(51,10),(52,11),(52,14)],fill="#98765d")
    d.point((52,15),fill="#81765e")
    d.line((50,22,55,22),fill="#718979")
    points = [(x, 8 + round(8 * (1 - ((x - 29) / 21) ** 2))) for x in range(8, 51)]
    d.line(points, fill=EDGE, width=2)
    for x, y in points[1::4]:
        d.line((x, y - 1, x + 1, y - 1), fill="#aaa799")
    im.save(OUT / "chain.png")


def socket():
    im = Image.new("RGBA", (14, 8))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 12, 7), fill=STEEL, outline=EDGE)
    d.ellipse((3, 2, 9, 4), fill="#515650")
    d.line((3, 1, 7, 1), fill=LIGHT)
    d.point((6, 6), fill=EDGE)
    im.save(OUT / "socket.png")


if __name__ == "__main__":
    locking()
    chained()
    socket()
