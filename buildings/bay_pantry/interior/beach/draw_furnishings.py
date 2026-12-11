"""Native sprites for Beach Pantry. New silhouettes have individual references in art/.
Cabinet, basket, linen and packaged goods use the existing shop_fittings/art studies.
Coordinate origins are the upper left of each individual sprite, including sorting layers.
"""

from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "furnishings"
TEAL = "#406959"
GREEN = "#65947c"
LIGHT = "#9ab399"
EDGE = "#384c46"
DEEP = "#324e47"
WOOD = "#b5784e"
HONEY = "#d49f6a"
MAPLE = "#edc998"
JOIN = "#78543e"
BRASS = "#cc9c56"
GLINT = "#f1d397"
CREAM = "#eeddb9"
CORAL = "#bb6450"
RED = "#864b42"


def canvas(width, height):
    im = Image.new("RGBA", (width, height))
    return im, ImageDraw.Draw(im)


def postcard_boat():
    im, d = canvas(33, 54)
    hull = [
        (15, 0),
        (18, 0),
        (18, 2),
        (22, 6),
        (26, 12),
        (29, 19),
        (31, 27),
        (31, 41),
        (29, 47),
        (27, 50),
        (6, 50),
        (3, 46),
        (1, 38),
        (1, 26),
        (3, 18),
        (7, 10),
        (12, 4),
        (15, 2),
    ]
    d.polygon(hull, fill=TEAL, outline=EDGE)
    d.line([(3, 37), (3, 26), (6, 17), (10, 10), (15, 5)], fill=LIGHT)
    d.polygon(
        [
            (16, 4),
            (22, 11),
            (26, 18),
            (28, 26),
            (28, 40),
            (26, 46),
            (7, 46),
            (5, 39),
            (5, 26),
            (8, 17),
            (12, 10),
        ],
        fill=WOOD,
        outline=JOIN,
    )
    for x, top in [(10, 17), (15, 8), (20, 12), (25, 19)]:
        d.line((x, top, x, 45), fill="#9d6649")
        d.line((x + 1, top + 2, x + 1, 44), fill="#c38c60")
    d.line((12, 13, 21, 13), fill=MAPLE)
    d.rectangle((15, 0, 18, 2), fill=GLINT, outline=JOIN)
    for y in (28, 43):
        d.rectangle((6, y, 27, y + 2), fill=HONEY, outline=JOIN)
        d.line((8, y, 25, y), fill=MAPLE)
    for x in (6, 23):
        d.rectangle((x, 48, x + 3, 51), fill=TEAL, outline=EDGE)
    d.polygon(
        [(4, 50), (28, 50), (31, 52), (31, 53), (1, 53), (1, 52)],
        fill=HONEY,
        outline=JOIN,
    )
    im.save(OUT / "postcard_boat.png")
    im, d = canvas(33, 54)
    for y in (26, 41):
        d.line((5, y + 1, 28, y + 1), fill=JOIN)
        d.line((6, y, 27, y), fill=BRASS)
        for x in (5, 27):
            d.rectangle((x, y - 1, x + 1, y + 2), fill=BRASS)
            d.point((x, y - 1), fill=GLINT)
    im.save(OUT / "postcard_rails.png")


def postcard(name, sky, water, motif):
    im, d = canvas(10, 9)
    d.rectangle((0, 0, 9, 8), fill=CREAM, outline="#84755c")
    d.rectangle((1, 1, 8, 6), fill=sky)
    d.rectangle((1, 5, 8, 6), fill=water)
    if motif == "sail":
        d.polygon([(2, 5), (5, 1), (5, 5)], fill="#fff0cf")
        d.line((6, 3, 7, 5), fill=CORAL)
        d.line((3, 6, 6, 6), fill=DEEP)
    else:
        d.polygon([(1, 5), (3, 3), (4, 4), (6, 4), (7, 5)], fill=TEAL)
        d.line((4, 2, 4, 4), fill=CREAM)
        d.point((4, 2), fill=RED)
        d.point((7, 2), fill=GLINT)
        d.line((5, 6, 8, 6), fill="#9ec4ae")
    im.save(OUT / (name + ".png"))


def beachwear():
    im, d = canvas(25, 15)
    d.ellipse((0, 4, 24, 14), fill="#dcb37b", outline=JOIN)
    d.arc((2, 5, 22, 12), 8, 170, fill=MAPLE)
    d.ellipse((5, 0, 19, 10), fill="#edc994", outline=JOIN)
    d.arc((7, 0, 17, 5), 0, 155, fill="#c09362")
    d.line((9, 2, 13, 1), fill="#f4d8a1")
    d.arc((5, 2, 19, 10), 0, 173, fill=RED, width=2)
    d.arc((6, 2, 18, 9), 3, 145, fill=CORAL)
    d.polygon(
        [(4, 6), (7, 7), (9, 5), (10, 5), (10, 9), (8, 9), (6, 11), (4, 11)],
        fill=CORAL,
        outline=RED,
    )
    d.point((7, 8), fill=GLINT)
    im.save(OUT / "sun_hat.png")
    im, d = canvas(10, 17)
    d.polygon(
        [
            (1, 0),
            (8, 0),
            (8, 3),
            (7, 4),
            (8, 10),
            (9, 11),
            (9, 13),
            (7, 14),
            (7, 16),
            (2, 16),
            (2, 14),
            (0, 13),
            (0, 10),
            (2, 4),
            (1, 3),
        ],
        fill=CREAM,
        outline="#76634e",
    )
    d.line((2, 1, 7, 1), fill="#c9ae8a")
    d.line((2, 5, 2, 10), fill="#fff0cd")
    d.rectangle((4, 6, 6, 8), fill="#df9a46")
    for xy in [(5, 4), (2, 7), (8, 7)]:
        d.point(xy, fill=BRASS)
    d.line([(1, 12), (3, 12), (5, 10), (7, 10), (8, 11)], fill=TEAL)
    d.line((2, 13, 7, 13), fill="#83aa93")
    d.rectangle((2, 14, 7, 16), fill=CORAL, outline=RED)
    d.line((4, 15, 6, 15), fill="#de9474")
    im.save(OUT / "sun_lotion.png")
    for name, base, shade, pale in [
        ("sea_towel", "#80b4ac", "#4d7877", "#d4dfc2"),
        ("coral_towel", "#d78b73", "#985f56", "#f0cc9c"),
    ]:
        im, d = canvas(19, 8)
        d.polygon(
            [(2, 0), (16, 0), (18, 2), (18, 6), (16, 7), (1, 7), (0, 6), (0, 3)],
            fill=base,
            outline=shade,
        )
        for x in (4, 12):
            d.line([(x + 1, 1), (x, 3), (x, 4)], fill=pale)
            d.point((x, 5), fill=shade)
        d.line((2, 5, 15, 5), fill=shade)
        d.line((2, 6, 15, 6), fill=base)
        d.point((17, 4), fill=pale)
        im.save(OUT / (name + ".png"))


def paper_goods():
    # One packet, bottle, box or bag per sprite; repetitions are placed in the scene.
    for name, body, side, label in [
        ("oat_packet", "#cf9c66", "#9a6b46", "#f3dbad"),
        ("coffee_packet", "#789084", "#4a6a61", "#f0c98a"),
    ]:
        im, d = canvas(11, 15)
        d.polygon(
            [
                (1, 0),
                (9, 0),
                (9, 3),
                (10, 6),
                (10, 13),
                (8, 14),
                (1, 14),
                (0, 12),
                (0, 6),
                (2, 3),
            ],
            fill=body,
            outline=JOIN,
        )
        d.line((2, 1, 8, 1), fill=label)
        d.line((8, 5, 9, 12), fill=side)
        d.polygon([(1, 7), (6, 6), (7, 7), (7, 11), (2, 12)], fill=label)
        if name == "coffee_packet":
            d.ellipse((2, 7, 6, 11), fill=JOIN)
            d.line([(5, 8), (4, 9), (4, 10)], fill=HONEY)
        else:
            d.line((3, 11, 6, 7), fill=side)
            d.point((3, 8), fill=side)
            d.point((6, 10), fill=side)
        d.line((2, 13, 7, 13), fill=side)
        im.save(OUT / (name + ".png"))
    im, d = canvas(15, 8)
    d.polygon(
        [(2, 0), (13, 0), (14, 2), (14, 6), (12, 7), (0, 7), (0, 2)],
        fill="#c47c68",
        outline=RED,
    )
    d.line((2, 1, 12, 1), fill="#e7b491")
    d.rectangle((4, 2, 9, 6), fill=CREAM)
    d.line((5, 4, 8, 4), fill=GREEN)
    d.line((1, 6, 3, 6), fill="#ab6757")
    im.save(OUT / "soap_bar.png")
    im, d = canvas(11, 19)
    d.rectangle((3, 0, 8, 1), fill=EDGE)
    d.point((2, 1), fill=TEAL)
    d.line((6, 2, 6, 4), fill=JOIN)
    d.polygon(
        [
            (4, 4),
            (7, 4),
            (7, 6),
            (9, 7),
            (10, 9),
            (10, 17),
            (8, 18),
            (2, 18),
            (0, 16),
            (0, 9),
            (2, 7),
            (4, 6),
        ],
        fill=GREEN,
        outline=DEEP,
    )
    d.line((2, 9, 2, 15), fill="#a5c0a2")
    d.rectangle((3, 9, 8, 15), fill=CREAM)
    d.polygon([(6, 10), (8, 13), (7, 14), (5, 14), (4, 13)], fill=TEAL)
    d.point((6, 12), fill=LIGHT)
    d.line((3, 17, 8, 17), fill=TEAL)
    im.save(OUT / "soap_pump.png")
    im, d = canvas(17, 20)
    d.arc((4, 0, 12, 11), 180, 360, fill=JOIN, width=2)
    d.polygon(
        [(1, 6), (14, 6), (16, 9), (16, 18), (14, 19), (0, 19), (0, 8)],
        fill="#ddba82",
        outline=JOIN,
    )
    d.polygon([(13, 7), (15, 9), (15, 17), (13, 18)], fill="#b99062")
    d.line((2, 8, 11, 8), fill="#f1d39d")
    d.polygon([(4, 14), (7, 10), (7, 14)], fill=TEAL)
    d.polygon([(8, 11), (10, 14), (8, 14)], fill=CORAL)
    d.line([(3, 15), (5, 16), (9, 16), (11, 15)], fill=TEAL)
    im.save(OUT / "canvas_tote.png")


def wall_hutch(name, w, double):
    # The shelf surfaces meet the inherited merchandise anchors at -43, -25, -7.
    h = 68
    im, d = canvas(w, h)
    d.rectangle((3, 6, w - 4, h - 4), fill=TEAL, outline=EDGE)
    d.rectangle((5, 7, w - 6, 60), fill="#bd9069", outline=JOIN)
    for x in range(10, w - 6, 9):
        d.line((x, 8, x, 59), fill="#ad805e")
        d.line((x + 1, 9, x + 1, 59), fill="#c59a73")
    for y in (25, 43, 61):
        d.polygon(
            [(5, y - 5), (w - 7, y - 5), (w - 5, y), (3, y)], fill=HONEY, outline=JOIN
        )
        d.line((5, y - 1, w - 6, y - 1), fill=MAPLE)
        d.rectangle((4, y, w - 5, y + 2), fill=WOOD, outline=JOIN)
    d.rectangle((3, 64, w - 4, 66), fill=TEAL, outline=EDGE)
    for x in (2, w - 7):
        d.rectangle((x, 5, x + 4, 66), fill=GREEN, outline=DEEP)
        d.line((x + 1, 8, x + 1, 58), fill=LIGHT)
        for y in (5, 59):
            d.rectangle((x - 1, y, x + 5, y + 3), fill=GREEN, outline=DEEP)
            d.line((x, y + 1, x + 4, y + 1), fill=LIGHT)
        d.rectangle((x - 1, 63, x + 5, 67), fill=TEAL, outline=EDGE)
    if double:
        x = w // 2
        d.rectangle((x - 1, 5, x + 1, 65), fill=TEAL, outline=DEEP)
        d.point((x, 7), fill=LIGHT)
    d.polygon(
        [(3, 0), (w - 4, 0), (w - 1, 3), (w - 1, 5), (0, 5), (0, 3)],
        fill=GREEN,
        outline=EDGE,
    )
    d.line((3, 2, w - 5, 2), fill=LIGHT)
    d.line((2, 4, w - 3, 4), fill=TEAL)
    im.save(OUT / (name + ".png"))
    edge, d = canvas(w, h)
    bays = [w // 4, 3 * w // 4] if double else [w // 2]
    for y in (25, 43, 61):
        d.line((7, y + 1, w - 8, y + 1), fill=HONEY)
        for x in bays:
            d.rectangle((x - 4, y, x + 4, y + 3), fill=BRASS, outline=JOIN)
            d.line((x - 2, y + 1, x + 2, y + 1), fill=CREAM)
    edge.save(OUT / (name + "_lips.png"))


def island():
    im, d = canvas(60, 33)
    for x in (5, 50):
        d.rectangle((x, 7, x + 4, 28), fill=TEAL, outline=EDGE)
    d.polygon(
        [(5, 18), (53, 18), (57, 23), (57, 25), (2, 25), (2, 23)],
        fill=HONEY,
        outline=JOIN,
    )
    for x in range(8, 53, 7):
        d.line((x, 19, x - 1, 22), fill="#b2865c")
    d.line((5, 23, 54, 23), fill=MAPLE)
    d.rectangle((4, 25, 55, 27), fill=TEAL, outline=DEEP)
    for x in (2, 53):
        d.rectangle((x, 9, x + 4, 32), fill=GREEN, outline=EDGE)
        d.line((x + 1, 13, x + 1, 28), fill=LIGHT)
        d.line((x + 1, 30, x + 3, 30), fill=TEAL)
    d.polygon(
        [(4, 0), (55, 0), (59, 7), (59, 10), (57, 12), (2, 12), (0, 10), (0, 7)],
        fill=WOOD,
        outline=JOIN,
    )
    d.polygon([(4, 1), (54, 1), (57, 7), (2, 7)], fill="#ddb387")
    d.line((2, 8, 57, 8), fill=MAPLE)
    for x in (2, 53):
        d.line((x, 7, x + 3, 7), fill=BRASS)
        d.point((x + 1, 6), fill=GLINT)
    im.save(OUT / "market_island.png")


def cabinet(name, drawers):
    im, d = canvas(48, 32)
    d.rectangle((2, 7, 45, 30), fill=TEAL, outline=EDGE)
    d.rectangle((4, 28, 43, 31), fill=DEEP, outline=EDGE)
    if drawers:
        for y in (10, 19):
            d.rectangle((4, y, 43, y + 7), fill=GREEN, outline=DEEP)
            d.line((6, y + 1, 40, y + 1), fill=LIGHT)
            d.line((7, y + 6, 40, y + 6), fill=TEAL)
            d.rectangle((18, y + 2, 29, y + 4), fill=JOIN)
            d.line((19, y + 2, 28, y + 2), fill=GLINT)
            d.line((20, y + 3, 27, y + 3), fill=BRASS)
    else:
        for x in (4, 25):
            d.rectangle((x, 9, x + 18, 27), fill=GREEN, outline=DEEP)
            d.rectangle((x + 2, 11, x + 16, 24), fill=TEAL, outline=LIGHT)
            d.line((x + 4, 23, x + 14, 23), fill=GREEN)
            k = x + 15 if x == 4 else x + 3
            d.line((k, 15, k, 18), fill=BRASS)
            d.point((k, 15), fill=GLINT)
    d.polygon(
        [(2, 0), (45, 0), (47, 5), (47, 8), (0, 8), (0, 5)], fill=WOOD, outline=JOIN
    )
    d.polygon([(3, 1), (44, 1), (46, 5), (1, 5)], fill="#dfb483")
    d.line((1, 6, 46, 6), fill=MAPLE)
    im.save(OUT / (name + ".png"))


def awning_case():
    im, d = canvas(128, 40)
    for x in (3, 122):
        d.rectangle((x, 4, x + 2, 33), fill=HONEY, outline=JOIN)
        d.line((x + 1, 12, x + 1, 23), fill=MAPLE)
    d.polygon(
        [(3, 24), (124, 24), (127, 27), (127, 30), (0, 30), (0, 27)],
        fill=WOOD,
        outline=JOIN,
    )
    d.line((4, 25, 123, 25), fill=MAPLE)
    d.line((2, 28, 125, 28), fill=HONEY)
    d.rectangle((2, 30, 125, 38), fill=GREEN, outline=EDGE)
    for left, right in ((5, 52), (74, 122)):
        d.rectangle((left, 31, right, 36), fill=TEAL, outline=DEEP)
        for x in range(left + 4, right - 1, 6):
            d.line((x, 32, x, 35), fill=GREEN)
    d.rectangle((3, 37, 124, 39), fill=HONEY, outline=JOIN)
    d.rounded_rectangle((53, 30, 74, 37), radius=3, fill=MAPLE, outline=JOIN)
    d.polygon([(60, 34), (64, 31), (64, 34)], fill=TEAL)
    d.line([(59, 35), (61, 36), (66, 36), (69, 34)], fill=TEAL)
    im.save(OUT / "awning_case.png")
    cover, d = canvas(128, 40)
    for i in range(14):
        x = 1 + 9 * i
        base, shade = (CORAL, RED) if i % 2 == 0 else (CREAM, "#b59f7f")
        top = 4 + round(i * 120 / 14)
        end = 4 + round((i + 1) * 120 / 14)
        d.polygon(
            [
                (top, 0),
                (end - 1, 0),
                (x + 8, 5),
                (x + 8, 8),
                (x + 6, 10),
                (x + 2, 10),
                (x, 8),
                (x, 5),
            ],
            fill=base,
        )
        d.line([(x, 8), (x + 2, 10), (x + 6, 10), (x + 8, 8)], fill=shade)
        d.line((x + 1, 6, x + 7, 6), fill=shade)
    d.line((4, 0, 123, 0), fill=JOIN)
    d.line((1, 5, 4, 0), fill=JOIN)
    d.line((123, 0, 126, 5), fill=JOIN)
    cover.save(OUT / "awning_canvas.png")


def counter_tray():
    # Preserve the existing retail/wood_bin_concept proportions and loose-item anchor.
    im, d = canvas(24, 15)
    d.polygon(
        [(2, 0), (21, 0), (23, 4), (23, 14), (0, 14), (0, 4)], fill=WOOD, outline=JOIN
    )
    d.rectangle((2, 2, 21, 9), fill="#866650", outline=JOIN)
    d.line((11, 2, 11, 9), fill=MAPLE)
    d.rectangle((2, 10, 21, 12), fill="#99775a", outline=JOIN)
    d.line((1, 9, 22, 9), fill=MAPLE)
    d.line((2, 13, 21, 13), fill=HONEY)
    im.save(OUT / "counter_tray.png")
    for name, band in [("mint_pack", TEAL), ("coral_pack", CORAL)]:
        im, d = canvas(5, 7)
        d.rectangle((0, 0, 4, 6), fill=CREAM, outline="#8f795e")
        d.line((1, 1, 3, 1), fill="#fff0ce")
        d.line((0, 2, 4, 2), fill=band)
        d.point((2, 4), fill=band)
        im.save(OUT / (name + ".png"))


def handbasket():
    # A single nestable basket on a separate wheeled frame.
    im, d = canvas(29, 17)
    d.polygon(
        [
            (1, 3),
            (4, 0),
            (24, 0),
            (27, 2),
            (28, 5),
            (25, 15),
            (23, 16),
            (5, 16),
            (2, 13),
        ],
        fill=CORAL,
        outline=RED,
    )
    d.polygon(
        [(3, 4), (5, 2), (23, 2), (26, 4), (24, 6), (4, 6)], fill="#775b4d", outline=RED
    )
    d.line((5, 2, 23, 2), fill="#df9e7a")
    d.line((2, 7, 26, 7), fill="#e79a76")
    for x in range(5, 24, 4):
        d.line((x, 9, x + 1, 12), fill=RED)
        d.point((x + 1, 13), fill="#db9470")
    d.line([(4, 5), (7, 3), (22, 3), (25, 5)], fill=DEEP)
    d.line((6, 15, 23, 15), fill="#975d49")
    im.save(OUT / "handbasket.png")
    im, d = canvas(31, 11)
    d.polygon(
        [(3, 0), (27, 0), (30, 4), (30, 6), (0, 6), (0, 4)], fill=GREEN, outline=EDGE
    )
    d.line((3, 4, 27, 4), fill=LIGHT)
    for x in (3, 24):
        d.rectangle((x, 6, x + 3, 8), fill=JOIN)
        d.ellipse((x, 7, x + 4, 10), fill=EDGE)
        d.point((x + 2, 8), fill="#b7baa5")
    im.save(OUT / "basket_dolly.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    postcard_boat()
    postcard("sail_card", "#8eafa8", "#76a59d", "sail")
    postcard("headland_card", "#da9d7e", "#7b9c97", "headland")
    beachwear()
    paper_goods()
    wall_hutch("provision_hutch", 119, True)
    wall_hutch("bread_hutch", 61, False)
    island()
    cabinet("cash_drawers", True)
    cabinet("packing_cabinet", False)
    awning_case()
    handbasket()
    counter_tray()
