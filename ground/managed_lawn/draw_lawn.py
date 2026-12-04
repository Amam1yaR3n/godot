"""Native turf tiles for the civic park. Bands repeat on a 32 px pitch."""
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

OUT = Path(__file__).parent


def mown():
    atlas = Image.new("RGBA", (96, 32))
    for col in range(3):
        tile = Image.new("RGBA", (32, 32))
        draw = ImageDraw.Draw(tile)
        rng = Random(338 + col)
        for y0, base, shade, tip in ((0, "#aacb9c", "#9dbb90", "#b5cfa5"),
                                    (16, "#adcda0", "#a3c095", "#bbd5ac")):
            draw.rectangle((0, y0, 31, y0 + 15), fill=base)
            for _ in range(3):
                x, y = rng.randrange(2, 28), y0 + rng.randrange(2, 14)
                draw.line((x, y, x + 2, y), fill=shade)
                draw.point((x + 3, y - 1), fill=tip)
        atlas.paste(tile, (col * 32, 0))
    atlas.save(OUT / "mown.png")


def cut_edge():
    atlas = Image.new("RGBA", (256, 32))
    for col, sides in enumerate(("N", "E", "S", "W", "NW", "NE", "SE", "SW")):
        tile = Image.new("RGBA", (32, 32))
        draw = ImageDraw.Draw(tile)
        for side in sides:
            for along in range(32):
                for inset, color in enumerate(("#a69c7e", "#96b38d", "#b5cda0")):
                    if inset == 2 and along % 13 not in (2, 3, 7, 8, 9):
                        continue
                    point = {"N": (along, inset), "S": (along, 31 - inset),
                             "W": (inset, along), "E": (31 - inset, along)}[side]
                    draw.point(point, fill=color)
        atlas.paste(tile, (col * 32, 0))
    atlas.save(OUT / "cut_edge.png")


def root_circle():
    image = Image.new("RGBA", (32, 32))
    draw = ImageDraw.Draw(image)
    draw.ellipse((1, 9, 30, 23), fill="#92a17c")
    draw.ellipse((2, 10, 29, 22), fill="#a78e72")
    draw.ellipse((3, 11, 28, 21), fill="#baa081")
    for x, y in ((5, 14), (11, 19), (23, 17), (20, 12), (7, 17)):
        draw.line((x, y, x + 1, y), fill="#ac9477")
    image.save(OUT / "root_circle.png")


if __name__ == "__main__":
    mown()
    cut_edge()
    root_circle()
