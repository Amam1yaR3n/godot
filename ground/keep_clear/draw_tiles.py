"""Transparent 32px road-paint tiles. Last atlas row fits a one-cell-deep street."""
from pathlib import Path

from PIL import Image, ImageDraw

CELL = 32
BORDER = "#f0cb85"
HATCH = "#e8c687"


def tile(column, row):
    im = Image.new("RGBA", (CELL, CELL))
    draw = ImageDraw.Draw(im)
    for y in range(CELL):
        for x in range(CELL):
            # Two 2:1 diagonals, sampled at pixel centres. The period divides
            # the tile size along both axes, including across a corner tile.
            dx, dy = 2*x + 1, 2*y + 1
            if any((dx + sign*2*dy + 1) % (2*CELL) <= 2 for sign in (-1, 1)):
                draw.point((x, y), fill=HATCH)
    if column == 0:
        draw.rectangle((0, 0, 1, 31), fill=BORDER)
    if column == 2:
        draw.rectangle((30, 0, 31, 31), fill=BORDER)
    if row in (0, 3):
        draw.rectangle((0, 0, 31, 1), fill=BORDER)
    if row in (2, 3):
        draw.rectangle((0, 30, 31, 31), fill=BORDER)
    return im


if __name__ == "__main__":
    atlas = Image.new("RGBA", (3*CELL, 4*CELL))
    for row in range(4):
        for column in range(3):
            atlas.paste(tile(column, row), (column*CELL, row*CELL))
    atlas.save(Path(__file__).with_name("keep_clear.png"))
