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
    d.rounded_rectangle((0, 0, 32, 21), 2, fill="#bf9471", outline="#86684f")
    d.line((2, 1, 30, 1), "#e4bd92")
    d.rectangle((2, 3, 30, 19), "#b69370", outline="#947458")
    d.line((3, 4, 29, 4), "#ac8968")
    for x, y in ((4, 6), (15, 5), (16, 15), (26, 11), (7, 18), (29, 16)):
        d.point((x, y), "#c4a27d")
    return Piece("Noticeboard", img, stock=(("PinnedNotice", 4, 4),
                                           ("MintMemo", 17, 10),
                                           ("CreamSlip", 22, 4)))


def pinned_sheet(name, size, paper, edge, pin, lines, folded=False):
    w, h = size
    img, d = canvas(w, h)
    points = [(1, 1), (w-2, 1), (w-1, 2), (w-1, h-5 if folded else h-2)]
    if folded:
        points.append((w-6, h-1))
    points.extend([(1, h-1), (0, h-2), (0, 2)])
    d.polygon(points, fill=paper, outline=edge)
    d.line((2, 2, w-4, 2), "#efdfbb")
    for x, y, end, shade in lines:
        d.line((x, y, end, y), shade, width=2)
    if folded:
        d.polygon([(w-6, h-2), (w-6, h-6), (w-2, h-6)], "#d0b995", edge)
    cx = w // 2
    d.ellipse((cx-2, 0, cx+2, 4), pin, "#806956")
    d.point((cx-1, 1), "#f1cead")
    return Piece(name, img, pixels_per_unit=3)


def print_paper(subject):
    # The graphic is drawn on its own 45 x 63 paper, for a 15 x 21 wall opening.
    img, d = canvas(45, 63)
    d.rectangle((0, 0, 44, 62), fill="#e6d4ab")
    if subject == "Wave":
        d.rectangle((0, 0, 44, 36), fill="#d9ab87")
        d.ellipse((4, 8, 21, 25), fill="#f1ce94")
        d.polygon([(0, 31), (6, 28), (14, 26), (22, 25), (29, 21), (35, 19),
                   (40, 16), (44, 14), (44, 37), (0, 37)], "#819b8b")
        d.polygon([(0, 33), (11, 31), (18, 31), (27, 30), (36, 26), (44, 23),
                   (44, 62), (0, 62)], "#5b8986")
        d.polygon([(0, 40), (10, 40), (21, 43), (31, 43), (40, 39), (44, 35),
                   (44, 39), (38, 44), (31, 46), (22, 46), (10, 42), (0, 42)], "#e4dec0")
        d.line([(0, 52), (9, 50), (18, 50), (28, 53), (37, 53), (44, 50)], "#97b8a8", 2)
        d.line([(3, 35), (10, 34), (17, 34)], "#a8b9a4", 2)
    elif subject == "Citrus":
        d.line([(1, 10), (12, 15), (22, 23), (30, 35), (36, 43)], "#706f50", 3)
        for points in [
            [(7, 13), (8, 7), (15, 4), (21, 4), (19, 10), (15, 14)],
            [(9, 16), (6, 20), (2, 23), (0, 24), (1, 17), (4, 14)],
            [(18, 19), (20, 13), (28, 9), (34, 9), (32, 15), (26, 20)],
            [(26, 27), (32, 21), (38, 20), (41, 21), (37, 28), (30, 29)],
            [(34, 39), (41, 38), (44, 40), (44, 47), (38, 44)],
        ]:
            d.polygon(points, "#70917a", "#577762")
        for x, y, s in ((3, 25, 17), (18, 34, 21)):
            d.ellipse((x, y, x+s, y+s+1), fill="#cf945a", outline="#ac7d50")
            d.arc((x+2, y+2, x+s-1, y+s), 185, 262, "#e7af6f", 2)
            d.line([(x+s//2-2, y+2), (x+s//2, y), (x+s//2+3, y+2)], "#6b825e", 2)
        d.line([(14, 18), (13, 23), (12, 26)], "#6d7e56", 2)
    else:
        d.rectangle((0, 0, 44, 62), fill="#ca917d")
        d.polygon([(0, 48), (34, 24), (44, 28), (44, 62), (0, 62)], "#e6bf95")
        d.ellipse((5, 14, 50, 59), "#4e6566", "#495a5a")
        for inset in (3, 7, 11):
            d.arc((5+inset, 14+inset, 50-inset, 59-inset), 190, 266, "#788c85", 2)
        d.ellipse((20, 29, 35, 44), "#cf9480", "#ad806f")
        d.ellipse((26, 35, 29, 38), "#e8c296")
    return Piece(subject + "Artwork", img, pixels_per_unit=3)


def wall_details():
    return [
        pinned_sheet("PinnedNotice", (34, 42), "#efdfbd", "#b29271", "#aa665b",
                     [(5,10,27,"#ad7c69"), (5,18,28,"#afa18a"), (5,24,25,"#afa18a"),
                      (5,30,19,"#afa18a")], folded=True),
        pinned_sheet("MintMemo", (22, 25), "#c8cda7", "#9a9a78", "#66867c",
                     [(4,10,17,"#8e9e84"), (4,16,14,"#8e9e84")]),
        pinned_sheet("CreamSlip", (23, 22), "#ead6af", "#b39776", "#ad715e",
                     [(4,9,17,"#a8866d"), (4,15,13,"#afa18a")]),
        *[print_paper(subject) for subject in ("Wave", "Citrus", "Record")],
    ]


def empty_frame():
    img, d = canvas(23, 29)
    d.rectangle((0, 0, 22, 28), OAK, outline=BROWN)
    d.line((1, 1, 21, 1), "#e5c39a")
    d.rectangle((2, 2, 20, 26), LIGHT, outline=TRIM)
    return img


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
    subjects = ("Wave", "Citrus", "Record")
    # Keep the original public scene sizes and atlas slots for both mounting styles.
    inserts = [Piece(subject + "Print", canvas(15, 21)[0], stock=((subject + "Artwork", 0, 0),))
               for subject in subjects]
    inserts.append(Piece("PrintFrame", empty_frame(), sockets={"Print": (11, 25)}))
    return inserts + [
        staff_door(),
        security_camera(),
        noticeboard(),
        *[Piece("Print" + subject, empty_frame(), stock=((subject + "Artwork", 4, 4),))
          for subject in subjects],
        clock(),
        aircon(False),
        aircon(True),
        lighting(False),
        lighting(True),
        plant(False),
        plant(True),
    ]
