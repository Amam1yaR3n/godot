"""Sand tiles plus transparent variants for the island's irregular shore polygons."""

from pathlib import Path
from random import Random

from PIL import Image, ImageDraw


def clump(d, x, y, n):
    for i, (dx, dy) in enumerate(((-2, -3), (0, -5), (3, -6), (5, -3))[:n]):
        d.line([(x - 1, y), (x + dx // 2, y + dy // 2), (x + dx, y + dy)], fill="#aaa37a")
        if i % 2 == 0:
            d.point((x + dx, y + dy), fill="#d3bd8e")
    d.line((x - 2, y + 1, x + 2, y + 1), fill="#cfb993")


def draw():
    atlas = Image.new("RGBA", (128, 64))
    for col in range(4):
        tile = Image.new("RGBA", (32, 32))
        d = ImageDraw.Draw(tile)
        rng = Random(355 + col)
        for i in range(4 - col):
            x, y = 5 + (i * 9 + col * 3) % 21, 8 + (i * 8 + col * 5) % 20
            clump(d, x, y, rng.randrange(2, 5))
        for i in range(4):
            x, y = rng.randrange(3, 27), rng.randrange(3, 29)
            d.line((x, y, x + 3, y - 1), fill="#e3caa6")
        full = Image.new("RGBA", (32, 32), "#efd6b1")
        full.alpha_composite(tile)
        atlas.paste(full, (col * 32, 0))
        atlas.paste(tile, (col * 32, 32))
    return atlas


if __name__ == "__main__":
    draw().save(Path(__file__).with_name("dune.png"))
