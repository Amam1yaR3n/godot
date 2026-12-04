"""Four independently composed trifoliate lawn sprigs. One carries a flower."""

from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
LEAVES = (
    (".oo.", "ommo", "ovvo", ".om.", "..s."),
    ("..oo", ".omo", "ovmo", ".os."),
    ("oo..", "ommo", "omvo", ".so."),
)
COLORS = {"o": "#839e79", "m": "#95b389", "v": "#adc398", "s": "#799573"}


def leaflet(pen, x, y, pattern):
    for row, line in enumerate(pattern):
        for col, token in enumerate(line):
            if token != ".":
                pen.point((x + col, y + row), fill=COLORS[token])


def leaf(pen, x, y):
    leaflet(pen, x - 2, y - 5, LEAVES[0])
    leaflet(pen, x - 5, y - 2, LEAVES[2])
    leaflet(pen, x, y - 2, LEAVES[1])
    pen.point((x - 1, y + 1), fill="#a7bd90")


def paint():
    strip = Image.new("RGBA", (96, 12))
    for i, (root, fans) in enumerate(
        [
            ((10, 10), [(6, 6), (18, 5)]),
            ((14, 9), [(11, 6)]),
            ((8, 10), [(6, 7), (15, 6)]),
            ((11, 10), [(8, 5), (18, 8)]),
        ]
    ):
        patch = Image.new("RGBA", (24, 12))
        pen = ImageDraw.Draw(patch)
        for x, y in fans:
            pen.line([root, (x + 1, y + 3), (x - 1, y)], fill="#91a67b")
            leaf(pen, x, y)
        if i == 2:
            pen.line([(8, 10), (11, 7), (11, 3)], fill="#91a67b")
            pen.polygon(
                [(9, 2), (11, 1), (13, 2), (13, 4), (11, 5), (9, 4)], fill="#a9aa8d"
            )
            pen.line([(10, 3), (11, 2), (12, 2)], fill="#ded9b9")
            pen.point((12, 3), fill="#c8c9a9")
        strip.paste(patch, (24 * i, 0))
    strip.save(OUT / "turf.png")


if __name__ == "__main__":
    paint()
