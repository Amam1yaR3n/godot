"""Directional give-way paint on transparent 32px tiles."""
from pathlib import Path

from PIL import Image, ImageDraw

CELL = 32
PAINT = "#f5e8cf"


def marking(horizontal_approach, advance):
    tile = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(tile)
    # Screen depth is compressed. Draw the eastbound approach at its native
    # proportions instead of rotating the northbound artwork 90 degrees.
    if advance:
        if horizontal_approach:
            outer = [(23, 8), (23, 22), (6, 15)]
            inner = [(21, 11), (21, 19), (11, 15)]
        else:
            outer = [(6, 10), (24, 10), (15, 22)]
            inner = [(10, 12), (20, 12), (15, 19)]
        pen.polygon(outer, fill=PAINT)
        pen.polygon(inner, fill=(0, 0, 0, 0))
    else:
        for centre in (7, 15, 23):
            if horizontal_approach:
                points = [(18, centre-2), (18, centre+2), (12, centre)]
            else:
                points = [(centre-3, 13), (centre+3, 13), (centre, 18)]
            pen.polygon(points, fill=PAINT)
    return tile


if __name__ == "__main__":
    atlas = Image.new("RGBA", (4*CELL, 2*CELL))
    for row, advance in enumerate((False, True)):
        north = marking(False, advance)
        east = marking(True, advance)
        south = north.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        west = east.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        for col, tile in enumerate((north, east, south, west)):
            atlas.paste(tile, (col*CELL, row*CELL))
    atlas.save(Path(__file__).with_name("yield_markings.png"))
