"""Curved and single-file modules; transform root locations while blossoms stay upright."""

from pathlib import Path
from PIL import Image, ImageDraw
from draw_border import pressed_rosette, rosette

OUT = Path(__file__).parent
CELL = (48, 40)
ORIENTATIONS = ((1, -1), (1, 1), (-1, 1), (-1, -1))


def make_piece(name, roots, orientations=ORIENTATIONS):
    for suffix, painter in (("", rosette), ("_pressed", pressed_rosette)):
        atlas = Image.new("RGBA", (CELL[0] * len(orientations), CELL[1] * 3))
        for col, (sx, sy) in enumerate(orientations):
            for phase in range(3):
                im = Image.new("RGBA", CELL)
                draw = ImageDraw.Draw(im)
                locations = sorted(
                    [(24 + x * sx, 23 + y * sy, i) for i, (x, y) in enumerate(roots)],
                    key=lambda p: p[1],
                )
                for x, y, i in locations:
                    flowers = phase == 0 and i % 5 != 2 or phase == 1 and i % 3 == 0
                    painter(draw, x, y, flowers, (-1, 1, 0)[i % 3])
                atlas.paste(im, (col * 48, phase * 40))
        atlas.save(OUT / (name + suffix + ".png"))


def inside():
    make_piece("inside", [(0, 0), (7, 0), (15, 0), (-2, 5), (1, 10), (5, 5), (11, 4)])


def outside():
    make_piece(
        "outside", [(16, 0), (9, 0), (3, -2), (-3, 0), (-5, 5), (-2, 10), (2, 8)]
    )


def arc_end():
    make_piece(
        "arc_end",
        [(-12, -4), (-5, -5), (2, -4), (8, -2), (10, 1), (4, 4), (-3, 5), (-11, 4)],
        ((1, 1), (-1, 1)),
    )


def single_row():
    atlas = Image.new("RGBA", (96, 120))
    for col in range(2):
        for phase in range(3):
            im = Image.new("RGBA", CELL)
            d = ImageDraw.Draw(im)
            positions = (
                [(6, 24), (18, 23), (30, 24), (42, 23)]
                if col == 0
                else [(24, 13), (23, 20), (24, 27), (23, 34)]
            )
            for i, (x, y) in enumerate(positions):
                rosette(
                    d, x, y, phase == 0 or (phase == 1 and i == 1), 1 if i % 2 else -1
                )
            atlas.paste(im, (48 * col, 40 * phase))
    atlas.save(OUT / "single_row.png")


if __name__ == "__main__":
    inside()
    outside()
    arc_end()
    single_row()
