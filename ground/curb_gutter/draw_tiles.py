"""32px asphalt-side overlays matching the town's concrete curb atlas."""
from math import hypot
from pathlib import Path

from PIL import Image

CELL = 32
RADIUS = 11.5
# Outward normals and corner order match concrete_curb/draw_tiles.py.
SIDES = ((0, 1), (-1, 0), (0, -1), (1, 0))
CORNERS = ((1, 1), (-1, 1), (-1, -1), (1, -1))
BED, SHADE, SLOPE = "#989b96", "#838986", "#b1b1a6"
LIP, SEAM, EDGE = "#c6c5b6", "#9b9e95", "#868e8d"


def offset(coord, sign):
    return (coord + .5 - (12 if sign > 0 else 20)) * sign


def section(distance, width, joint):
    if not 0 <= distance < width:
        return None
    if distance < 1:
        return SHADE
    if distance < width * .55:
        return SHADE if joint else BED
    if distance < width - 2:
        return SEAM if joint else SLOPE
    if distance < width - 1:
        return SEAM if joint else LIP
    return EDGE


def tile(kind, side):
    curved = kind == "corner"
    nx, ny = (CORNERS if curved else SIDES)[side]
    image = Image.new("RGBA", (CELL, CELL))
    for y in range(CELL):
        for x in range(CELL):
            along = x if ny else y
            width = 7
            joint = along == 8
            if curved:
                u, v = offset(x, nx) + RADIUS, offset(y, ny) + RADIUS
                distance = hypot(max(0, u), max(0, v)) - RADIUS
                joint = min(u, v) > 0 and abs(u - v) < .8
            else:
                distance = offset(y, ny) if ny else offset(x, nx)
                forward = 31 - along if kind.endswith("reverse") else along
                if kind.startswith("outlet"):
                    # The grate overlaps the final broad, flat apron.
                    width += min(10, max(0, (forward - 4) * .5))
                elif kind.startswith("start"):
                    width *= min(1, forward / 21)
            color = section(distance, width, joint)
            if color:
                image.putpixel((x, y), (*bytes.fromhex(color[1:]), 255))
    return image


if __name__ == "__main__":
    kinds = ("straight", "corner", "outlet", "outlet_reverse", "start", "start_reverse")
    atlas = Image.new("RGBA", (len(kinds) * CELL, 4 * CELL))
    for col, kind in enumerate(kinds):
        for row in range(4):
            atlas.paste(tile(kind, row), (col * CELL, row * CELL))
    atlas.save(Path(__file__).with_name("gutter.png"))
