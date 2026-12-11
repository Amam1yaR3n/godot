"""Civic Road's former electrical depot, single-bay barrel roof and brick face."""

from math import sqrt
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "single_garage"))
from garage_art import Garage

a = Garage(here, "CivicGarage", 154, 120, 94, 51)
a.shell("#a9a59a", "#85887d", "#ad987c", "#817866", "#ae917b", "#635c51")
a.roller("#6d8191", "#4e626e", "#96a5a6", 6)
w, d, g = a.w, a.d, a.gate
# Back wall conduit and two service boxes within reach of the meter shelf.
i = a.inside
for x, h in [(-55, 0), (-30, 4)]:
    i.line([(x, -d - 47), (x, -d - 36 + h)], "#6e7166")
    i.line([(x + 1, -d - 47), (x + 1, -d - 36 + h)], "#bcb5a1")
    i.rect(x - 8, -d - 37 + h, x + 8, -d - 14 + h, "#858e81", "#535c53")
    i.rect(x - 5, -d - 34 + h, x + 5, -d - 26 + h, "#c1c4ac", "#6e796c")
    i.line([(x - 1, -d - 28 + h), (x + 2, -d - 31 + h)], "#555e54")
    i.rect(x + 4, -d - 22 + h, x + 5, -d - 19 + h, "#4e5b54")
a.props.append(
    ("RepairWorkbench", "res://street_props/yard_life/RepairWorkbench.tscn", -38, -103)
)
p = a.front
brick, edge, mortar = "#ae765e", "#715348", "#976e59"


def courses(layer, l, t, r, b):
    layer.rect(l, t, r, b, brick, edge)
    for j, y in enumerate(range(t + 3, b - 1, 7)):
        layer.line([(l + 1, y), (r - 1, y)], mortar)
        for x in range(l + 4 + 8 * (j % 2), r - 1, 16):
            layer.line([(x, y + 1), (x, min(b - 1, y + 6))], mortar)
            if x + 4 < r:
                layer.line([(x + 1, y + 1), (x + 4, y + 1)], "#ba8467")


for l, r in [(-w, -g), (g, w)]:
    courses(p, l, -60, r, 0)
    x = r - 3 if l < 0 else l
    p.rect(x, -51, x + 3, -1, "#83918d", "#5a645f")
    for y in (-45, -8):
        p.rect(x + 1, y, x + 2, y, "#b7beb0")
p.rect(56, -43, 66, -28, "#65625a", "#4d4b44")
p.rect(54, -43, 68, -40, "#777269", "#514b44")
a.glass.rect(58, -38, 64, -31, "#f8cb77")
a.glass.line([(61, -38), (61, -31)], "#946d45")
a.glass.line([(58, -35), (64, -35)], "#946d45")
r = a.roof
half = w + 2


def arch(x):
    return -57 - round(39 * sqrt(max(0, 1 - (x / half) ** 2)))


def rib(z):
    return [(x, arch(x) + z) for x in range(-half, half + 1)]


r.poly(rib(0) + [(w, -51), (-w, -51)], brick, edge)
for j, y in enumerate(range(-88, -53, 7)):
    visible = [x for x in range(-w, w + 1) if arch(x) + 3 < y]
    if visible:
        l, h = visible[0], visible[-1]
        r.line([(l, y), (h, y)], mortar)
        for x in range(l + 7 + j % 2 * 8, h - 2, 16):
            r.line([(x, y), (x, y + 4)], mortar)
r.poly(
    [
        (-g - 6, -51),
        (-g - 8, -56),
        (-g, -60),
        (g, -60),
        (g + 8, -56),
        (g + 6, -51),
        (g, -54),
        (-g, -54),
    ],
    "#c28c6b",
    edge,
)
for x in range(-g + 5, g, 8):
    r.line([(x, -59), (x, -55)], "#97684f")
# Broad bands describe the curved zinc surface; each metal hoop follows its arc.
bands = [
    (-half, -66, "#7f9099"),
    (-66, -38, "#a3afb0"),
    (-38, 16, "#91a0a5"),
    (16, 58, "#7d8d97"),
    (58, half, "#6c7c87"),
]
for l, h, color in bands:
    r.poly(
        [(x, arch(x) - d) for x in range(l, h + 1)]
        + [(x, arch(x)) for x in range(h, l - 1, -1)],
        color,
    )
for x in (-half, -62, -30, 19, 53, half):
    r.line([(x, arch(x) - d), (x, arch(x))], "#5f6d72")
for z in (-d, -80, -40, 0):
    r.poly(rib(z) + list(reversed(rib(z + 4))), "#a57b62", "#69594e")
    r.line(rib(z + 1), "#c39170")
    r.rect(-3, arch(0) + z - 1, 3, arch(0) + z + 4, "#af8265", "#73604e")
    r.rect(-1, arch(0) + z + 1, 0, arch(0) + z + 1, "#d1a27b")
r.poly(
    [(-11, -76), (0, -82), (11, -76), (11, -66), (0, -60), (-11, -66)],
    "#c9a665",
    "#77664d",
)
r.line([(-9, -75), (0, -80), (8, -76)], "#e9c789")
r.poly([(3, -77), (-5, -69), (-1, -69), (-3, -63), (5, -72), (1, -72)], "#625440")
a.save(case_parent=".", case_position=(37, -102), case_frame=2)
