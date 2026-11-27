"""Native 32px-long modules for a recessed parallel parking bay."""
from math import hypot
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from ground.concrete_curb.draw_tiles import ASPHALT, CELL, STRIPE, stone

PARTS = ("walk", "cut_in", "first", "middle", "division", "last", "hatch",
         "cut_out", "west_corner", "east_corner")
WALK, JOINT = "#fff0d5", "#dfccad"
HATCH = "#e9ddc3"


def curb_profile(kind, u, v):
    """Signed depth and outward normal at the closest piece of the curb."""
    if kind in ("cut_in", "cut_out"):
        forward = CELL - u if kind == "cut_out" else u
        # Horizontal tangents at both ends of the 22px setback.
        t = max(0., min(22., ((forward - 5) - (v - 44)) / 2))
        dx, dy = forward - (5 + t), v - (44 - t)
        if forward < 5 and v >= 44:
            return 44 - v, (0, 1)
        if forward > 27 and v <= 22:
            return 22 - v, (0, 1)
        distance = min(hypot(dx, dy),
                       hypot(max(0., forward - 5), v - 44),
                       hypot(min(0., forward - 27), v - 22))
        edge = 44 - max(0., min(22., forward - 5))
        nx = -1 if kind == "cut_out" else 1
        normal = (nx / 2**.5, 1 / 2**.5) if 5 <= forward <= 27 else (0, 1)
        return (distance if v <= edge else -distance), normal
    if kind in ("west_corner", "east_corner"):
        end = u if kind == "west_corner" else CELL - u
        # Quarter-round return toward the adjoining side street.
        dx, dy = max(0., 9 - end), max(0., v - 35)
        length = hypot(dx, dy)
        if length:
            nx = -dx if kind == "west_corner" else dx
            return 9 - length, (nx / length, dy / length)
        return min(end, 44-v), (0, 1)
    edge = 44 if kind == "walk" else 22
    return edge - v, (0, 1)


def paint(kind, u, v, depth):
    if v in (49, 50):
        if kind in ("first", "middle", "division", "last"):
            return STRIPE if u % 16 < 9 else ASPHALT
        return STRIPE
    if kind in ("first", "division", "last"):
        if kind == "division":
            return STRIPE if (3 <= u < 5 and 25 <= v < 49) or (v in (25,26) and u < 9) else ASPHALT
        at_bar = u >= 30 if kind == "last" else u < 2
        if 25 <= v < 50 and at_bar:
            return STRIPE
        if v in (25, 26) and (u > 25 if kind == "last" else u < 6):
            return STRIPE
    if kind in ("hatch", "cut_out") and depth < -2 and 24 <= v < 49:
        if kind == "hatch" or u < 24:
            if (u + v) % 8 < 2:
                return HATCH
    return ASPHALT


def module(kind, facing, edge_only=False):
    # The atlas stores a long axis and a curb-to-road axis for each module.
    width, height = (32, 64) if facing % 2 == 0 else (64, 32)
    im = Image.new("RGBA", (width, height))
    for y in range(height):
        for x in range(width):
            u, v = ((x, y), (y, 63-x), (31-x, 63-y), (31-y, x))[facing]
            if v > 51 or v < 1:
                continue
            depth, (nx, ny) = curb_profile(kind, u + .5, v + .5)
            # A curb overlay can trim a storefront forecourt to the pocket outline.
            if edge_only and depth >= 5:
                continue
            if depth >= 0:
                normal = ((nx, ny), (-ny, nx), (-nx, -ny), (ny, -nx))[facing]
                color = stone(depth, normal, 1, 5, u == 10)
                if color is None:
                    joint = v in (1, 16, 32) or u == (10 if v < 16 or v >= 32 else 26)
                    color = JOINT if joint else WALK
            else:
                if kind in ("west_corner", "east_corner") and v < 36:
                    continue
                color = paint(kind, u, v, depth)
            im.putpixel((x, y), (*bytes.fromhex(color[1:]), 255))
    return im


if __name__ == "__main__":
    atlas = Image.new("RGBA", (len(PARTS) * 2 * CELL, 6 * CELL))
    for facing, row in enumerate((0, 2, 3, 5)):
        for col, kind in enumerate(PARTS):
            tile = module(kind, facing)
            atlas.paste(tile, (col * tile.width, row * CELL))
    atlas.paste(module("cut_in", 0, edge_only=True), (len(PARTS)*CELL, 0))
    atlas.save(HERE / "parking.png")
