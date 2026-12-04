"""Orchard Lane's expanded stucco garage. Existing gable and coach lamps."""

from pathlib import Path
from garage_art import Garage

a = Garage(Path(__file__).parent, "SingleGarage", 120, 106, 82, 48)
a.shell("#b1ac9b", "#7e8376", "#b7aa8b", "#999782", "#c4b394", "#686452")
a.roller("#748774", "#536858", "#a1ae95", 6)
w, d = a.w, a.d
p = a.front
for l, r in [(-w, -a.gate), (a.gate, w)]:
    p.rect(l, -51, r, 0, "#d2bc97", "#6a604e")
    p.rect(l + 1, -48, l + 3, -8, "#e9d6b1")
    p.rect(r - 3, -48, r - 1, -8, "#b29c7d")
    p.rect(l, -8, r, 0, "#b5ab98", "#837b6a")
    p.line([(l + 1, -7), (r - 1, -7)], "#d4c8b0")
    x = (l + r) // 2
    p.poly([(x - 4, -37), (x, -41), (x + 4, -37)], "#7e7059", "#514b40")
    p.rect(x - 3, -36, x + 3, -29, "#c79559", "#665740")
    a.glass.rect(x - 1, -36, x + 1, -31, "#f2c685")
r = a.roof
r.poly([(-w, -51), (0, -80), (w, -51), (w, -47), (-w, -47)], "#dfcbaa", "#82755e")
for y in (-63, -57, -51):
    span = int((y + 80) * 1.94) - 4
    r.line([(-span, y), (span, y)], "#baa789")
r.rect(-9, -67, 9, -55, "#e2ceab", "#93846b")
r.rect(-7, -65, 7, -57, "#737664")
for y in (-63, -60, -57):
    r.line([(-6, y), (6, y)], "#a7ac93")
s = w + 3
for side, fill in [(-1, "#b3b1a4"), (1, "#91968d")]:
    r.poly([(0, -80 - d), (side * s, -51 - d), (side * s, -51), (0, -80)], fill, "#575952")
    for y in range(-80 - d + 8, -80, 14):
        r.line([(side * 2, y), (side * (s - 1), y + 28)], "#96988d" if side < 0 else "#787f77")
        r.line([(side * 2, y + 1), (side * (s - 1), y + 29)], "#c7c6b6" if side < 0 else "#a7ac9f")
r.rect(-2, -80 - d, 2, -80, "#c6c1af", "#7b7c71")
r.line([(0, -79 - d), (0, -81)], "#e3dac3")
r.poly([(-s, -52), (0, -81), (s, -52), (s, -47), (0, -76), (-s, -47)], "#d4c1a2", "#6d6455")
r.line([(-s + 1, -51), (0, -79), (s - 1, -51)], "#eee0c3")
a.props.append(("RepairWorkbench", "res://street_props/yard_life/RepairWorkbench.tscn", 27, -92))
a.foot("CaseFoot", -47, -99, -13, -90)
a.save(case_parent=".", case_position=(-30, -90), case_frame=1)
