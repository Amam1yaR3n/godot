"""Native seat and tabletop sprites for GullBooth. See art/vinyl_booth_seat_concept.png
and art/pedestal_table_concept.png. Each chair faces its neighbour across the table."""

from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
INK, SEAM, VINYL = "#65463d", "#945448", "#be6657"
PIPING, CHERRY, LIGHT = "#efd3ab", "#a6524b", "#dd8972"


def seat(west_facing):
    im = Image.new("RGBA", (22, 39))
    d = ImageDraw.Draw(im)

    def facing(points):
        return [(21 - x if west_facing else x, y) for x, y in points]

    d.polygon(
        facing([(2, 28), (19, 28), (19, 36), (17, 38), (3, 38), (2, 36)]),
        fill="#a67a54",
        outline=INK,
    )
    d.line(facing([(4, 36), (16, 36)]), fill="#c09768")
    d.line(facing([(5, 38), (5, 37)]), fill=INK)
    d.polygon(
        facing(
            [
                (0, 5),
                (2, 1),
                (5, 0),
                (7, 1),
                (9, 4),
                (10, 19),
                (16, 19),
                (19, 21),
                (21, 24),
                (21, 29),
                (18, 32),
                (3, 32),
                (0, 29),
            ]
        ),
        fill=VINYL,
        outline=INK,
    )
    d.polygon(
        facing([(2, 5), (4, 2), (6, 2), (8, 5), (9, 18), (8, 21), (5, 23), (3, 21)]),
        fill=LIGHT if not west_facing else "#ce7968",
        outline=SEAM,
    )
    for x in (4, 6):
        d.line(facing([(x, 5), (x + 1, 9), (x + 2, 18)]), fill="#cd7969")
    d.line(facing([(3, 21), (2, 6), (4, 2), (5, 1)]), fill=PIPING)
    d.polygon(
        facing([(5, 23), (9, 20), (16, 20), (19, 22), (20, 25), (18, 27), (6, 27)]),
        fill="#db846f",
        outline=SEAM,
    )
    d.line(facing([(6, 26), (17, 26), (20, 24)]), fill=PIPING)
    d.line(facing([(2, 29), (5, 30), (17, 30), (20, 28)]), fill=CHERRY)
    if west_facing:
        d.line((2, 22, 4, 21), fill="#edab89")
    else:
        d.line((10, 21, 14, 21), fill="#edab89")
    im.save(HERE / ("seat_west.png" if west_facing else "seat_east.png"))


def table():
    # The original table centre and serving surface are used by existing food anchors.
    im = Image.new("RGBA", (44, 34))
    d = ImageDraw.Draw(im)
    d.polygon(
        [
            (12, 29),
            (16, 25),
            (28, 25),
            (32, 29),
            (32, 31),
            (29, 33),
            (13, 33),
            (11, 31),
        ],
        fill="#767a71",
        outline="#4f554f",
    )
    d.line((14, 30, 29, 30), fill="#a3a797")
    d.rectangle((18, 13, 24, 29), fill="#8f9488", outline="#525c54")
    d.line((19, 17, 19, 27), fill="#c0c3aa")
    d.line((23, 17, 23, 28), fill="#6d746b")
    d.polygon(
        [
            (4, 1),
            (39, 1),
            (42, 4),
            (43, 12),
            (42, 16),
            (39, 18),
            (3, 18),
            (0, 15),
            (0, 10),
            (2, 3),
        ],
        fill=CHERRY,
        outline=INK,
    )
    d.polygon(
        [(4, 0), (38, 0), (41, 2), (42, 11), (40, 14), (3, 14), (1, 12), (2, 4)],
        fill="#e5c699",
        outline="#9b7957",
    )
    d.line([(3, 12), (4, 13), (39, 13), (41, 11)], fill="#f4dab1")
    d.line((3, 15, 39, 15), fill="#dba779")
    im.save(HERE / "booth.png")


if __name__ == "__main__":
    seat(False)
    seat(True)
    table()
