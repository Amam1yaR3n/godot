"""Native 32 px terrain transitions: perimeter cells around a center and three alternate fills."""

from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def terrain(base, details, recess):
    atlas = Image.new("RGBA", (128, 96))
    for row in range(3):
        for col in range(4):
            rng = Random(521 + col * 31 + row * 7)
            tile = Image.new("RGBA", (32, 32), base)
            d = ImageDraw.Draw(tile)
            details(d, rng)
            if col < 3:
                for v in range(32):
                    # Half-pixel scale variations prevent a ruler-straight organic edge.
                    a = max(1, recess + (0, 0, -1, -1, 0, 1, 1, 0)[(v % 32) // 4])
                    if col == 0:
                        d.line((0, v, a - 1, v), fill=(0, 0, 0, 0))
                    if col == 2:
                        d.line((32 - a, v, 31, v), fill=(0, 0, 0, 0))
                    if row == 0:
                        d.line((v, 0, v, a - 1), fill=(0, 0, 0, 0))
                    if row == 2:
                        d.line((v, 32 - a, v, 31), fill=(0, 0, 0, 0))
            atlas.paste(tile, (col * 32, row * 32))
    return atlas


def mulch(d, rng):
    for i in range(17):
        x, y = rng.randrange(32), rng.randrange(32)
        dx, dy = rng.choice([(3, 1), (4, -2), (2, -1), (1, 2)])
        d.line((x, y + 1, x + dx, y + dy + 1), fill="#866b53")
        d.line((x, y, x + dx, y + dy), fill=rng.choice(("#ab8968", "#a68365", "#b39271")))


def gravel(d, rng):
    for i in range(30):
        x, y = rng.randrange(32), rng.randrange(32)
        d.line(
            (x, y, x + rng.randrange(1, 3), y), fill=rng.choice(("#c7baa4", "#d9cfb9", "#cfc3af"))
        )
        if i % 6 == 0:
            d.line((x, y - 1, x + 1, y - 1), fill="#e3d9c2")


def gravel_atlas():
    base = terrain("#d1c5ad", gravel, 3)
    im = Image.new("RGBA", (160, 96))
    im.paste(base, (0, 0))
    for row in range(3):
        tile = base.crop((96, row * 32, 128, row * 32 + 32))
        d = ImageDraw.Draw(tile)
        for x in range(32):
            inset = 2 + (x // 5 + row) % 2
            for y in (0, 32 - inset):
                d.line((x, y, x, y + inset - 1), fill=(0, 0, 0, 0))
            if x % 7 in (1, 2):
                d.point((x, inset - 2), fill="#bcaf96")
        im.paste(tile, (128, row * 32))
    return im


def thin_soil():
    from math import cos, sin

    im = Image.new("RGBA", (96, 96))
    d = ImageDraw.Draw(im)
    rng = Random(733)
    for y in range(96):
        for x in range(96):
            distance = ((x - 47) / 38) ** 2 + ((y - 47) / 45) ** 2
            edge = (
                distance
                + 0.12 * sin(x * 0.27 + y * 0.13)
                + 0.10 * cos(y * 0.43 - x * 0.09)
                + 0.08 * sin(y * 0.67 + x * 0.32)
            )
            if edge < 0.54:
                color = "#bda58a"
            elif edge < 0.72:
                color = "#b8a789"
            elif edge < 0.91:
                color = "#b1ae8c"
            elif edge < 0.98 and (x // 2 + y // 3) % 3 == 0:
                color = "#b4b18f"
            else:
                continue
            d.point((x, y), fill=color)
    for i in range(115):
        x, y = rng.randrange(2, 93), rng.randrange(3, 94)
        distance = ((x - 47) / 38) ** 2 + ((y - 47) / 45) ** 2
        if 0.52 < distance < 1:
            d.line((x - 2, y - 1, x, y), fill="#9da782")
            d.line((x, y, x + 1, y - 2), fill="#b8b78c")
        elif distance < 0.52 and i % 2 == 0:
            d.line((x, y, x + 2, y), fill="#b29b81")
    return im


if __name__ == "__main__":
    terrain("#997a60", mulch, 3).save(HERE / "mulch.png")
    gravel_atlas().save(HERE / "gravel.png")
    thin_soil().save(HERE / "thin_soil.png")
