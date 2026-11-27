"""Flush utility covers on transparent 32px ground cells."""
from pathlib import Path

from PIL import Image, ImageDraw

CELL = 32


def round_cover(pen):
    # A thin iron seat surrounds the slightly flattened cast lid.
    rim = (4, 7, 27, 23)
    pen.ellipse(rim, fill="#535b5b")
    pen.ellipse((5, 8, 26, 22), fill="#848680")
    pen.ellipse((6, 9, 25, 21), fill="#5d6462")
    pen.ellipse((7, 10, 24, 20), fill="#737874")
    pen.arc((5, 8, 26, 22), 193, 282, fill="#999a8d")
    for x, y in ((12, 12), (18, 12), (15, 15), (12, 18), (18, 18)):
        pen.line([(x-2, y+1), (x, y-1), (x+2, y+1)], fill="#8a8c81")
    for x in (8, 21):
        pen.line((x, 15, x+2, 15), fill="#495251")


def square_cover(pen):
    pen.rectangle((7, 8, 24, 23), fill="#757970")
    pen.rectangle((8, 9, 23, 22), fill="#c0bbab")
    pen.rectangle((9, 10, 22, 21), fill="#9b9688")
    pen.rectangle((10, 11, 21, 20), fill="#d2c6af")
    for x, y in ((12, 17), (15, 12), (19, 16)):
        pen.point((x, y), fill="#c2b8a4")
    for x, y in ((19, 12), (10, 19)):
        pen.line((x, y, x+2, y), fill="#64685f")


def double_cover(pen):
    pen.rectangle((1, 10, 30, 21), fill="#646e66")
    pen.rectangle((2, 11, 29, 20), fill="#a8b0a1")
    pen.rectangle((3, 12, 28, 19), fill="#88978b")
    pen.line((16, 12, 16, 19), fill="#64766c")
    pen.line((17, 12, 17, 19), fill="#9daa9e")
    for x in (7, 21):
        pen.line((x, 16, x+3, 16), fill="#5e7166")
        pen.line((x+1, 17, x+3, 17), fill="#abb5a6")


if __name__ == "__main__":
    atlas = Image.new("RGBA", (CELL * 3, CELL))
    for index, draw in enumerate((round_cover, square_cover, double_cover)):
        tile = Image.new("RGBA", (CELL, CELL))
        draw(ImageDraw.Draw(tile))
        atlas.paste(tile, (index * CELL, 0))
    atlas.save(Path(__file__).with_name("covers.png"))
