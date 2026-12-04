"""Basal yarrow foliage in four 24 × 12 native lawn fragments."""

from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
# Each feather is painted from its exposed point back towards its basal stalk.
LEFT = (
    "ab.......",
    ".aa.b....",
    ".baaba...",
    "...baab..",
    ".bbbaaba.",
    "....bbbab",
    ".......bs",
)
UP = (
    "..a..",
    ".bab.",
    ".baa.",
    "b.aa.",
    ".baab",
    "..as.",
    "..bs.",
)
HUES = {"a": "#94ad83", "b": "#88a17d", "s": "#829b78"}


def feather(pen, pattern, x, y, direction):
    for row, line in enumerate(pattern):
        for col, token in enumerate(line):
            if token in HUES:
                pen.point((x + direction * col, y + row), fill=HUES[token])


def paint():
    strip = Image.new("RGBA", (96, 12))
    for index, (x, y, left, right, up) in enumerate(
        [
            (11, 9, True, True, True),
            (10, 9, False, True, True),
            (12, 8, True, False, True),
            (13, 10, True, True, False),
        ]
    ):
        tile = Image.new("RGBA", (24, 12))
        pen = ImageDraw.Draw(tile)
        if up:
            feather(pen, UP, x - 2, y - 8, 1)
        if left:
            feather(pen, LEFT, x - 8, y - 6, 1)
        if right:
            feather(pen, LEFT, x + 8, y - 7, -1)
        pen.line([(x - 2, y), (x, y), (x + 2, y - 1)], fill="#9aac7e")
        pen.point((x, y - 1), fill="#b0bf93")
        strip.paste(tile, (24 * index, 0))
    strip.save(OUT / "turf.png")


if __name__ == "__main__":
    paint()
