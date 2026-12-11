"""Street elevations for the neighborhood Apex branches. Run with the branch key."""

import argparse
import sys
from math import cos, sin, tau
from draw_apex import HERE, build, Facade, DARK, LIGHT, STEEL, wheel_window
from urban_pixel import pixel_lettering


def standing_roof(b, panel, joint, glint, spacing):
    b.face([(-100, -62, 98), (100, -62, 98), (100, 49, 76), (-100, 49, 76)], panel, DARK)
    for x in range(-92, 98, spacing):
        b.line([(x, -60, 98), (x, 47, 76)], joint)
        b.line([(x + 1, -60, 98), (x + 1, 47, 76)], glint)
    b.line([(-99, 49, 77), (99, 49, 77)], glint, 2)
    b.line([(-99, 49, 75), (99, 49, 75)], DARK)


def monitor(b, left, right):
    box = (left, -56, right, -35)
    b.box(box, 96, 109, "#d6cab5", "#69868a", DARK)
    f = Facade(b, box)
    f.rect(2, 97, f.width - 2, 106, "#729892", "#4a6664")
    for x in range(8, f.width - 8, 19):
        f.line(x, 98, x + 4, 104, "#abc2ac")
        f.line(x + 8, 97, x + 8, 105, "#526d6b")
    f.line(0, 108, f.width, 108, LIGHT, 2)


def ridge_roof(b):
    standing_roof(b, "#c4b6a0", "#a69a88", "#ded1b6", 16)
    monitor(b, -84, -15)
    monitor(b, 14, 83)


def sign(f, outline, fill, trim, symbol):
    cx, cy = f.point(146, 65)
    p = f.pen
    for dx in (-31, 27):
        p.rectangle((cx + dx, cy - 17, cx + dx + 3, cy - 7), "#9e9c8e", DARK)
    p.polygon([(cx + x, cy + y) for x, y in outline], fill, trim)
    symbol(p, cx - 29, cy)
    # Hand-drawn APEX capitals retain the italic stroke and open counters.
    for i, rows in enumerate(
        ((14, 17, 31, 17, 17), (30, 17, 30, 16, 16), (31, 16, 30, 16, 31), (17, 10, 4, 10, 17))
    ):
        for j, mask in enumerate(rows):
            for k in range(5):
                if mask & (16 >> k):
                    x, y = cx - 16 + i * 12 + k * 2 + (4 - j) // 2, cy - 8 + j * 2
                    p.rectangle((x, y, x + 1, y + 1), LIGHT)
    pixel_lettering(p, cx - 5, cy + 4, "CUSTOMS", trim)


def peaks(p, x, y):
    p.polygon(
        [
            (x - 9, y + 4),
            (x - 2, y - 5),
            (x + 1, y - 2),
            (x + 5, y - 7),
            (x + 12, y + 3),
            (x + 5, y - 1),
            (x + 2, y + 3),
            (x - 2, y),
            (x - 6, y + 4),
        ],
        LIGHT,
    )


def ridge_sign(f):
    sign(
        f,
        [(-44, -6), (-38, -13), (37, -13), (43, -7), (43, 7), (38, 12), (-38, 12), (-44, 6)],
        "#365953",
        "#c9bfa3",
        peaks,
    )


def ridge_display(f):
    wheel_window(f)
    x, y = f.point(120, 27)
    p = f.pen
    p.ellipse((x - 7, y - 7, x + 7, y + 7), "#52635e")
    for i in range(8):
        angle = tau * i / 8
        p.line((x, y, x + round(7 * cos(angle)), y + round(7 * sin(angle))), "#d6d3bf", 2)
    p.rectangle((x - 1, y - 1, x + 1, y + 1), "#91998c")


def central_roof(b):
    standing_roof(b, "#a66f66", "#975f59", "#bc8271", 46)
    monitor(b, -84, 84)
    for h, color in [(82, "#efd9b6"), (80, "#bda373"), (78, "#d9bd8b"), (75, "#736559")]:
        b.line([(-99, 49, h), (99, 49, h)], color, 2)


def flag(p, x, y):
    for row in range(3):
        for col in range(4):
            if (row + col) % 2 == 0:
                a, b = x - 8 + col * 4 + (2 - row), y - 5 + row * 4
                p.rectangle((a, b, a + 3, b + 3), LIGHT)


def central_sign(f):
    sign(
        f,
        [
            (-44, -5),
            (-40, -5),
            (-40, -11),
            (-34, -11),
            (-34, -14),
            (34, -14),
            (34, -11),
            (40, -11),
            (40, -5),
            (43, -5),
            (43, 6),
            (39, 6),
            (39, 11),
            (-39, 11),
            (-39, 6),
            (-44, 6),
        ],
        "#78464a",
        "#ddc097",
        flag,
    )


def central_display(f):
    f.rect(104, 6, 156, 49, "#d9c4a7", DARK)
    f.rect(107, 9, 153, 46, "#697e7d", "#465e5e")
    p = f.pen
    for at, r in ((121, 10), (143, 7)):
        x, y = f.point(at, 20 + r // 2)
        p.rectangle((x - r, y + r - 1, x + r, y + r + 2), "#af9880", DARK)
        p.ellipse((x - r, y - r, x + r, y + r), "#c8c8b7", "#525e5b")
        p.ellipse((x - 3, y - 3, x + 3, y + 3), "#686e64", DARK)
        for i in range(8):
            a = tau * i / 8
            p.point((x + round((r - 3) * cos(a)), y + round((r - 3) * sin(a))), DARK)
        p.polygon(
            [
                (x + r - 4, y - r),
                (x + r - 1, y - r + 1),
                (x + r + 1, y - 2),
                (x + r - 2, y + 1),
                (x + r - 5, y - 4),
            ],
            "#b97058",
            "#824b40",
        )
    f.line(134, 9, 134, 46, "#a79d8c", 2)


def lagoon_roof(b):
    standing_roof(b, "#b2bbac", "#889a90", "#d6d7bd", 20)
    vent = (21, -57, 79, -37)
    b.box(vent, 99, 112, "#d5cbbb", "#648880", DARK)
    f = Facade(b, vent)
    for h in (101, 105, 109):
        f.line(3, h, f.width - 3, h, "#436b66", 2)
    for x in (20, 38):
        f.line(x, 100, x, 110, "#94a79a", 2)


def breakers(p, x, y):
    for dy in (-3, 2):
        p.line(
            [
                (x - 8, y + dy + 2),
                (x - 3, y + dy - 1),
                (x, y + dy - 1),
                (x + 3, y + dy + 1),
                (x + 6, y + dy + 1),
                (x + 10, y + dy - 2),
            ],
            LIGHT,
            2,
        )


def lagoon_sign(f):
    sign(
        f,
        [
            (-44, -4),
            (-42, -9),
            (-37, -12),
            (36, -12),
            (41, -9),
            (44, -4),
            (44, 5),
            (41, 9),
            (36, 12),
            (-37, 12),
            (-42, 9),
            (-44, 5),
        ],
        "#385d70",
        "#c6c8a8",
        breakers,
    )


def lagoon_display(f):
    f.rect(104, 6, 156, 48, STEEL, DARK)
    f.rect(107, 9, 153, 46, "#607c76", "#405958")
    for x, bright in ((119, "#d99167"), (142, "#e1ca90")):
        f.rect(x - 6, 10, x + 6, 15, "#ad9980", DARK)
        f.rect(x - 2, 16, x + 2, 37, STEEL, DARK)
        for h in range(18, 35, 4):
            f.line(x - 4, h, x + 4, h + 2, "#574e45", 3)
            f.line(x - 4, h + 1, x + 4, h + 3, bright, 2)
    f.line(131, 9, 131, 45, "#9eac98", 2)
    f.awning(103, 156, 47, "#568a80")


def harbor_roof(b):
    standing_roof(b, "#747e88", "#596570", "#90989c", 14)
    monitor(b, 6, 80)
    for x in (-65, -31):
        u, v = b.project(x, -19, 95)
        p = b.pen
        p.rectangle((u - 9, v - 2, u + 9, v + 4), "#939592", "#4f5b5f")
        p.rectangle((u - 5, v - 14, u + 5, v), "#9d9e94", "#49575c")
        p.line((u - 4, v - 8, u + 4, v - 8), "#536165", 2)
        p.polygon(
            [
                (u - 9, v - 13),
                (u - 9, v - 16),
                (u - 4, v - 21),
                (u + 2, v - 21),
                (u + 8, v - 16),
                (u + 8, v - 13),
            ],
            "#c4c1ab",
            "#4e5b60",
        )
        p.line((u - 7, v - 16, u - 4, v - 19), "#dfd5ba", 2)


def anchor(p, x, y):
    gold = "#dab074"
    p.ellipse((x - 2, y - 8, x + 2, y - 4), outline=gold, width=1)
    p.line((x, y - 4, x, y + 6), gold, 2)
    p.line((x - 4, y - 2, x + 4, y - 2), gold)
    p.line([(x - 8, y), (x - 6, y + 4), (x, y + 7), (x + 6, y + 4), (x + 8, y)], gold, 2)


def harbor_sign(f):
    sign(f, [(-44, -12), (43, -12), (43, 12), (-44, 12)], "#424f61", "#b9ac93", anchor)
    x, y = f.point(146, 65)
    for a in (-41, 40):
        for b in (-9, 9):
            f.pen.point((x + a, y + b), LIGHT)


def harbor_display(f):
    f.rect(104, 6, 156, 49, "#bbb4a9", DARK)
    f.rect(107, 9, 153, 46, "#65777a", "#495d60")
    p = f.pen
    for at, h in ((114, 30), (124, 30), (136, 21), (145, 21)):
        x, y = f.point(at, h)
        p.rectangle((x - 5, y + 4, x + 5, y + 6), "#a3937c", DARK)
        p.polygon(
            [(x - 4, y - 2), (x + 1, y - 7), (x + 6, y - 7), (x + 8, y - 4), (x + 4, y + 2)],
            "#bdc1b5",
            DARK,
        )
        p.ellipse((x - 5, y - 3, x + 4, y + 4), "#d5cdb9", DARK)
        p.ellipse((x - 3, y - 1, x + 2, y + 2), "#475455")
    f.line(131, 9, 131, 45, "#b0aa9c", 2)


BRANCHES = {
    "harbor": ("ApexHarbor", "#bd9874", "#a4856c", harbor_roof, harbor_sign, harbor_display),
    "lagoon": ("ApexLagoon", "#8eafa2", "#78998e", lagoon_roof, lagoon_sign, lagoon_display),
    "central": ("ApexCentral", "#d6c2a5", None, central_roof, central_sign, central_display),
    "ridge": ("ApexRidge", "#64867a", "#547467", ridge_roof, ridge_sign, ridge_display),
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("branch", choices=BRANCHES)
    key = parser.parse_args().branch
    name, wall, seam, roof, plate, window = BRANCHES[key]
    sys.path.insert(0, str(HERE.parents[1] / "world/main_island"))
    from build_garage_drives import drive_art, street_paving
    from customs_frontages import BRANCHES as sites

    origin = next(origin for family, _, origin, _ in sites if family == name)
    driveway = drive_art("civic_garage", origin[0] - 43, origin[1] + 40, 45, street_paving())
    build(name, key + "_", wall, seam, roof, plate, window, driveway)
