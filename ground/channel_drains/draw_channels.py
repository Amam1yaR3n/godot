"""Native gutter-strip modules, laid through the centre of 32px map tiles."""

from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent


def slot():
    atlas = Image.new("RGBA", (64, 32))
    d = ImageDraw.Draw(atlas)
    for i, col in enumerate(("#a6a797", "#5a615b", "#555c56", "#878e81")):
        d.line((0, 14 + i, 31, 14 + i), fill=col)
        d.line((46 + i, 0, 46 + i, 31), fill=col)
    for p in (3, 19):
        d.point((p, 15), fill="#818575")
        d.point((47, p), fill="#848a7e")
    atlas.save(OUT / "slot.png")


def grating():
    atlas = Image.new("RGBA", (64, 32))
    d = ImageDraw.Draw(atlas)
    d.rectangle((0, 12, 31, 19), fill="#454e48")
    d.line((0, 12, 31, 12), fill="#a4a394")
    d.line((0, 18, 31, 18), fill="#888c7f")
    d.rectangle((44, 0, 51, 31), fill="#454e48")
    d.line((44, 0, 44, 31), fill="#a4a394")
    d.line((50, 0, 50, 31), fill="#888c7f")
    for i in range(0, 32, 4):
        d.rectangle((i, 13, i + 1, 17), fill="#838a7c")
        d.line((i, 13, i, 15), fill="#9a9d8e")
        d.rectangle((45, i, 49, i + 1), fill="#828779")
    atlas.save(OUT / "grating.png")


def end_plates():
    atlas = Image.new("RGBA", (128, 32))
    d = ImageDraw.Draw(atlas)
    for i, (x, y, w, h) in enumerate(
        ((0, 12, 7, 8), (57, 12, 7, 8), (76, 0, 8, 7), (108, 25, 8, 7))
    ):
        d.rectangle((x, y, x + w - 1, y + h - 1), fill="#959a8d", outline="#616b61")
        d.line((x + 1, y + 1, x + w - 2, y + 1), fill="#bdbeab")
        d.point((x + 2, y + 2), fill="#60685e")
        d.point((x + w - 3, y + h - 3), fill="#5d665d")
        if i < 2:
            start = x + w - 3 if i == 0 else x
            d.line((start, 15, start + 2, 15), fill="#545c54", width=2)
        else:
            start = y + h - 3 if i == 2 else y
            d.line((x + 3, start, x + 3, start + 2), fill="#545c54", width=2)
    atlas.save(OUT / "end_plates.png")


def stone_infill():
    """Stone-faced covers over the slot kernel, with open joints for drainage."""
    atlas = Image.new("RGBA", (64,32))
    d = ImageDraw.Draw(atlas)
    for sideways in (False, True):
        for along in range(32):
            for across in range(8):
                if across in (1,6) or along in (0,16) and 1 < across < 6:
                    color = "#626b63"
                elif across == 2:
                    color = "#d4c9b1"
                elif across in (3,4,5):
                    color = "#c2b9a4"
                else:
                    color = "#9b9e90"
                xy = (44+across, along) if sideways else (along, 12+across)
                d.point(xy,fill=color)
    atlas.save(OUT / "stone_infill.png")


if __name__ == "__main__":
    slot()
    grating()
    end_plates()
    stone_infill()
