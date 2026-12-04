"""Four 24 × 12 turf fragments of short, wiry Bermuda grass."""

from pathlib import Path
from PIL import Image, ImageDraw

FOLDER = Path(__file__).resolve().parent
# Vertices of each leaf run from the node to its fine exposed tip.
SHOOTS = [
    ((3, 9), ((-3, -3), (0, -4), (3, -3))),
    ((9, 8), ((-2, -3), (1, -5), (4, -2))),
    ((17, 7), ((-2, -2), (0, -4), (4, -3))),
    ((20, 5), ((-2, -2), (2, -3))),
]
FORMS = [
    ([(2, 9), (7, 9), (12, 7), (17, 7), (20, 5)], [0, 1, 2, 3]),
    ([(6, 8), (10, 8), (14, 9), (18, 7)], [1, 2]),
    ([(2, 9), (6, 9), (9, 8)], [0, 1]),
    ([(12, 9), (16, 8), (20, 5)], [2, 3]),
]


def paint():
    strip = Image.new("RGBA", (96, 12))
    for index, (stolon, nodes) in enumerate(FORMS):
        patch = Image.new("RGBA", (24, 12))
        pen = ImageDraw.Draw(patch)
        pen.line(stolon, fill="#96ac81")
        for node in nodes:
            (x, y), leaves = SHOOTS[node]
            for i, (dx, dy) in enumerate(leaves):
                pen.line(
                    [(x, y), (x + dx // 2, y - 1), (x + dx, y + dy)],
                    fill=("#879f76", "#97ae7e", "#91a779")[i],
                )
                if dy <= -4:
                    pen.point((x + dx, y + dy), fill="#bac797")
            pen.point((x + 1, y), fill="#a5b98a")
        strip.paste(patch, (24 * index, 0))
    strip.save(FOLDER / "turf.png")


if __name__ == "__main__":
    paint()
