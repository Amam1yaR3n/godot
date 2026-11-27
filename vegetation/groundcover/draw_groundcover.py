"""Walkable 32-pixel planting tiles. Columns 2–5 thin out to N/E/S/W."""

from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
EDGE = "#596e50"
MID = "#85a36c"
LIGHT = "#a8b780"


def leaf_spray(d, x, y, mirror, palette=(EDGE, MID, LIGHT)):
    edge, mid, light = palette
    # Creeping stem and three notched, kidney-shaped leaves.
    sign = -1 if mirror else 1

    def point(a, b):
        return (x + sign * a, y + b)

    d.line([point(-4, 2), point(-1, 1), point(1, -1), point(4, 0)], fill=edge)
    for dx, dy in ((-4, 0), (0, -3), (4, -1)):
        d.polygon(
            [
                point(dx - 2, dy),
                point(dx - 1, dy - 2),
                point(dx + 1, dy - 2),
                point(dx + 2, dy - 1),
                point(dx + 2, dy + 1),
                point(dx, dy + 2),
                point(dx - 2, dy + 1),
            ],
            fill=edge,
        )
        d.line([point(dx - 1, dy), point(dx, dy - 1), point(dx + 1, dy - 1)], fill=light)
        d.line([point(dx, dy + 1), point(dx + 1, dy)], fill=mid)


def grass_fan(d, x, y, short):
    # Each ribbon opens to the right. Keep clear gaps between the taller blades.
    tip = 2 if short else 0
    d.line([(x - 3, y - 2), (x - 1, y - 1), (x, y + 1), (x + 3, y + 1)], fill="#859e70")
    d.line([(x - 1, y - 4 + tip), (x, y - 3 + tip), (x + 1, y)], fill="#7d9968")
    d.line([(x + 1, y), (x + 2, y - 3 + tip), (x + 4, y - 4 + tip)], fill="#879f6e")
    d.line([(x + 2, y), (x + 4, y - 2), (x + 6, y - 2)], fill="#98ab75")
    d.point((x + 4, y - 4 + tip), fill="#b5ba84")


def atlas(motif):
    image = Image.new("RGBA", (192, 96))
    for row in range(3):
        for col in range(6):
            tile = Image.new("RGBA", (32, 32))
            draw = ImageDraw.Draw(tile)
            rng = Random(108 + row)
            for j in range(4):
                for i in range(4):
                    x, y = i * 8 + rng.randrange(1, 7), j * 8 + rng.randrange(2, 7)
                    threshold = (1, 0.32, y / 31, 1 - x / 31, 1 - y / 31, x / 31)[col]
                    density = rng.random()
                    mirror = rng.choice((True, False))
                    if density > threshold:
                        continue
                    # Keep complete leaves at tile boundaries so density variants can meet freely.
                    motif(draw, min(25, max(6, x)), min(29, max(6, y)), mirror)
            image.paste(tile, (col * 32, row * 32))
    return image


if __name__ == "__main__":
    atlas(leaf_spray).save(HERE / "broadleaf.png")
    atlas(grass_fan).save(HERE / "finegrass.png")
