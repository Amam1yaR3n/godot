"""Beach Street's stepped stucco garage with a built-in board rack."""

from pathlib import Path
import sys
from PIL import ImageDraw

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "single_garage"))
from garage_art import Garage

a = Garage(here, "StrandGarage", 184, 116, 96, 49)
a.shell("#bcb1a1", "#89877c", "#c7b49d", "#a29787", "#ceb79c", "#796c60")
w, d, g, h = a.w, a.d, a.gate, a.h
a.roller("#567e7d", "#405f60", "#86a19a", 12)
panel = ImageDraw.Draw(a.shutter)
for y in range(4, h - 8, 12):
    for x in (5, 35, 65):
        panel.rectangle((x, y, x + 25, y + 5), fill="#648786", outline="#4b6d6c")
        panel.line((x + 1, y + 5, x + 24, y + 5), fill="#78968d")
# Parapet in front of a flat roof with coping, roof seams and a single louvered vent.
r = a.roof
r.rect(-w, -d - 64, w, -55, "#d7c8ad", "#776e61")
r.rect(-w + 4, -d - 60, w - 4, -60, "#a29d90", "#817c71")
r.rect(-w + 7, -d - 55, w - 7, -64, "#aba597")
for yy in range(-d - 31, -63, 34):
    r.line([(-w + 7, yy), (w - 7, yy)], "#9a968a")
r.poly([(35, -d - 28), (60, -d - 28), (66, -d - 23), (39, -d - 23)], "#908d7f")
r.rect(30, -d - 42, 57, -d - 26, "#aaa99a", "#6e7369")
r.rect(33, -d - 37, 54, -d - 29, "#707b73", "#73786b")
for yy in (-d - 35, -d - 32):
    r.line([(34, yy), (53, yy)], "#9fa79a")
r.rect(28, -d - 47, 59, -d - 40, "#d0c9b3", "#838579")
r.line([(30, -d - 46), (57, -d - 46)], "#e0d7c1")
# The stepped crown has a continuous cream coping and three relief fins.
steps = [
    (-94, -62),
    (-61, -62),
    (-61, -68),
    (-39, -68),
    (-39, -74),
    (-22, -74),
    (-22, -80),
    (22, -80),
    (22, -74),
    (39, -74),
    (39, -68),
    (61, -68),
    (61, -62),
    (94, -62),
]
r.poly(steps + [(94, -h), (-94, -h)], "#d6a38d", "#826d60")
r.poly(steps + [(x, y + 4) for x, y in reversed(steps)], "#e7d4b8", "#988470")
r.line([(x, y + 1) for x, y in steps], "#f1dfbe")
for x in (-9, -1, 7):
    r.rect(x, -72, x + 3, -54, "#c4957e", "#ac8976")
    r.rect(x, -73, x + 2, -55, "#ead5b3")
for left, right in [(-92, -26), (26, 92)]:
    r.rect(left, -57, right, -54, "#e5cdb0", "#ab8f7c")
    r.line([(left + 1, -57), (right - 1, -57)], "#f4dec0")
p = a.front
for left, right in [(-w, -g), (g, w)]:
    p.rect(left, -51, right, 0, "#d6a48c", "#82695e")
    p.rect(left + 1, -48, left + 3, -8, "#e7ba9e")
    p.rect(right - 3, -48, right - 1, -7, "#c48f7b")
    p.rect(left, -8, right, 0, "#ad9788", "#837466")
    p.line([(left + 1, -7), (right - 1, -7)], "#c9b7a2")
    x = left + 11 if left < 0 else left + 9
    p.rect(x - 3, -40, x + 4, -26, "#a0967f", "#665e55")
    p.rect(x - 4, -41, x + 5, -39, "#81857b", "#615f56")
    p.rect(x - 4, -28, x + 5, -26, "#7a8078", "#615f56")
    a.glass.rect(x - 2, -38, x + 3, -30, "#f2c995")
for yy in (-44, -34, -24):
    p.rect(71, yy, 81, yy + 9, "#95a8a3", "#998d7d")
    p.line([(72, yy + 1), (79, yy + 1)], "#c0c7b8")
    p.poly([(73, yy + 2), (78, yy + 2), (73, yy + 7)], "#acbfb4")
    p.line([(72, yy + 8), (80, yy + 8)], "#d8c0a6")
# Set the rack in the rear left corner, clear of both the car and its doors.
rack = a.layer("BoardRack", -d + 16)
x, y = -52, -d + 16
for dx in (-19, 19):
    rack.rect(x + dx - 2, y - 32, x + dx + 2, y, "#a37c59", "#715c49")
rack.rect(x - 22, y - 24, x + 22, y - 21, "#b5946b", "#78644e")
rack.rect(x - 22, y - 9, x + 22, y - 6, "#b5946b", "#78644e")


def board(cx, height, base):
    nose = y - height
    points = [
        (cx, nose),
        (cx + 4, nose + 4),
        (cx + 7, nose + 13),
        (cx + 7, y - 14),
        (cx + 4, y - 4),
        (cx - 4, y - 4),
        (cx - 7, y - 13),
        (cx - 6, nose + 12),
        (cx - 3, nose + 4),
    ]
    rack.poly(points, base, "#826e58")
    return nose


cx = x - 9
nose = board(cx, 51, "#d8c5a2")
rack.poly([(cx - 5, y - 18), (cx + 6, y - 31), (cx + 6, y - 24), (cx - 5, y - 11)], "#729b94")
rack.line([(cx - 2, nose + 6), (cx - 4, nose + 15), (cx - 4, y - 21)], "#e9d6b4")
cx = x + 10
nose = board(cx, 40, "#deb98b")
rack.rect(cx - 1, nose + 4, cx + 1, y - 5, "#b37864")
rack.rect(x - 20, y - 5, x + 20, y - 2, "#b68e63", "#77624c")
a.foot("RackFoot", -74, y - 8, -29, y)
# Powder-coated drawer cabinet: lid overhang, recessed pulls, small rubber feet.
cab = a.layer("DrawerChest", -d + 15)
x, y = 49, -d + 15
for dx in (-16, 14):
    cab.rect(x + dx, y - 5, x + dx + 4, y, "#6d695c", "#56574d")
cab.rect(x - 20, y - 30, x + 20, y - 4, "#b47760", "#775b50")
cab.rect(x - 21, y - 33, x + 21, y - 29, "#c99174", "#856a57")
cab.line([(x - 19, y - 32), (x + 19, y - 32)], "#d8ab88")
for yy in (y - 27, y - 20, y - 13):
    cab.rect(x - 17, yy, x + 17, yy + 5, "#c3896e", "#996b57")
    cab.line([(x - 4, yy + 2), (x + 4, yy + 2)], "#dbc5a1")
a.foot("ChestFoot", x - 20, y - 10, x + 20, y)
a.save(case_parent="DrawerChest", case_position=(49, -32), case_frame=2)
