"""Draw the phone badges at 48 native pixels. Reference: art/app_icons_concept.png."""
from math import cos, pi, sin
from pathlib import Path
from PIL import Image, ImageDraw

SIZE = 48
CREAM = "#fff4df"
icons = []


def badge(base, highlight):
    icon = Image.new("RGBA", (SIZE, SIZE))
    draw = ImageDraw.Draw(icon)
    draw.ellipse((0, 0, SIZE - 1, SIZE - 1), fill=base)
    draw.arc((2, 2, 45, 45), 211, 280, fill=highlight, width=1)
    icons.append(icon)
    return draw


# Chat bubble: the rim and the open tail share one continuous stroke.
d = badge("#318d9d", "#60bcbb")
d.ellipse((7, 7, 40, 37), fill=CREAM)
d.polygon([(24, 34), (35, 30), (37, 41)], fill=CREAM)
d.ellipse((11, 11, 36, 33), fill="#318d9d")
d.polygon([(26, 31), (32, 29), (33, 35)], fill="#318d9d")
for x in (15, 22, 29):
    d.ellipse((x, 20, x + 3, 23), fill=CREAM)

# Snapmatic: keep clear space between the heart and the four focus brackets.
d = badge("#d58a46", "#f6c16e")
for x, y, dx, dy in [(10, 10, 1, 1), (37, 10, -1, 1),
                      (10, 37, 1, -1), (37, 37, -1, -1)]:
    d.line([(x + dx * 8, y), (x, y), (x, y + dy * 8)], fill=CREAM, width=3)
d.ellipse((14, 16, 24, 26), fill=CREAM)
d.ellipse((23, 16, 33, 26), fill=CREAM)
d.polygon([(14, 22), (33, 22), (31, 26), (24, 33), (17, 27)], fill=CREAM)

d = badge("#353058", "#665988")
for y, end, color in [(12, 30, "#ee729d"), (21, 39, "#66d3c7"), (30, 34, "#ad89d8")]:
    d.rounded_rectangle((8, y, end, y + 5), radius=3, fill=color)

# Scanner: tapered petals with a small opening around the hub.
d = badge("#589da7", "#86c5c5")
for start, end, color in [(-72, 14, "#66bda7"), (15, 90, "#c283a8"), (91, 165, "#9b8bb8")]:
    d.pieslice((0, 0, 47, 47), start, end, fill=color)


def petal_point(angle, radius, offset):
    return (round(23.5 + radius * cos(angle) - offset * sin(angle)),
            round(23.5 + radius * sin(angle) + offset * cos(angle)))


for i in range(6):
    angle = -pi / 2 + i * pi / 3
    profile = [(3, 0), (8, 2.1), (13, 2.6), (18, 0), (12, -2.5), (7, -1.7)]
    d.polygon([petal_point(angle, r, w) for r, w in profile], fill=CREAM)

d = badge("#704aa4", "#a27abb")
d.ellipse((16, 17, 39, 39), outline=CREAM, width=5)
d.rounded_rectangle((16, 8, 21, 37), radius=1, fill=CREAM)
for y in (20, 27):
    d.rectangle((9, y, 18, y + 2), fill=CREAM)

# An open curved stroke and a separate pink stop form the RydeMe mark.
d = badge("#27293e", "#50516b")
d.polygon([(13, 29), (13, 24), (15, 18), (18, 14), (22, 11), (27, 9),
           (35, 9), (36, 10), (36, 14), (34, 16), (29, 16), (25, 17),
           (22, 19), (20, 22), (19, 25), (19, 29)], fill=CREAM)
d.ellipse((12, 33, 20, 41), fill="#df78a8")

d = badge("#72c6af", "#a3e0c9")
ink = "#183b3c"
d.rounded_rectangle((6, 18, 11, 21), radius=1, fill=ink)
d.rounded_rectangle((36, 18, 41, 21), radius=1, fill=ink)
d.polygon([(7, 25), (10, 21), (13, 13), (16, 10), (31, 10), (34, 12),
           (37, 20), (40, 24), (40, 34), (7, 34)], fill=ink)
d.polygon([(13, 20), (16, 14), (18, 13), (30, 13), (32, 15), (34, 20)], fill="#94dbbd")
for x in (10, 31):
    d.rounded_rectangle((x, 24, x + 6, 27), radius=1, fill=CREAM)
    d.rounded_rectangle((x, 32, x + 5, 37), radius=1, fill=ink)
d.line((20, 30, 27, 30), fill="#72c6af", width=2)

# The real-estate monogram has three open, nested rooflines.
d = badge("#332840", "#58415c")
for inset in (0, 4, 8):
    x = 8 + inset
    y = 7 + inset
    d.line([(x, 37), (x, y + 14), (x + 1, y + 10), (24, y),
            (38 - inset, y + 10), (39 - inset, y + 14), (39 - inset, 37)],
           fill="#eb78a4", width=2)

# Meituan takeaway bag. Reference: art/meituan_concept.png.
d = badge("#ffc839", "#ffe983")
brown = "#59361e"
d.rounded_rectangle((20, 9, 33, 24), radius=5, outline=brown, width=3)
d.polygon([(16, 18), (36, 18), (39, 35), (36, 38), (14, 38), (12, 35)], fill=brown)
d.line([(21, 27), (23, 30), (28, 31), (33, 27)], fill="#ffda68", width=2)
d.rectangle((6, 21, 13, 23), fill=brown)
d.rectangle((4, 28, 10, 30), fill=brown)

atlas = Image.new("RGBA", (SIZE * len(icons), SIZE))
for index, icon in enumerate(icons):
    atlas.paste(icon, (index * SIZE, 0))
atlas.save(Path(__file__).with_name("app_icons.png"))
