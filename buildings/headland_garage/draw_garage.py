"""Headland's stucco motor house, drawn at map scale from art/concept.png."""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "single_garage"))
from garage_art import Garage

a = Garage(here, "HeadlandGarage", 148, 122, 96, 52)
a.shell("#b8b3a3", "#8d9185", "#aba593", "#827d6f", "#d3bd9a", "#635e54")
a.roller("#4f766d", "#385b54", "#76968a", 6)
w, d, g = a.w, a.d, a.gate
# Repair shelves seen beneath the cutaway. Deep lip supports both enamel cans.
i = a.inside
for x, shade in [(-56, "#aa775b"), (-43, "#7f9689")]:
    i.rect(x, -d - 33, x + 9, -d - 20, shade, "#595c51")
    i.rect(x + 1, -d - 32, x + 8, -d - 30, "#d3c8ab")
i.rect(-61, -d - 19, -27, -d - 16, "#ac8766", "#655e51")
for x in (-55, -34):
    i.poly([(x, -d - 15), (x + 6, -d - 15), (x, -d - 9)], "#736851")
a.props.append(
    ("RepairWorkbench", "res://street_props/yard_life/RepairWorkbench.tscn", 32, -105)
)
p = a.front
for l, r in [(-w, -g), (g, w)]:
    p.rect(l, -71, r, 0, "#d9c0a0", "#786655")
    p.rect(l + 1, -12, r - 1, 0, "#baaa95", "#827666")
    p.line([(l + 2, -11), (r - 2, -11)], "#ded1b5")
    x = (l + r) // 2
    p.rect(x - 2, -44, x + 2, -38, "#956b4f", "#694d40")
    p.oval(x - 4, -38, x + 4, -31, "#e2b678", "#7d614b")
    p.poly(
        [(x - 6, -36), (x - 3, -41), (x + 2, -42), (x + 6, -36)], "#b98758", "#765641"
    )
    a.glass.rect(x - 2, -35, x + 2, -33, "#ffe0a1")
r = a.roof
edge, crest = "#786958", "#e2c9aa"
r.rect(-w, -d - 73, w, -59, "#aa9987", edge)
for x in range(-63, 66, 15):
    for y in range(-d - 60, -85, 18):
        dx = ((x + y) % 7) - 3
        r.line([(x + dx, y), (x + dx + 2, y)], "#b7a794")
r.rect(-w, -d - 78, w, -d - 71, "#cebaa0", edge)
r.line([(-w + 1, -d - 77), (w - 1, -d - 77)], "#f0dab6")
for x in (-w, w - 4):
    r.rect(x, -d - 78, x + 4, -74, crest, edge)
# Stepped coping rises around the wave enamel plate.
cornice = [
    (-w - 2, -76),
    (-35, -76),
    (-35, -80),
    (-23, -80),
    (-17, -86),
    (-12, -88),
    (12, -88),
    (17, -86),
    (23, -80),
    (35, -80),
    (35, -76),
    (w + 2, -76),
]
r.poly(cornice + [(w + 2, -52), (-w - 2, -52)], crest, edge)
r.line([(x, y + 2) for x, y in cornice], "#f4dfbf")
for y in (-66, -61):
    r.rect(-w + 1, y, w - 1, y + 1, "#71978a")
r.rect(-g - 2, -55, g + 2, -52, "#bb9e82", "#897360")
r.oval(-17, -78, 17, -59, "#547e71", "#445c51")
r.line([(-14, -73), (-10, -76), (6, -76)], "#9fb7a0")
r.poly(
    [
        (-12, -65),
        (-8, -68),
        (-5, -72),
        (-1, -73),
        (2, -71),
        (3, -69),
        (0, -70),
        (-2, -69),
        (-1, -67),
        (2, -66),
        (8, -68),
        (12, -67),
        (13, -65),
        (8, -66),
        (3, -64),
        (-2, -65),
        (-5, -67),
        (-9, -65),
    ],
    "#ecd5af",
)
a.save(case_parent=".", case_position=(-37, -108), case_frame=1)
