import math

from PIL import Image, ImageDraw
from tile_art import atlas, rotations


def grate(size, curb=False):
    image = Image.new("RGBA", (size, size), "#d3cbb7")
    p = ImageDraw.Draw(image)
    mid = size // 2
    rim = 3 if size == 32 else 6
    x, y = rim, size - rim - 1
    corners = [
        (x + 3, x),
        (y - 3, x),
        (y, x + 3),
        (y, y - 3),
        (y - 3, y),
        (x + 3, y),
        (x, y - 3),
        (x, x + 3),
    ]
    p.polygon(corners, fill="#7c8980", outline="#67736d")
    p.polygon(
        [(mid, x + 2), (y - 2, x + 4), (y - 2, y - 3), (x + 3, y - 2), (x + 2, x + 4)],
        fill="#656d61",
    )
    radius = mid - rim - 2
    for factor in (0.65, 0.9):
        r = round(radius * factor)
        p.ellipse(
            (mid - r, mid - r, mid + r - 1, mid + r - 1),
            outline="#9ca496",
            width=1 if size == 32 else 2,
        )
    for i in range(12 if size == 32 else 16):
        a = 2 * math.pi * i / (12 if size == 32 else 16)
        p.line(
            (
                mid,
                mid,
                round(mid + math.cos(a) * radius),
                round(mid + math.sin(a) * radius),
            ),
            fill="#9ba596",
            width=1 if size == 32 else 2,
        )
    r = size // 7
    p.ellipse(
        (mid - r, mid - r, mid + r - 1, mid + r - 1), fill="#8d715a", outline="#5d695f"
    )
    for off in (2, size - 3):
        p.line((off, 0, off, 2), fill="#aca48e")
    if curb:
        p.rectangle((0, size - 5, size - 1, size - 1), fill="#b2ada0")
        p.line((0, size - 5, size - 1, size - 5), fill="#7b827b")
    return image


large = grate(64)
tiles = [grate(32)]
for y in (0, 32):
    for x in (0, 32):
        tiles.append(large.crop((x, y, x + 32, y + 32)))
tiles += rotations(grate(32, True))
atlas("13_tree_grate", tiles)
