"""Orchard Lane motor barn. All geometry is in native map pixels."""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "single_garage"))
from garage_art import Garage

a = Garage(here, "OrchardGarage", 144, 116, 88, 50)
a.shell("#b3a48b", "#8f8773", "#b29374", "#7b6958", "#9f856a", "#61564a")
a.roller("#d3c6ac", "#978e7b", "#e8dcc0", 7)
w, d, g = a.w, a.d, a.gate
i = a.inside
for x in range(-w + 8, w - 5, 9):
    i.line([(x, -d - 48), (x, -d - 8)], "#a28569")
i.rect(-w + 2, -d - 30, w - 2, -d - 27, "#876e54", "#73604f")
# Stacked slatted produce boxes sit on the back wall, off the parking track.
for x, y in [(-64, -d + 4), (-44, -d + 4), (-58, -d - 8)]:
    i.rect(x, y - 12, x + 18, y, "#c09b6b", "#6a5845")
    for offset in (4, 8):
        i.line([(x + 2, y - offset), (x + 16, y - offset)], "#937c58")
    i.rect(x + 6, y - 10, x + 12, y - 9, "#71614d")
a.foot("ProduceBoxes", -65, -d + 1, -24, -d + 6)
p = a.front
wood, edge = "#a2644e", "#62483e"
for l, r in [(-w, -g), (g, w)]:
    p.rect(l, -65, r, 0, wood, edge)
    for y in range(-61, -1, 8):
        p.line([(l + 1, y), (r - 1, y)], "#80513f")
        p.line([(l + 1, y + 1), (r - 1, y + 1)], "#ba795b")
    jamb = r - 5 if l < 0 else l
    p.rect(jamb, -54, jamb + 5, 0, "#b18a62", "#705944")
    p.rect(jamb - 1, -6, jamb + 6, 0, "#adaba0", "#736f62")
    post = l + 1 if l < 0 else r - 4
    p.rect(post, -63, post + 3, -2, "#985f45", "#79513f")
x = -58
p.line(
    [
        (x + 4, -37),
        (x + 4, -44),
        (x + 2, -46),
        (x - 2, -46),
        (x - 4, -43),
        (x - 4, -39),
    ],
    "#494c43",
)
p.poly(
    [
        (x - 10, -33),
        (x - 8, -37),
        (x - 5, -40),
        (x - 2, -40),
        (x + 2, -35),
        (x + 2, -33),
    ],
    "#737966",
    "#424a40",
)
a.glass.rect(x - 8, -33, x, -32, "#ffdf9c")
r = a.roof
ridge, eave = -103, -65
r.poly([(-w, -65), (0, ridge), (w, -65), (w, -50), (-w, -50)], wood, edge)
for y in range(-92, -51, 7):
    half = min(w, round((y - ridge) * w / (eave - ridge)))
    r.line([(-half + 1, y), (half - 1, y)], "#80513f")
r.rect(-g - 5, -55, g + 5, -50, "#b48558", "#71533e")
r.oval(-6, -88, 6, -76, "#d6c4a3", "#785e49")
r.oval(-4, -86, 4, -78, "#746553")
for y in (-84, -81):
    r.line([(-3, y), (3, y)], "#b6a389")
# Pitched roof divided by a raised cap that runs back from the gable.
for side, base, dark, light in [
    (-1, "#959e80", "#717c65", "#b1b697"),
    (1, "#77846b", "#5b6958", "#919d7d"),
]:

    def slope(x):
        return ridge + round(abs(x) * (eave - ridge) / (w + 4))

    x = (w + 4) * side
    r.poly([(0, ridge - d), (x, eave - d), (x, eave), (0, ridge)], base, "#505c4f")
    for rib in (15, 34, 54, 72):
        rx = rib * side
        y = slope(rx)
        r.line([(rx, y - d + 2), (rx, y - 2)], dark)
        r.line([(rx + 1, y - d + 2), (rx + 1, y - 2)], light)
    r.poly([(0, ridge), (x, eave), (x, eave + 4), (0, ridge + 4)], "#9b805d", "#665942")
r.rect(-2, ridge - d, 2, ridge, "#abb294", "#66715b")
# Beveled fruit plaque, rivets and orange fruit icon.
r.poly(
    [
        (-19, -68),
        (18, -68),
        (22, -65),
        (22, -56),
        (18, -54),
        (-18, -54),
        (-22, -57),
        (-22, -65),
    ],
    "#d7b27e",
    "#785d44",
)
r.line([(-18, -67), (17, -67)], "#ecd096")
for x in (-18, 17):
    r.rect(x, -62, x + 1, -61, "#897451")
r.oval(-5, -64, 5, -55, "#ce8249", "#91613b")
r.line([(-3, -62), (-1, -63)], "#edba6b")
r.poly([(1, -64), (3, -67), (9, -67), (7, -64), (3, -63)], "#617750")
a.save(case_parent=".", case_position=(35, -100), case_frame=0)
