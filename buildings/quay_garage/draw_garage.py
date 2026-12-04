"""Harbor Road sawtooth motor shed: zinc roof, corrugated brick-red siding."""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "single_garage"))
from garage_art import Garage

a = Garage(here, "QuayGarage", 154, 132, 94, 53)
a.shell("#afa893", "#848779", "#aa846c", "#827767", "#a9947e", "#615b50")
a.roller("#75858a", "#4e6064", "#a3afb0", 7)
w, d, g, h = a.w, a.d, a.gate, a.h
i = a.inside
for x in range(-w + 8, w - 3, 12):
    i.rect(x, -d - h + 2, x + 1, -d - 7, "#977662")
i.rect(-w + 2, -d - 29, w - 2, -d - 26, "#92775f", "#776651")
# Ring with four canvas bands, its actual opening exposes the corrugated wall.
ring = a.layer("LifeRing", -d + 2)
x, y = -43, -d - 29
ring.oval(x - 13, y - 13, x + 13, y + 13, "#ad5c44", "#6b4d40")
for start in (30, 120, 210, 300):
    box = (x - 12 + ring.ox, y - 12 + ring.oy, x + 12 + ring.ox, y + 12 + ring.oy)
    ring.draw.pieslice(box, start, start + 29, fill="#ded1ad")
ring.oval(x - 7, y - 7, x + 7, y + 7, (0, 0, 0, 0), "#7d5e4e")
ring.line(
    [(x - 11, y + 8), (x - 9, y + 16), (x - 4, y + 19), (x + 4, y + 19), (x + 9, y + 15), (x + 11, y + 8)],
    "#bca179",
)
# Locked trunk, supported by the work shelf rather than suspended on the wall.
x, y = 32, -d + 15
box = a.layer("TrunkStand", y)
for dx in (-24, 22):
    box.rect(x + dx, y - 10, x + dx + 3, y, "#766351", "#5d5549")
box.rect(x - 26, y - 14, x + 26, y - 9, "#aa8865", "#675b4c")
a.foot("TrunkStand", x - 26, y - 10, x + 26, y)
p = a.front
for l, r in [(-w, -g), (g, w)]:
    p.rect(l, -65, r, 0, "#a16c55", "#654d43")
    for col in range(l + 3, r - 2, 6):
        p.line([(col, -61), (col, -2)], "#855d50")
        p.line([(col + 1, -61), (col + 1, -2)], "#b77e60")
    outer = l if l < 0 else r - 5
    p.rect(outer, -65, outer + 5, 0, "#707c78", "#495451")
    p.rect(outer, -7, outer + 6, 0, "#808986", "#505952")
    x = (l + r) // 2
    p.rect(x - 4, -43, x + 4, -33, "#bdae83", "#535349")
    p.rect(x - 5, -44, x + 5, -42, "#6a7062", "#51574f")
    a.glass.rect(x - 2, -40, x + 2, -36, "#efc383")
r = a.roof
r.rect(-w, -66, w, -h, "#9b6c57", "#654f45")
for x in range(-w + 5, w, 7):
    r.line([(x, -64), (x, -h - 2)], "#865e50")
r.rect(-g - 3, -h - 3, g + 3, -h, "#81908b", "#505b56")
# The monitor is raised above the rear slope and faces the camera.
r.rect(-w - 2, -d - 79, w + 2, -65, "#87938e", "#505b58")
r.rect(-w - 1, -d - 83, w + 1, -d - 54, "#927859", "#5b5f54")
for x in range(-w + 3, w - 6, 18):
    r.rect(x, -d - 80, x + 14, -d - 58, "#c5ad7e", "#7e7964")
    r.poly([(x + 1, -d - 78), (x + 10, -d - 78), (x + 1, -d - 68)], "#d9c394")
r.rect(-w - 3, -d - 85, w + 3, -d - 81, "#888b78", "#555d54")
r.rect(-w - 3, -d - 58, w + 3, -64, "#88958e", "#4e5c58")
for x in range(-w + 5, w, 12):
    r.line([(x, -d - 56), (x, -66)], "#697b74")
    r.line([(x + 1, -d - 56), (x + 1, -66)], "#a8b2a3")
for y in (-d - 14, -d + 29):
    r.line([(-w - 2, y), (w + 2, y)], "#76877e")
r.rect(-w - 4, -66, w + 4, -61, "#697973", "#4d5954")
r.line([(-w - 2, -65), (w + 2, -65)], "#a2aca0")
a.save(case_parent="TrunkStand", case_position=(32, -14), case_frame=0)
