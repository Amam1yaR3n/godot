from pixel_parts import (
    Piece,
    canvas,
    INK,
    TRIM,
    CREAM,
    LIGHT,
    SAND,
    FRAME,
    GLINT,
    GLASS,
    CORAL,
    JADE,
    GOLD,
    PAPER,
    WOOD,
    OAK,
    BROWN,
    TEAL,
    RED,
    COAL,
    MOSS,
    LEAF,
)


def security_camera():
    img, d = canvas(24, 18)
    # Wall plate and articulated arm behind the housing.
    d.rounded_rectangle((18, 1, 23, 10), 1, fill=CREAM, outline=INK)
    d.point((21, 3), TRIM)
    d.point((21, 8), TRIM)
    d.line([(20, 6), (20, 11), (13, 15), (10, 12)], INK, width=3)
    d.line([(20, 6), (20, 10), (13, 14), (11, 12)], OAK)
    d.ellipse((11, 12, 15, 16), fill=CREAM, outline=INK)
    d.point((13, 14), TRIM)
    # The hood projects beyond the dark lens toward the entrance.
    d.polygon([(0, 8), (12, 0), (17, 1), (19, 4), (18, 8),
               (8, 15), (1, 13)], CREAM, outline=INK)
    d.polygon([(1, 8), (12, 1), (16, 2), (17, 3), (8, 10)], LIGHT)
    d.line((9, 11, 17, 5), TRIM)
    d.polygon([(1, 9), (7, 9), (9, 11), (8, 16), (6, 17),
               (2, 16), (1, 14)], FRAME, outline=COAL)
    d.ellipse((2, 10, 8, 16), fill=JADE, outline=FRAME)
    d.ellipse((3, 11, 7, 15), fill=COAL)
    d.point((4, 12), GLINT)
    return Piece("SecurityCamera", img)


def broken_security_camera():
    img, d = canvas(24, 22)
    # Keep the mounting plate at the intact camera's original wall anchor.
    d.rounded_rectangle((18, 1, 23, 10), 1, fill=CREAM, outline=INK)
    d.point((21, 3), TRIM)
    d.point((21, 8), TRIM)
    d.line([(20, 7), (17, 11), (13, 10)], INK, width=3)
    d.line([(20, 7), (17, 10), (14, 10)], OAK)
    d.polygon([(9, 7), (13, 7), (17, 10), (15, 17), (10, 21),
               (5, 20), (4, 16), (6, 11)], CREAM, outline=INK)
    d.polygon([(9, 8), (12, 8), (14, 10), (11, 14), (6, 16)], SAND)
    d.line([(11, 8), (10, 11), (12, 12), (9, 15)], TRIM)
    d.polygon([(5, 16), (10, 15), (12, 17), (10, 20),
               (6, 20), (5, 18)], FRAME, outline=INK)
    d.line([(7, 16), (8, 18), (10, 17)], COAL)
    d.line([(14, 15), (16, 17), (15, 20)], INK)
    return img


def staff_door():
    img, d = canvas(29, 53)
    d.rectangle((0, 0, 28, 52), OAK, outline=BROWN)
    d.rectangle((2, 2, 26, 51), CREAM, outline=TRIM)
    d.rectangle((4, 4, 24, 51), TEAL, outline=FRAME)
    d.line((5, 5, 23, 5), JADE)
    d.rounded_rectangle((7, 9, 21, 22), 2, fill=GLINT, outline=FRAME)
    d.rectangle((9, 11, 19, 20), GLASS)
    d.line((10, 16, 14, 12), GLINT)
    d.rectangle((20, 29, 22, 34), TRIM, outline=FRAME)
    d.line((17, 30, 21, 30), LIGHT)
    d.line((2, 52, 26, 52), INK)
    return Piece("StaffDoor", img)


def noticeboard():
    img, d = canvas(33, 22)
    d.rounded_rectangle((0, 0, 32, 21), 1, fill=OAK, outline=BROWN)
    d.rectangle((2, 2, 30, 19), WOOD, outline=TRIM)
    for x, y, w, h, paper, pin in [
        (5, 4, 10, 13, PAPER, RED),
        (18, 4, 8, 6, CREAM, FRAME),
        (19, 12, 9, 6, LIGHT, RED),
    ]:
        d.rectangle((x, y, x + w, y + h), paper, outline="#b29374")
        d.point((x + w // 2, y + 1), pin)
        for i in range(y + 4, y + h - 1, 3):
            d.line((x + 2, i, x + w - 2, i), SAND)
    return Piece("Noticeboard", img)


def print_frame(subject):
    img, d = canvas(23, 29)
    d.rectangle((0, 0, 22, 28), OAK, outline=BROWN)
    d.rectangle((2, 2, 20, 26), LIGHT, outline=TRIM)
    d.rectangle((4, 4, 18, 24), CREAM)
    if subject == "Wave":
        d.ellipse((12, 5, 17, 10), CORAL)
        d.polygon(
            [
                (4, 17),
                (7, 16),
                (11, 10),
                (14, 9),
                (16, 12),
                (13, 12),
                (12, 15),
                (16, 16),
                (18, 15),
                (18, 23),
                (4, 23),
            ],
            TEAL,
        )
        d.line([(4, 18), (8, 17), (12, 12), (14, 11)], PAPER)
        d.line([(6, 21), (10, 19), (13, 20), (17, 18)], GLINT)
    elif subject == "Citrus":
        d.line([(6, 19), (10, 12), (16, 6)], LEAF, width=2)
        d.polygon([(9, 13), (5, 11), (4, 8), (9, 9), (11, 11)], MOSS, LEAF)
        d.ellipse((8, 12, 17, 21), CORAL, outline=RED)
        d.line((10, 15, 12, 13), GOLD)
        d.ellipse((12, 5, 18, 8), TEAL, outline=LEAF)
    else:
        d.rectangle((4, 4, 18, 24), CORAL)
        d.ellipse((5, 8, 18, 21), COAL, outline=FRAME)
        d.arc((7, 10, 16, 19), 170, 265, TEAL)
        d.ellipse((10, 13, 13, 16), GOLD)
        d.point((11, 14), INK)
    return Piece("Print" + subject, img)


def clock():
    img, d = canvas(17, 17)
    d.ellipse((0, 0, 16, 16), JADE, outline=FRAME)
    d.ellipse((2, 2, 14, 14), LIGHT, outline=TRIM)
    for x, y in [(8, 3), (13, 8), (8, 13), (3, 8)]:
        d.point((x, y), BROWN)
    d.line([(5, 6), (8, 8), (10, 4)], COAL)
    d.point((8, 8), RED)
    return Piece("WallClock", img)


def aircon(vent):
    if vent:
        img, d = canvas(18, 16)
        d.rectangle((0, 0, 17, 15), SAND, outline=TRIM)
        d.rectangle((2, 2, 15, 13), FRAME)
        for y in range(3, 13, 3):
            d.line((3, y, 14, y), GLINT)
    else:
        img, d = canvas(44, 15)
        d.rounded_rectangle((0, 0, 43, 14), 3, fill=CREAM, outline=TRIM)
        d.line((3, 2, 40, 2), PAPER)
        d.rectangle((3, 9, 40, 12), TEAL, outline=FRAME)
        d.line((5, 10, 38, 10), GLINT)
        d.point((37, 6), TEAL)
    return Piece("VentGrille" if vent else "AirConditioner", img)


def lighting(strip):
    if strip:
        img, d = canvas(38, 4)
        d.rectangle((0, 0, 37, 3), TRIM, outline=INK)
        d.line((2, 2, 35, 2), PAPER)
    else:
        img, d = canvas(22, 18)
        d.ellipse((8, 0, 14, 7), GOLD, outline=BROWN)
        d.line([(11, 4), (11, 7), (13, 8), (13, 11)], BROWN, width=3)
        d.polygon([(9, 8), (15, 8), (20, 14), (20, 16), (4, 16), (4, 14)], CREAM, BROWN)
        d.line((6, 14, 18, 14), OAK)
        d.line((6, 16, 18, 16), PAPER)
        d.line((8, 17, 16, 17), GOLD)
    return Piece("ShelfLight" if strip else "WallLamp", img)


def plant(small):
    w, h = (16, 19) if small else (29, 43)
    img, d = canvas(w, h)
    cx = w // 2
    soil = h - (6 if small else 12)
    leaves = (
        [(1, 4), (6, 1), (11, 3), (14, 6), (3, 8)]
        if small
        else [(1, 9), (6, 3), (13, 0), (18, 3), (26, 6), (28, 15), (4, 18)]
    )
    for index, (x, y) in enumerate(leaves):
        side = -1 if x < cx else 1
        blade = 2 if small else 3
        middle = (cx + x) // 2
        d.polygon(
            [(cx, soil), (middle - blade, y + 5), (x, y), (middle + blade, y + 5)],
            MOSS if index % 2 else JADE,
            LEAF,
        )
        d.line((x + side, y + 2, middle, y + 6), GLINT if index % 2 else MOSS)
    radius = 5 if small else 9
    d.polygon(
        [
            (cx - radius, soil),
            (cx + radius, soil),
            (cx + radius - 2, h - 2),
            (cx + 2, h - 1),
            (cx - 3, h - 1),
            (cx - radius + 2, h - 2),
        ],
        CORAL,
        RED,
    )
    d.rounded_rectangle(
        (cx - radius - 1, soil - 2, cx + radius + 1, soil + 1), 1, fill=OAK, outline=BROWN
    )
    d.line((cx - radius + 2, soil - 1, cx + radius - 2, soil - 1), BROWN)
    return Piece("CounterPlant" if small else "FloorPlant", img, () if small else (16, 7))


def walls():
    inserts = []
    for kind in ("Wave", "Citrus", "Record"):
        image = print_frame(kind).image.crop((4, 4, 19, 25))
        inserts.append(Piece(kind + "Print", image))
    frame, d = canvas(23, 29)
    d.rectangle((0, 0, 22, 28), OAK, outline=BROWN)
    d.rectangle((2, 2, 20, 26), LIGHT, outline=TRIM)
    inserts.append(Piece("PrintFrame", frame, sockets={"Print": (11, 25)}))
    return inserts + [
        staff_door(),
        security_camera(),
        noticeboard(),
        *[print_frame(k) for k in ("Wave", "Citrus", "Record")],
        clock(),
        aircon(False),
        aircon(True),
        lighting(False),
        lighting(True),
        plant(False),
        plant(True),
    ]
