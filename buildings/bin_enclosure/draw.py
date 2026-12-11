"""Board enclosure at the existing collision footprint, in native map pixels."""

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
ORIGIN = (44, 50)
SIZE = (96, 57)
EDGE = "#746c5f"
STONE = "#b6ad97"
WOOD = "#a48f71"


def project(x, depth, height):
    return (ORIGIN[0] + x, ORIGIN[1] + round(0.6 * depth - 0.8 * height))


def block(pen, left, far, right, near, bottom, top, wood, cap, ink=EDGE):
    # Shared south lip joins the level cap and the upright, south-facing end.
    rear_l, rear_r = project(left, far, top), project(right, far, top)
    lip_l, lip_r = project(left, near, top), project(right, near, top)
    shoe_l, shoe_r = project(left, near, bottom), project(right, near, bottom)
    pen.polygon([lip_l, lip_r, shoe_r, shoe_l], fill=wood, outline=ink)
    pen.polygon([rear_l, rear_r, lip_r, lip_l], fill=cap, outline=ink)


def paint():
    slab = Image.new("RGBA", SIZE)
    p = ImageDraw.Draw(slab)
    # Cast from the southeast-facing edge; the contact rim sits directly on the paving.
    p.polygon([(6, 38), (81, 27), (91, 32), (91, 52), (84, 54), (8, 52)], fill=(74, 65, 55, 41))
    block(p, -40, -45, 40, 3, 0, 2, "#a09781", "#c8bda5", "#978e79")
    p.line((11, 49, 77, 49), fill="#d6cab1")
    for x, y in ((13, 33), (29, 42), (52, 34), (69, 44), (54, 47)):
        p.line((x, y, x + 2, y), fill="#b9af99")
    slab.save(ROOT / "plinth.png")

    back = Image.new("RGBA", SIZE)
    p = ImageDraw.Draw(back)
    # A low stone curb continues under the boards at the rear.
    block(p, -38, -42, 38, -35, 1, 7, STONE, "#c4baa4")
    for i in range(4):
        block(
            p,
            -37,
            -41,
            37,
            -36,
            7 + i * 6,
            13 + i * 6,
            ["#a59478", "#b19d7e", "#a18f73", "#b09b7d"][i],
            "#c2ab89",
        )
    p.line((26, 14, 40, 14), fill="#bba68a")
    p.line((55, 20, 65, 20), fill="#93846b")
    for x in (11, 39, 76):
        for y in (8, 18):
            p.point((x, y), fill="#7e705d")
    block(p, -39, -43, 39, -34, 31, 34, WOOD, "#ceba98")
    back.save(ROOT / "back.png")

    sides = Image.new("RGBA", SIZE)
    p = ImageDraw.Draw(sides)
    for x in (-38, 33):
        # Rear post, side cap running north/south, then the nearer end post.
        block(p, x - 1, -43, x + 6, -36, 1, 34, "#a49175", "#d5c4a2")
        block(p, x, -37, x + 5, -2, 1, 27, "#998369", "#b5a080")
        block(p, x, -37, x + 5, -2, 27, 30, "#97866d", "#c6b18f")
        left, far = project(x + 1, -32, 30)
        _, near = project(x + 1, -5, 30)
        p.line((left, far, left, near), fill="#d8c3a0")
        p.line((left + 2, far + 4, left + 2, near - 3), fill="#b49d7d")
        block(p, x - 1, -8, x + 6, 0, 1, 30, "#ae9677", "#d5c0a0")
        sx, sy = project(x, 0, 27)
        p.line((sx, sy, sx, sy + 14), fill="#c0a888")
        p.line((sx + 4, sy + 1, sx + 4, sy + 10), fill="#9d876b")
        p.point((sx + 2, sy + 6), fill="#83715f")
        block(p, x - 2, -9, x + 7, 1, 0, 6, "#a79d89", "#c8bda4")
    sides.save(ROOT / "sprite.png")


if __name__ == "__main__":
    paint()
