"""Native 32px overlays for the existing town roads (72px wide)."""
from math import atan2, hypot
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
CELL = 32
ASPHALT = "#91a2af"
STRIPE = "#fff1d8"
TOP, LIGHT, BACK = "#d2c5ad", "#e9dec7", "#b4a891"
FACE, FOOT, JOINT = "#afa18e", "#918879", "#ac9f8b"
RAMP, SCORE = "#ded2ba", "#c9bda5"

# Directions point out of the sidewalk toward the carriageway.
DIRECTIONS = ((0, 1), (-1, 0), (0, -1), (1, 0))
CORNERS = ((1, 1), (-1, 1), (-1, -1), (1, -1))


def depth_at(pixel, outward):
    # The negative bank begins 12px into the tile. The positive bank begins at 20.
    return 12 - pixel if outward > 0 else pixel - 20


def bounded(value):
    return max(0.0, min(1.0, value))


def stone(depth, normal, height, width, joint):
    # depth is positive on the sidewalk. A south-facing stone shows a 2px
    # front face; the north-facing stone shows its crown and rear joint.
    if depth < -1.0 or depth >= width:
        return None
    if depth < 0:
        return ASPHALT
    if depth >= width - 0.8:
        return SCORE if height < 0.3 else BACK
    nx, ny = normal
    face_depth = (0.9 + max(0, ny) * 1.8 + max(0, nx) * 0.55) * height
    if depth < face_depth:
        return FOOT if depth < 0.85 * height else FACE
    if depth < face_depth + 0.85 and height > 0.3:
        return LIGHT
    if joint:
        return JOINT
    return RAMP if height < 0.5 else TOP


def straight(kind, direction):
    im = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(im)
    nx, ny = DIRECTIONS[direction]
    for y in range(CELL):
        for x in range(CELL):
            along = x if ny else y
            depth = depth_at(y + 0.5, ny) if ny else depth_at(x + 0.5, nx)
            height, width = 1.0, 6.0
            if kind in ("lower", "rise", "flush"):
                # Splayed shoulders widen from a stone crown to a level landing.
                forward = 31 - along if kind == "rise" else along
                blend = 1.0 if kind == "flush" else bounded((forward - 11) / 19)
                height = 1 - blend
                width += round(8 * blend)
            elif kind in ("end", "start"):
                forward = 31 - along if kind == "start" else along
                height = bounded((31 - forward) / 24)
                width *= height
                if width < 1:
                    continue
            joint = along == 8 and height > 0.85
            color = stone(depth, (nx, ny), height, width, joint)
            if kind == "flush" and depth in (8.5, 10.5) and 4 <= along <= 27:
                color = SCORE
            if color:
                pen.point((x, y), fill=color)
    return im


def corner(kind, orientation):
    im = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(im)
    nx, ny = CORNERS[orientation]
    radius = 11.5
    for y in range(CELL):
        for x in range(CELL):
            u, v = depth_at(x + 0.5, nx), depth_at(y + 0.5, ny)
            depth = max(u, v) if kind == "inner" else min(u, v)
            normal = (nx, 0) if depth == u else (0, ny)
            joint = 0 <= u and 0 <= v and abs(u - v) < 0.6
            if kind == "inner":
                joint = abs(u - v) < 0.6
            if kind == "round" and u < radius and v < radius:
                dx, dy = radius - u, radius - v
                distance = hypot(dx, dy)
                depth = radius - distance
                normal = (nx * dx / distance, ny * dy / distance)
                joint = abs(atan2(dy, dx) - 0.7854) * distance < 0.45
                if depth < 0 and min(u, v) >= -1:
                    # Cut through the old square paving and its asphalt edge.
                    pen.point((x, y), fill=ASPHALT)
                    continue
            color = stone(depth, normal, 1.0, 6.0, joint)
            if color:
                pen.point((x, y), fill=color)
    return im


def crossing_extension(kind):
    """An 8px sidewalk extension with a square return at each shoulder."""
    im = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(im)
    for y in range(CELL):
        for x in range(CELL):
            # Fold both shoulders onto a profile from the old curb toward
            # the landing. Distances use the three actual exposed segments.
            forward = 31 - x if kind == "exit" else x
            u, v = forward + 0.5 - 7, y + 0.5
            if kind == "landing":
                depth, normal = v - 12, (0, -1)
                blend = 1.0
            else:
                distances = (
                    (hypot(max(0, u), v-20), (0, -1)),
                    (hypot(u, v-min(20, max(12, v))), (1 if kind == "exit" else -1, 0)),
                    (hypot(min(0, u), v-12), (0, -1)),
                )
                depth, normal = min(distances, key=lambda candidate: candidate[0])
                if v < (12 if u >= 0 else 20):
                    depth = -depth
                blend = bounded((forward - 12) / 18)
            # New paving covers the previous asphalt lip across the extension.
            if depth >= 0 and y <= 20:
                pen.point((x, y), fill="#fff0d5")
            joint = kind != "landing" and forward == 15
            color = stone(depth, normal, 1-blend, 6+round(8*blend), joint)
            if kind == "landing" and depth in (8.5, 10.5) and 4 <= x <= 27:
                color = SCORE
            if color:
                pen.point((x,y), fill=color)
    return im


def crosswalk(vertical_travel, cell_offset, end=33):
    # The end stripes sit inside the asphalt, opposite the level landings.
    im = Image.new("RGBA", (CELL, CELL))
    pen = ImageDraw.Draw(im)
    for y in range(CELL):
        for x in range(CELL):
            across, along = (x, y) if vertical_travel else (y, x)
            along += cell_offset * CELL - CELL//2
            if 7 <= across < 25 and -33 <= along < end and (along + 33) % 10 < 6:
                pen.point((x, y), fill=STRIPE)
    return im


if __name__ == "__main__":
    atlas = Image.new("RGBA", (10 * CELL, 4 * CELL))
    for row in range(4):
        for col, kind in enumerate(("straight", "lower", "flush", "rise", "start", "end")):
            atlas.paste(straight(kind, row), (col * CELL, row * CELL))
        for col, kind in enumerate(("outer", "inner", "round"), start=6):
            atlas.paste(corner(kind, row), (col * CELL, row * CELL))
    for row, kind in enumerate(("entry", "landing", "exit")):
        atlas.paste(crossing_extension(kind), (9 * CELL, row * CELL))
    atlas.save(HERE / "curbs.png")
    markings = Image.new("RGBA", (4 * CELL, 2 * CELL))
    for row in range(2):
        for col in range(3):
            markings.paste(crosswalk(row == 0, col - 1), (col * CELL, row * CELL))
    markings.paste(crosswalk(True, 1, end=27), (3 * CELL, 0))
    # A repeating zebra panel for the small island's 96px arterial.
    # Asphalt between the bars interrupts the lane paint through the crossing.
    panel = Image.new("RGBA", (CELL, CELL), ASPHALT)
    pen = ImageDraw.Draw(panel)
    for start in (2, 13, 24):
        pen.rectangle((3, start, 28, start + 4), fill=STRIPE)
    markings.paste(panel, (3 * CELL, CELL))
    markings.save(HERE / "crosswalk.png")
