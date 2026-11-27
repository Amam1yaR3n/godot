"""32px flush joins for the town's alleys. X and Y are map-space pixels."""
from pathlib import Path
import sys

from PIL import Image, ImageColor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from ground.driveway.draw_tiles import CELL, service_paving, yard_return

# Keep courses running east-west even when the seam turns north-south.
BRICKS = ("#baa596", "#beaa99", "#bba798", "#b7a393")
ASPHALT = "#919a9e"
OLD_PAVING = ImageColor.getcolor("#a39c90", "RGBA")


def brick(x, y):
    course = y // 8
    offset = x + 8 * (course % 2)
    end = offset % 16
    if y % 8 == 7 or end == 15:
        return "#a69183"
    if y % 8 == 0 and 2 <= end <= 9:
        return "#c8b5a3"
    return BRICKS[(offset // 16 % 2 + course) % len(BRICKS)]


def border_brick(along, depth):
    # Cut the last course against one run of narrow edge pavers.
    if depth in (12, 15) or along % 8 == 7:
        return "#a69183"
    return "#c0ad9d" if along % 16 < 8 else "#bba798"


def asphalt(x, y):
    if (x, y) in ((8, 9), (9, 9), (26, 22)):
        return "#8a9498"
    if (x, y) == (19, 3):
        return "#9ca5a6"
    return ASPHALT


def court(kind, trim=0):
    tile = service_paving(trim)
    for y in range(CELL):
        for x in range(CELL):
            distances = (y, 31 - x, 31 - y, x)
            if any(trim & (1 << side) and d < 3 for side, d in enumerate(distances)):
                continue
            paved = (kind == "brick" or kind == "west" and x < 16
                     or kind == "north" and y < 16
                     or kind == "quarter" and x < 16 and y < 16)
            color = brick(x, y) if paved else asphalt(x, y)
            if paved:
                if kind in ("west", "quarter") and x >= 12:
                    color = border_brick(y, x)
                elif kind in ("north", "quarter") and y >= 12:
                    color = border_brick(x, y)
            tile.putpixel((x, y), ImageColor.getcolor(color, "RGBA"))
    return tile


def joint(vertical, start, stop):
    tile = Image.new("RGBA", (CELL, CELL))
    for u in range(start, stop):
        # The fine contact line sits within the slab; sparse flecks break the saw cut.
        xy = (15, u) if vertical else (u, 15)
        tile.putpixel(xy, ImageColor.getcolor("#b7ae9c" if u % 13 < 9 else "#c5bba7", "RGBA"))
        if u in (4, 5, 19, 27):
            xy = (16, u) if vertical else (u, 16)
            tile.putpixel(xy, ImageColor.getcolor("#9ca7aa", "RGBA"))
    return tile


def brick_return():
    tile = yard_return(0)
    for y in range(CELL):
        for x in range(CELL):
            if tile.getpixel((x, y)) == OLD_PAVING:
                tile.putpixel((x, y), ImageColor.getcolor(brick(x + 16, y + 16), "RGBA"))
    return tile


if __name__ == "__main__":
    atlas = Image.new("RGBA", (6 * CELL, 4 * CELL))
    for row, vertical in enumerate((False, True)):
        for col, span in enumerate(((0, 32), (0, 16), (16, 32))):
            atlas.paste(joint(vertical, *span), (col * CELL, row * CELL))
    # Open field, two directions of material boundary, and a half-width return.
    for col, kind in enumerate(("brick", "asphalt", "north", "west", "quarter")):
        atlas.paste(court(kind), (col * CELL, 2 * CELL))
    # Perimeter versions preserve the three-pixel edging shared with the driveway.
    for col, (kind, trim) in enumerate((("brick", 13), ("brick", 5), ("brick", 1),
                                        ("west", 3), ("north", 8), ("quarter", 2))):
        atlas.paste(court(kind, trim), (col * CELL, 3 * CELL))
    atlas.paste(brick_return(), (5 * CELL, 2 * CELL))
    atlas.save(HERE / "alley_transition.png")
