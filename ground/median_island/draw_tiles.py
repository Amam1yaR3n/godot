"""Native 32px median modules. Columns run from straight to nose, tail and crossing."""
from math import hypot
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from ground.concrete_curb.draw_tiles import ASPHALT, CELL, STRIPE, stone

RADIUS = 10
GRASS = "#9eb687"
SCOUR = "#91a780"
BLADE = "#b4c79a"
LANDING = "#d9ceba"


def tile(kind, vertical):
    image = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(image)
    for y in range(CELL):
        for x in range(CELL):
            along, across = (y, x) if vertical else (x, y)
            if kind == "gap" and 3 <= along <= 28:
                # Level entry from either carriageway. No raised border at the thresholds.
                if 6 <= across < 26:
                    pen.point((x, y), fill="#c7beaa" if along == 15 else LANDING)
                continue
            offset = across + .5 - CELL / 2
            axial = 0.0
            if kind == "nose":
                axial = min(0, along + .5 - 13)
            elif kind == "tail":
                axial = max(0, along + .5 - 19)
            distance = hypot(axial, offset)
            depth = RADIUS - distance
            if depth < 0:
                # Break the double yellow paint just ahead of the rounded ends.
                if kind in ("nose", "tail") and abs(offset) <= 4:
                    pen.point((x, y), fill=ASPHALT)
                continue
            forward, outward = axial / distance, offset / distance
            joint = along in (9, 25) and not axial
            if axial:
                joint = abs(abs(axial) - abs(offset)) < .8
            if kind == "gap":
                end_depth = 2.5 - along if along < 3 else along - 28.5
                if end_depth < depth:
                    depth = end_depth
                    forward, outward = (1 if along < 3 else -1), 0
            normal = (outward, forward) if vertical else (forward, outward)
            color = stone(depth, normal, 1, 4, joint)
            if color is None:
                color = GRASS
                if (along, across) in ((11, 16), (12, 17), (13, 16), (24, 14)):
                    color = SCOUR
                elif (along, across) in ((12, 15), (23, 13)):
                    color = BLADE
            pen.point((x, y), fill=color)
    return image


def turn_arrow():
    # Shared straight/left approach. Turn the road paint with the travel direction.
    arrow = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(arrow)
    pen.rectangle((4, 17, 22, 19), fill=STRIPE)
    pen.polygon([(21, 13), (28, 18), (21, 23)], fill=STRIPE)
    pen.line([(9, 18), (14, 13), (14, 9)], fill=STRIPE, width=3)
    pen.polygon([(10, 10), (14, 5), (18, 10)], fill=STRIPE)
    return arrow


if __name__ == "__main__":
    atlas = Image.new("RGBA", (6 * CELL, 2 * CELL))
    arrow = turn_arrow()
    for row in range(2):
        for col, kind in enumerate(("straight", "nose", "tail", "gap")):
            atlas.paste(tile(kind, vertical=bool(row)), (col * CELL, row * CELL))
        forward = arrow if row == 0 else arrow.transpose(Image.Transpose.ROTATE_270)
        atlas.paste(forward, (4 * CELL, row * CELL))
        atlas.paste(forward.transpose(Image.Transpose.ROTATE_180), (5 * CELL, row * CELL))
    atlas.save(HERE / "island.png")
