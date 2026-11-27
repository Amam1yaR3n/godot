"""A knee-high, chamfered concrete bollard, drawn at game resolution."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = (26, 27)
# Sprite origin (9, 21) sits in the middle of the projected contact ellipse.
MATERIAL = {
    "K": "#736b61",  # stone silhouette
    "T": "#c8bfb0",  # level top
    "H": "#ded3bf",  # lit bevel
    "L": "#c5b9a7",  # sunlit side
    "B": "#b2a697",  # body
    "D": "#998e82",  # right face
    "G": "#897e72",  # incised collar
}
ROWS = (
    ".....KKKKK.....",
    "...KKHHHTTKK...",
    "..KHHHTTTTTTK..",
    ".KHHHTTTTTTTTK.",
    ".KHTTTTTTTTTDK.",
    ".KLHHHTTTTTDDK.",
    ".KLLLHHHHHDDDK.",
    ".KGBBLLLLBDDGK.",
    ".KLGGGGGGGGGDK.",
    ".KHLLLBBBBDDDK.",
    ".KLLLBBBBBDDDK.",
    ".KLLLBBBBBDDDK.",
    ".KLLLBBBBBDDDK.",
    ".KLLBBBBBBBDDK.",
    "KLLLBBBBBBBBDDK",
    "KLLLBBBBBBBBDDK",
    "KLLLBBBBBBBBDDK",
    "KLLBBBBBBBBBDDK",
    "KLLLBBBBBBBBDDK",
    "KLLBBBBBBBBDDDK",
    ".KLLBBBBBBBDDK.",
    "..KKBBBBBDDKK..",
    "....KKKKKKK....",
)


def draw():
    stone = Image.new("RGBA", SIZE)
    pen = ImageDraw.Draw(stone)
    for y, row in enumerate(ROWS, start=2):
        for x, swatch in enumerate(row, start=2):
            if swatch != ".":
                pen.point((x, y), MATERIAL[swatch])
    pen.point((7, 16), fill="#b1a18f")
    pen.point((12, 20), fill="#a49787")
    stone.save(HERE / "bollard.png")

    shadow = Image.new("RGBA", SIZE)
    pen = ImageDraw.Draw(shadow)
    pen.polygon([(5, 20), (15, 19), (23, 22), (24, 24), (20, 26),
                 (13, 26), (5, 23)], fill=(77, 69, 59, 38))
    pen.ellipse((3, 18, 17, 25), fill=(68, 60, 51, 62))
    shadow.save(HERE / "shadow.png")


if __name__ == "__main__":
    draw()
