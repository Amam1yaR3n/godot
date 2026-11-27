"""Native 16px tactile pavers, assembled on the town's 32px ground grid."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
CELL = 32
BED = "#d5ad70"
GROUT = "#ad9066"
BEVEL = "#e2c18b"
RIDGE = "#e7bc77"
LIGHT = "#f7db9c"
SHADE = "#b28a53"


def paver(pen, x, y, width, height, pattern):
    right, bottom = x + width - 1, y + height - 1
    pen.rectangle((x, y, right, bottom), fill=BED)
    pen.line([(x, bottom), (right, bottom), (right, y)], fill=GROUT)
    pen.line([(x, bottom - 1), (x, y), (right - 1, y)], fill=BEVEL)
    if pattern == "dots":
        for cx in (x + 3, x + 8, x + 13):
            for cy in (y + 3, y + 8, y + 13):
                pen.line((cx, cy - 1, cx, cy + 1), fill=RIDGE)
                pen.line((cx - 1, cy, cx + 1, cy), fill=RIDGE)
                pen.point((cx, cy - 1), fill=LIGHT)
                pen.line((cx + 1, cy, cx, cy + 1), fill=SHADE)
    else:
        for offset in (3, 8, 13):
            if pattern == "horizontal":
                bar = (x + 2, y + offset - 1, right - 2, y + offset + 1)
            else:
                bar = (x + offset - 1, y + 2, x + offset + 1, bottom - 2)
            l, t, r, b = bar
            pen.rounded_rectangle(bar, radius=1, fill=RIDGE)
            pen.line((l + 1, t, r - 1, t), fill=LIGHT)
            pen.line((l, t + 1, l, b - 1), fill=LIGHT)
            pen.line((r, t + 1, r, b - 1), fill=SHADE)
            pen.line((l + 1, b, r - 1, b), fill=SHADE)


def plate(bricks):
    tile = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(tile)
    for brick in bricks:
        paver(pen, *brick)
    return tile


def corner(horizontal, vertical):
    return plate([(8, 8, 16, 16, "dots"),
                  (horizontal, 8, 8, 16, "horizontal"),
                  (8, vertical, 16, 8, "vertical")])


if __name__ == "__main__":
    # Corner arms meet the centered guide band at each cell boundary.
    tiles = [plate([(x, 8, 16, 16, "horizontal") for x in (0, 16)]),
             plate([(8, y, 16, 16, "vertical") for y in (0, 16)]),
             *(corner(x, y) for x, y in ((24, 0), (24, 24), (0, 24), (0, 0))),
             plate([(x, 16, 16, 16, "dots") for x in (0, 16)]),
             plate([(16, y, 16, 16, "dots") for y in (0, 16)])]
    atlas = Image.new("RGBA", (len(tiles) * CELL, CELL))
    for column, tile in enumerate(tiles):
        atlas.paste(tile, (column * CELL, 0))
    atlas.save(HERE / "paving.png")
