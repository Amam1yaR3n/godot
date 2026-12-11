"""Regenerate the native-resolution street sprites with Python and Pillow."""
from pathlib import Path

from PIL import Image, ImageDraw

atlas = Image.new("RGBA", (384, 96))
cream = "#fff0d5"
wood_light = "#f0cb97"
contact = (72, 57, 63, 86)
penumbra = (72, 57, 63, 43)


def foot_shadow(pen, x, y, width):
    """First ground row below a foot, with a softer pixel toward the right."""
    pen.line((x, y, x + width - 1, y), fill=contact)
    pen.point((x + width, y), fill=penumbra)


def planter_shadow(pen, left_foot, right_foot, ground_y):
    pen.line((left_foot + 2, ground_y - 1, right_foot + 4, ground_y - 1), fill=penumbra)
    for x in (left_foot, right_foot):
        foot_shadow(pen, x, ground_y, 4)

# Native-pixel bench elevations. Camera projection: 10 across, 6 deep, 8 high.
steel = "#69848a"
steel_light = "#94aaab"
steel_edge = "#50646a"
timber = "#dbac7c"
board_light = "#efc99a"
board_edge = "#89694f"
board_seam = "#b38761"


def upright(pen, x, top, ground):
    pen.rounded_rectangle((x, top, x + 2, ground - 1), radius=1, fill=steel_edge)
    pen.line((x + 1, top + 1, x + 1, ground - 2), fill=steel)
    pen.point((x + 1, top + 1), fill=steel_light)
    foot_shadow(pen, x, ground, 3)


def backrest(pen, top, face):
    # One outer contour around both boards; the joint is a lighter interior line.
    pen.rounded_rectangle((11, top, 52, top + 7), radius=2, fill=board_edge)
    pen.rounded_rectangle((12, top + 1, 51, top + 6), radius=1, fill=face)
    pen.line((13, top + 1, 41, top + 1), fill=board_light)
    pen.line((12, top + 4, 51, top + 4), fill=board_seam)


front = Image.new("RGBA", (64, 32))
pen = ImageDraw.Draw(front)
for x in (14, 47):
    upright(pen, x, 7, 26)
backrest(pen, 5, timber)
for x in (15, 48):
    for y in (7, 11):
        pen.point((x, y), fill=cream)
# A thin wood outline encloses both seat tops. Light sits one pixel in.
pen.rounded_rectangle((10, 14, 53, 20), radius=2, fill=board_edge)
pen.rounded_rectangle((11, 15, 52, 19), radius=1, fill=wood_light)
pen.line((12, 17, 51, 17), fill=board_seam)
pen.line((12, 19, 51, 19), fill=timber)
# Two boards polished at their usual sitting position, stopping at the shared joint.
pen.line((25,15,38,15),fill="#f4d6a8")
pen.line((27,16,36,16),fill="#efd1a3")
pen.line((24,18,37,18),fill="#f2cea0")
atlas.paste(front, (0, 0))

back = Image.new("RGBA", (64, 32))
pen = ImageDraw.Draw(back)
# The thin lip is behind the two boards and both uprights.
pen.rounded_rectangle((10, 15, 53, 18), radius=1, fill=board_edge)
pen.line((11, 17, 52, 17), fill=wood_light)
backrest(pen, 9, "#c99a70")
for x in (14, 47):
    upright(pen, x, 11, 26)
atlas.paste(back, (96, 0))

right = Image.new("RGBA", (32, 64))
pen = ImageDraw.Draw(right)
for y in (13, 34):
    pen.rounded_rectangle((9, y, 11, y + 9), radius=1, fill=steel_edge)
    pen.line((10, y + 1, 10, y + 8), fill=steel)
    pen.line((12, y + 6, 22, y + 6), fill=steel_edge)
for x in (9, 21):
    upright(pen, x, 35, 45)
pen.rectangle((11, 38, 21, 40), fill=steel_edge)
pen.line((12, 39, 20, 39), fill=steel_light)
pen.rounded_rectangle((13, 13, 22, 38), radius=2, fill=board_edge)
pen.rounded_rectangle((14, 14, 21, 37), radius=1, fill=wood_light)
pen.line((18, 14, 18, 37), fill=board_seam)
pen.line((15, 37, 20, 37), fill=timber)
pen.rounded_rectangle((11, 7, 14, 35), radius=1, fill=board_edge)
pen.rectangle((12, 8, 13, 34), fill=timber)
for y in (12, 30):
    pen.point((13, y), fill=cream)

# Mirror the structure before adding the upper-left highlight and ground shadow.
pen.line((16,22,16,30), fill="#f4d6a8")
pen.line((19,21,19,28), fill="#f2cea0")
left = right.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
for offset, profile, highlight_x, feet in (
        (288, right, 12, (9, 21)), (192, left, 18, (8, 20))):
    pen = ImageDraw.Draw(profile)
    pen.line((highlight_x, 9, highlight_x, 18), fill=board_light)
    pen.line((0, 45, 31, 45), fill=(0, 0, 0, 0))
    for x in feet:
        foot_shadow(pen, x, 45, 3)
    atlas.paste(profile, (offset, 0))

# The promenade lamp fits its original 32 x 96 tile, anchored at (16, 78).
# Each string is a horizontal row centered on the pole, from finial to foot.
lamp_palette = {
    "e": "#566762",  # enamel outline
    "d": "#748b80", "m": "#99af99", "l": "#c8d3b9",
    "b": "#8e7960", "a": "#d2ae71", "h": "#f1d296",  # brass
    "k": "#776858", "s": "#d9bfa2", "g": "#f6e2bd", "w": "#fff4d9",
}
lamp_cap = [
    "bb",
    "bhhb",
    "baab",
    "eeebbeee",
    "ellmmmmdee",
    "ellmmmmmmdde",
    "ellmmmmmmmddde",
    "eeelmmmmmmmmmdddeeee",
    "elllmmmmmmmmmmmmmdddde",
    "ellllmmmmmmmmmmmmmmdddde",
    "edmmmmmmmmmmmmmmmmmdddde",
    "eeddddddddddddddddee",
]
lamp_glass = [
    "ksssgggggggggssk",
    "kgwwggggggggggsk",
    "kwwwggggggggggsk",
    "kwwgggggggggggsk",
    "kwggggggggggggsk",
    "kggggggggggggssk",
    "kggggggggggggssk",
    "kgggggggggggsssk",
    "kggggggggggssk",
    "kgggggggsssssk",
    "kssssssssssk",
]
lamp_collar = [
    "bhhaaaaaab",
    "bbaaaaaabb",
    "elmmmmde",
    "emmdde",
    "edde",
]
lamp_base = [
    "eelmddee",
    "ellmmmmdde",
    "emmmmmddde",
    "edmmmmddde",
    "eellmmmmmdee",
    "elllmmmmmmddde",
    "emmmmmmmmmddde",
    "eeddddddddee",
    "eeeeeeee",
]
lamp = Image.new("RGBA", (32, 96))
lamp_pen = ImageDraw.Draw(lamp)
lit_glass = Image.new("RGBA", lamp.size)
glass_pen = ImageDraw.Draw(lit_glass)
glass_colors = {"s": "#edc992", "g": "#ffe5b5", "w": "#fff4d9"}
lamp_rows = lamp_cap + lamp_glass + lamp_collar + ["elme"] * 31 + lamp_base
for y, row in enumerate(lamp_rows, start=78 - len(lamp_rows)):
    for x, pixel in enumerate(row, start=16 - len(row) // 2):
        lamp_pen.point((x, y), fill=lamp_palette[pixel])
        if pixel in glass_colors:
            glass_pen.point((x, y), fill=glass_colors[pixel])
lit_glass.save(Path(__file__).with_name("street_lamp_glass.png"))
lamp_pen.line((12, 79, 21, 79), fill=penumbra)
foot_shadow(lamp_pen, 11, 78, 11)

# The round cap, shaft and stepped base look the same from every direction.
for lamp_x in (64, 160, 256, 352):
    atlas.paste(lamp, (lamp_x, 0))

# Native flower and leaf clusters. Positions are local to the 32 px tile.
plant_colors = {
    "v": "#526d5e", "g": "#759577", "l": "#abc18b",
    "r": "#a35853", "p": "#dc7868", "t": "#f59a80",
    "w": "#fff1d5", "c": "#e7b36e", "o": "#736f59",
}
leaf = (
    "..vvv..", ".vllgvv", "vlllggv", "vgglggv", ".vgggv.", "..vvv..",
)
red_cluster = (
    "..rrr....", ".rttprrr.", "rttcppptr", "rpppttptr",
    ".rrptcppr", ".rpppprr.", "..rrrr...",
)
daisy = ("..oo..", ".owwoo", "owwcwo", "owcwwo", ".owwo.", "..oo..")
shell = (".wcw.", "wwcww", ".wcw.", "..w..")


def plant_stamp(pen, x, y, rows):
    for dy, row in enumerate(rows):
        for dx, color in enumerate(row):
            if color != ".":
                pen.point((x + dx, y + dy), fill=plant_colors[color])


def flower_box(heading, leaf_positions, flowers):
    sprite = Image.new("RGBA", (32, 32))
    pen = ImageDraw.Draw(sprite)
    side = heading in ("left", "right")
    # A 30 px long rim projects to 18 px of map depth after a quarter turn.
    left, right, far_rim, near_rim = (8, 23, 1, 19) if side else (1, 30, 11, 16)
    clay_edge, clay, shade = "#916a58", "#dfa184", "#be816a"
    rim = "#f3c09a"

    planter_shadow(pen, left + 3, right - 6, near_rim + 12)
    for x in (left + 3, right - 6):
        pen.rectangle((x, near_rim + 9, x + 3, near_rim + 11), fill=clay_edge)
        pen.line((x + 1, near_rim + 10, x + 2, near_rim + 10), fill=shade)

    # A recessed planting bed above the tapered terracotta face.
    pen.rounded_rectangle((left, far_rim, right, near_rim + 1), radius=1, fill=clay_edge)
    pen.rectangle((left + 1, far_rim + 1, right - 1, near_rim), fill=rim)
    pen.rectangle((left + 2, far_rim + 2, right - 2, near_rim), fill=plant_colors["v"])
    # Inset the fill from the same stair steps as the outline on both sides.
    for row, inset in enumerate((1, 1, 2, 2, 2, 2), start=near_rim + 3):
        pen.line((left + inset, row, right - inset, row), fill=clay_edge)
        pen.line((left + inset + 1, row, right - inset - 1, row), fill=clay)
    pen.line((left + 4, near_rim + 8, right - 3, near_rim + 8), fill=shade)
    pen.line((left + 3, near_rim + 9, right - 3, near_rim + 9), fill=clay_edge)
    if heading == "front":
        plant_stamp(pen, 13, 20, shell)

    for x, y in leaf_positions:
        plant_stamp(pen, x, y, leaf)
    for x, y, rows in flowers:
        plant_stamp(pen, x, y, rows)

    # The near lip crosses the foliage and hides the bottom of the stems.
    pen.rectangle((left, near_rim, right, near_rim + 2), fill=clay_edge)
    pen.line((left + 1, near_rim, right - 1, near_rim), fill=rim)
    pen.line((left + 1, near_rim + 1, right - 1, near_rim + 1), fill=clay)
    return sprite


# Rotate the plants with the box. Draw overlapping blooms from far to near.
planter_poses = [
    ("front", (0, 32), [(4, 8), (11, 9), (18, 9), (23, 10), (8, 11), (15, 11)],
     [(5, 3, red_cluster), (12, 7, red_cluster), (23, 6, daisy), (20, 10, daisy)]),
    ("back", (96, 32), [(4, 9), (11, 8), (22, 8), (16, 10), (7, 11), (21, 11)],
     [(19, 3, red_cluster), (13, 7, red_cluster), (6, 6, daisy), (9, 10, daisy)]),
    ("left", (192, 64), [(10, 4), (14, 7), (10, 9), (15, 13), (10, 14)],
     [(10, 0, red_cluster), (13, 5, red_cluster), (10, 10, daisy), (15, 13, daisy)]),
    ("right", (288, 64), [(10, 3), (14, 5), (10, 9), (15, 12), (11, 14)],
     [(11, 1, daisy), (16, 4, daisy), (10, 8, red_cluster), (13, 12, red_cluster)]),
]
for heading, origin, leaves, blooms in planter_poses:
    atlas.paste(flower_box(heading, leaves, blooms), origin)

atlas.save(Path(__file__).with_name("street_props.png"))
