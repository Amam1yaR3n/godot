"""Native driveway apron and adjoining service paving for the 32px town grid."""
from math import hypot
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from ground.concrete_curb.draw_tiles import ASPHALT, CELL, DIRECTIONS, stone

WALK = "#fff0d5"
WALK_JOINT = "#dfccad"
SLAB = "#ded0b9"
SLAB_JOINT = "#beae98"
WING = "#d1c1a7"


def approach_pixel(down, inset):
    """Signed distance from the clear width; negative values lie in the wings."""
    # The two alley borders flare by six pixels on their way to the road.
    edge = 2 - down // 4
    if inset >= edge:
        if inset == edge:
            return SLAB_JOINT
        if down in (0, 13, 24):
            return "#c8bba5"
        if down < 13:
            return "#ebddc5"
        return SLAB
    outer = 2 - down * 2 // 3
    if inset < outer:
        return None
    if inset == outer:
        return "#bcae97"
    return WING


def tile_axes(x, y, facing):
    return ((x, y), (y, 31-x), (31-x, 31-y), (31-y, x))[facing]


def apron(kind, facing):
    tile = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(tile)
    for y in range(CELL):
        for x in range(CELL):
            along, down = tile_axes(x, y, facing)
            color = WALK_JOINT if down in (0, 13) or along == (8 if down < 13 else 24) else WALK
            # The two wing units sit just outside the clear-width units.
            if kind == "left":
                inset = along - 32
            elif kind == "right":
                inset = -1 - along
            elif kind == "middle":
                # A full-width repeat has no outer edge.
                inset = 32
            elif kind == "entry_left":
                inset = along
            elif kind == "entry_right":
                inset = 31 - along
            else:
                inset = -32

            height = min(1., max(0., (-inset - 6) / 16))
            foot = 28.5 + 3 * (1 - height)
            curb = stone(foot - down, DIRECTIONS[facing], height, 2 + 4 * height, along == 8)
            if down > foot:
                color = ASPHALT if down > 28.5 + 3 * height else None
            elif curb and down >= foot - 6:
                color = curb
            if kind == "corner_return":
                # The SW curb tile on the frontage layer has its tangent at 20px.
                if hypot(31 - along, max(0, down - 17)) > 11.5:
                    color = None
            elif kind not in ("walk", "end"):
                approach = approach_pixel(down, inset)
                if approach is not None:
                    color = approach
            elif kind == "end":
                # Finish the last slab where the frontage returns to the grass verge.
                limit = 29 - max(0, 3 - down) - max(0, down - 25)
                if along > limit:
                    color = None
                elif along == limit:
                    color = "#b8ab94"
            if color is not None:
                pen.point((x, y), fill=color)
    return tile


def service_paving(edges):
    tile = Image.new("RGBA", (CELL, CELL), "#a39c90")
    pen = ImageDraw.Draw(tile)
    for x, y, color in ((5, 8, "#aaa497"), (6, 8, "#aaa497"),
                        (20, 22, "#989387"), (21, 21, "#9b958a")):
        pen.point((x, y), fill=color)
    for y in range(CELL):
        for x in range(CELL):
            offsets = (y, 31-x, 31-y, x)
            depth = min((d for bit, d in enumerate(offsets) if edges & (1 << bit)), default=32)
            if depth < 3:
                along = x if depth in (y, 31-y) else y
                colors = ("#aba28d", "#d1c5ad", SLAB_JOINT)
                color = "#b7aa92" if depth == 1 and along == 12 else colors[depth]
                pen.point((x, y), fill=color)
    return tile


def yard_return(facing):
    """Half-cell overlay where the two flush edging runs meet around the side path."""
    tile = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(tile)
    for y in range(CELL):
        for x in range(CELL):
            u, v = tile_axes(x, y, facing)
            # Top and right tangents meet the existing yard border at (6,16)
            # and (16,26). Repaint only the old square joint and cut corner.
            if not (6 <= u < 19 and 13 <= v < 26):
                continue
            distance = hypot(u + .5 - 6, v + .5 - 26) - 10
            if distance >= 0:
                colors = ("#aba28d", "#d1c5ad", SLAB_JOINT)
                color = colors[int(distance)] if distance < 3 else "#a39c90"
                pen.point((x,y), fill=color)
    return tile


if __name__ == "__main__":
    atlas = Image.new("RGBA", (8 * CELL, 8 * CELL))
    for row in range(4):
        for column, kind in enumerate(("walk", "left", "middle", "right", "entry_left", "entry_right", "end", "corner_return")):
            atlas.paste(apron(kind, row), (column * CELL, row * CELL))
    for edges in range(16):
        atlas.paste(service_paving(edges), (edges % 4 * CELL, (4 + edges // 4) * CELL))
    for facing in range(4):
        atlas.paste(yard_return(facing), (4 * CELL, (4 + facing) * CELL))
    atlas.save(HERE / "driveway.png")
