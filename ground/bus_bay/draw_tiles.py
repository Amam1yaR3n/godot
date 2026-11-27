"""Sea road bus turnout. North-side modules on the town's 32px grid."""
from math import hypot
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from ground.concrete_curb.draw_tiles import CELL, stone

ROAD = "#91a1ae"
ROAD_EDGE = "#718592"
PAINT = "#efe4c9"
BASELINE = 54
SETBACK = 24
TAPER = 2 * CELL


def geometry(forward):
    # A short tangent at each end eases the diagonal into the straight curb.
    t = min(1, max(0, forward / TAPER))
    sweep = t * t * (3 - 2 * t)
    slope = -SETBACK * 6 * t * (1 - t) / TAPER
    return BASELINE - SETBACK * sweep, slope, sweep


def module(kind):
    taper = kind in ("left", "right")
    width = TAPER if taper else CELL
    im = Image.new("RGBA", (width, CELL * 2))
    pen = ImageDraw.Draw(im)
    for x in range(width):
        forward = width - x - .5 if kind == "right" else x + .5
        edge, slope, sweep = geometry(forward if taper else TAPER)
        if kind == "right":
            slope = -slope
        scale = hypot(slope, 1)
        apron_width = 2 + 11 * sweep
        for y in range(BASELINE + 4):
            depth = (edge - y - .5) / scale
            if depth >= apron_width or y > BASELINE + 2:
                continue
            if depth < 0:
                color = ROAD
                if y in (BASELINE - 1, BASELINE) and sweep > .65 and 9 <= x % CELL < 22:
                    color = PAINT
            elif sweep < .1:
                color = ROAD_EDGE if depth < 1.8 else "#c5b9a5"
            else:
                normal = (-slope / scale, 1 / scale)
                color = stone(depth, normal, min(1, sweep * 4), 2 + 3 * sweep, x % CELL == 8)
                if color is None:
                    color = "#d6cbb9"
                    if depth > apron_width - 1 or x % CELL == 19:
                        color = "#bdb09a"
            pen.point((x, y), color)
    return im


def route_mark(im):
    # A compact pavement stencil, slightly sheared along the lane.
    glyphs = ("11110 10001 01111", "10001 10001 10000", "10001 10001 10000",
              "11110 10001 01110", "10001 10001 00001", "10001 10001 00001",
              "11110 01110 11110")
    pen = ImageDraw.Draw(im)
    for y in range(10):
        row = glyphs[y * 7 // 10]
        for x in range(24):
            if row[x * len(row) // 24] == "1":
                pen.point((3 + (9-y)//4 + x, 37+y), "#e8ddc4")


if __name__ == "__main__":
    atlas = Image.new("RGBA", (6 * CELL, 2 * CELL))
    for col, kind in ((0, "left"), (2, "straight"), (3, "marked"), (4, "right")):
        tile = module(kind)
        if kind == "marked":
            route_mark(tile)
        atlas.paste(tile, (col * CELL, 0))
    atlas.save(HERE / "bus_bay.png")
