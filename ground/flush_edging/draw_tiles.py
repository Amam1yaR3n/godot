"""Flush stone edging for the town's 32px paving. Row order is N, E, S, W
for straight runs and NE, SE, SW, NW for convex and re-entrant corners.
"""
from math import sqrt
from pathlib import Path

from PIL import Image

CELL = 32
STONE = ((213, 200, 176), (208, 194, 169))
LAWN_SEAM = (161, 158, 132)
PAVING_SEAM = (189, 174, 149)
JOINT = (174, 161, 138)


def stone(depth, along, mitre=False):
    # One pixel per flush joint. The paved terrain already leaves a 1px margin.
    if not 0 <= depth < 6:
        return None
    if depth < 1:
        return LAWN_SEAM
    if depth >= 5:
        return PAVING_SEAM
    if mitre or along in (9, 26):
        return JOINT
    return STONE[9 < along < 26]


def draw_piece(kind, facing):
    im = Image.new("RGBA", (CELL, CELL))
    for y in range(CELL):
        for x in range(CELL):
            if kind == "straight":
                inset = (y, 31 - x, 31 - y, x)[facing]
                along = x if facing in (0, 2) else y
                color = stone(inset - 1, along)
            else:
                # Distances increase from the two outside edges into the paver.
                a = 31 - x if facing in (0, 1) else x
                b = y if facing in (0, 3) else 31 - y
                if kind == "convex":
                    # A clipped tip follows the existing sidewalk's corner cut.
                    depth = min(a - 1, b - 1, (a + b - 6) / sqrt(2))
                    color = stone(depth, x if b < a else y, a == b)
                else:
                    # Fill the mitre between the straight runs in adjacent cells.
                    color = stone(max(a, b) - 1, 0, a == b)
            if color:
                im.putpixel((x, y), (*color, 255))
    return im


if __name__ == "__main__":
    atlas = Image.new("RGBA", (3 * CELL, 4 * CELL))
    for col, kind in enumerate(("straight", "convex", "concave")):
        for row in range(4):
            atlas.paste(draw_piece(kind, row), (col * CELL, row * CELL))
    atlas.save(Path(__file__).with_name("edging.png"))
