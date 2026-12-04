"""64 × 16 native ribbons for the island's continuous material boundaries.

Adapted from the project references at commercial_paving/art/07_boundary and
09_boardwalk_join, curb_gutter/art/concept.png, managed_lawn/art/cut_edge.png
and shore_transition/art/sand_lip.png. Rows 0–7 face the first material.
"""
from pathlib import Path

from PIL import Image, ImageDraw


def ribbon(style, draw):
    image = Image.new("RGBA", (64, 16))
    draw(ImageDraw.Draw(image))
    output = Path(__file__).parent / style / "edge.png"
    output.parent.mkdir(exist_ok=True)
    image.save(output)


def flush_joint(pen):
    pen.line((0, 7, 63, 7), fill="#a99e89")
    pen.line((0, 8, 63, 8), fill="#c5b99f")


def timber_sill(pen):
    pen.line((0, 7, 63, 7), fill="#a5977d")
    pen.line((0, 8, 63, 8), fill="#ceb18a")
    pen.line((0, 9, 63, 9), fill="#9c8164")
    for x in (12, 44):
        pen.point((x, 8), fill="#8c7e6a")


def parking_curb(pen):
    pen.rectangle((0, 5, 63, 7), fill="#c9c1ae")
    pen.line((0, 5, 63, 5), fill="#b4ac99")
    pen.line((0, 8, 63, 8), fill="#919899")
    pen.line((0, 9, 63, 9), fill="#9fa8a7")
    for x in (9, 41):
        pen.line((x, 6, x, 7), fill="#a8a390")


def turf_edge(pen):
    # The mown stripe meets longer blades at the same soil level.
    for x, run, lip in ((1, 7, 7), (13, 4, 8), (25, 9, 7), (39, 5, 6), (52, 6, 8)):
        pen.line((x, lip, x + run, lip), fill="#a1b990")
        pen.line((x+2, lip, x+1, lip-2), fill="#93aa81")


def sand_lip(pen):
    # Low tongues of dry sand drift across the last plank; the timber
    # peeks through between them. The two ends meet on the same pixel row.
    heights = (0, 0, 1, 3, 2, 1, 0, 0, 1, 2, 4, 3, 1, 0, 0, 0)
    for x in range(64):
        y = 8 + heights[x//4]
        pen.line((x, 7, x, y), fill="#e9ceaa")
        pen.point((x, y+1), fill="#cdb18d")
    for x, y in ((9, 11), (17, 12), (36, 13), (46, 14), (55, 11)):
        pen.line((x, y, x+1, y), fill="#e5caa4")


if __name__ == "__main__":
    ribbon("concrete_concrete", flush_joint)
    ribbon("concrete_wood", timber_sill)
    ribbon("concrete_parking", parking_curb)
    ribbon("grass_grass", turf_edge)
    ribbon("sand_wood", sand_lip)
