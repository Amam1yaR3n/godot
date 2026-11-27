"""32px bicycle stencils and matching shop-side paving for the town tileset."""
from pathlib import Path

from PIL import Image, ImageDraw

CELL = 32
PAINT = "#f7ebcf"
SURFACING = "#92a496"
CONCRETE = "#d7cabb"
JOINT = "#bcb0a0"


def pavement(part):
    tile = Image.new("RGBA", (CELL, 2 * CELL))
    pen = ImageDraw.Draw(tile)
    pen.rectangle((0, 9, 31, 63), fill=CONCRETE)
    pen.line((0, 9, 31, 9), fill="#a39785")
    pen.line((0, 62, 31, 62), fill="#bdaf9b")
    pen.line((0, 63, 31, 63), fill="#827a6d")
    # A flush strip of concrete separates the painted floor from the lawn.
    left = 3 if part == "start" else 0
    right = 28 if part == "end" else 31
    pen.rectangle((left, 12, right, 41), fill=SURFACING)
    pen.line((left, 12, right, 12), fill="#8a9a8c")
    pen.line((left, 42, right, 42), fill=JOINT)
    pen.line((14, 43, 14, 61), fill="#c4b8a9")
    if part == "end":
        pen.line((31, 10, 31, 62), fill="#aa9e8d")
    return tile


def stencil():
    tile = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(tile)
    for hub in (8, 24):
        pen.ellipse((hub-5, 15, hub+5, 23), outline=PAINT)
    pen.line([(8, 19), (12, 12), (16, 19), (8, 19)], fill=PAINT)
    pen.line([(16, 19), (21, 12), (12, 12)], fill=PAINT)
    pen.line([(24, 19), (20, 9), (23, 9)], fill=PAINT)
    pen.line([(12, 12), (11, 10), (9, 10), (13, 10)], fill=PAINT)
    return tile


def bays(left, right):
    tile = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(tile)
    # A 16px pitch matches the hoop centres of the street-prop bike rack.
    pen.line((left, 3, right, 3), fill=PAINT)
    for x in (6, 22):
        pen.rectangle((x, 3, x+1, 27), fill=PAINT)
    return tile


if __name__ == "__main__":
    atlas = Image.new("RGBA", (4 * CELL, 3 * CELL))
    for col, part in enumerate(("start", "middle", "end")):
        atlas.paste(pavement(part), (col * CELL, 0))
    atlas.paste(stencil(), (0, 2 * CELL))
    # Start, end and repeat strips all share the same hoop spacing.
    for col, limits in enumerate(((6, 31), (0, 23), (0, 31)), start=1):
        atlas.paste(bays(*limits), (col * CELL, 2 * CELL))
    atlas.save(Path(__file__).with_name("bicycle_parking.png"))
