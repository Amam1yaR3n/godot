from merchandise import product_shapes
from pixel_parts import (
    Piece,
    canvas,
    board,
    stock_tag,
    INK,
    TRIM,
    CREAM,
    LIGHT,
    FRAME,
    GLINT,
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
    PLUM,
)


def wall_shelf(bays):
    width = 3 + bays * 58
    img, d = canvas(width, 56)
    front, edge = canvas(width, 56)
    d.rectangle((2, 3, width - 3, 51), OAK, outline=BROWN)
    for x in range(8, width - 3, 13):
        d.line((x, 4, x, 50), "#c9a381")
    anchors = {}
    for bay in range(bays):
        start = bay * 58
        for name, y in [("Upper", 13), ("Middle", 31), ("Lower", 49)]:
            d.rectangle((start + 2, y - 3, start + 57, y + 1), LIGHT, outline=TRIM)
            edge.rectangle((start + 2, y, start + 57, y + 2), CREAM, outline=TRIM)
            stock_tag(edge, start + 27, y)
            anchors[name + str(bay + 1)] = (start + 30, y)
    for x in range(0, width - 1, 58):
        edge.rounded_rectangle((x, 0, x + 2, 54), 1, fill=JADE, outline=FRAME)
        for y in (5, 22, 40):
            edge.point((x + 1, y), GLINT)
        edge.rectangle((max(0, x - 1), 53, min(width - 1, x + 3), 55), TRIM, outline=INK)
    return Piece(
        "WallShelf" + ("Double" if bays == 2 else "Single"), img, (width - 3, 10), anchors, front
    )


def pegboard():
    img, d = canvas(53, 42)
    d.rounded_rectangle((0, 0, 52, 41), 2, fill=OAK, outline=BROWN)
    d.rectangle((3, 3, 49, 38), CREAM, outline=TRIM)
    for y in range(6, 38, 4):
        for x in range(6, 49, 4):
            d.point((x, y), TRIM)
    anchors = {}
    for row, y in enumerate((7, 23)):
        for col, x in enumerate((10, 22, 34, 45)):
            d.line([(x - 1, y + 2), (x + 1, y + 2), (x + 1, y)], FRAME)
            anchors[f"Hook{row + 1}_{col + 1}"] = (x, y + 13)
    return Piece("Pegboard", img, sockets=anchors)


def display_table():
    img, d = canvas(60, 30)
    for x in (4, 51):
        d.rectangle((x, 8, x + 3, 24), OAK, outline=BROWN)
    board(d, (3, 18, 56, 24), OAK, WOOD, BROWN)
    for x in (1, 54):
        d.rectangle((x, 10, x + 4, 29), WOOD, outline=BROWN)
        d.line((x + 1, 14, x + 1, 27), OAK)
    d.rounded_rectangle((0, 1, 59, 13), 2, fill=WOOD, outline=BROWN)
    d.rounded_rectangle((0, 0, 59, 10), 2, fill=OAK, outline=BROWN)
    d.line((3, 1, 56, 1), LIGHT)
    # The front legs and apron can cover stock on the lower shelf.
    lip, _ = canvas(60, 30)
    lip.paste(img.crop((0, 10, 60, 14)), (0, 10))
    for x in (1, 54):
        lip.paste(img.crop((x, 14, x + 5, 30)), (x, 14))
    return Piece("DisplayTable", img, (56, 11), {"Top": (30, 8), "Lower": (30, 21)}, lip)


def sloped_rack():
    img, d = canvas(32, 35)
    front, f = canvas(32, 35)
    for x in (2, 27):
        d.rectangle((x, 11, x + 2, 34), TEAL, outline=FRAME)
    d.rectangle((3, 3, 28, 28), OAK, outline=BROWN)
    for i, y in enumerate((9, 18, 27)):
        x = 3 - i
        d.rectangle((x, y - 4, 31 - x, y + 2), CREAM, outline=TRIM)
        f.rectangle((x, y, 31 - x, y + 3), TEAL, outline=FRAME)
        f.line((x + 1, y + 1, 30 - x, y + 1), GLINT)
    return Piece(
        "SlopedRack", img, (29, 9), {"Back": (16, 10), "Middle": (16, 19), "Front": (16, 28)}, front
    )


def wire_bin(name, boxed=False):
    img, d = canvas(46, 31)
    for x in (3, 39):
        d.rectangle((x, 23, x + 3, 30), COAL, outline=INK)
    d.rounded_rectangle((2, 4, 43, 23), 2, fill=None, outline=FRAME, width=2)
    for x in range(5, 42, 5):
        d.line((x, 6, x, 19), TEAL)
    for y in (8, 13):
        d.line((4, y, 42, y), TEAL)
    for i in range(5 if boxed else 3):
        x = 4 + i * 8
        y = 4 + (i % 2) * 2
        if boxed:
            board(d, (x, y, x + 7, y + 15), LIGHT, MOSS, FRAME, 2)
        else:
            d.polygon(
                [(x, y), (x + 7, y), (x + 6, y + 4), (x + 8, y + 14), (x, y + 14), (x + 1, y + 5)],
                GOLD,
                RED,
            )
            d.line((x + 2, y + 8, x + 5, y + 5), PAPER, width=2)
    d.rounded_rectangle((0, 12, 45, 26), 2, fill=None, outline=FRAME, width=2)
    for x in range(4, 44, 5):
        d.line((x, 15, x, 24), TEAL)
    for y in (18, 22):
        d.line((2, y, 43, y), TEAL)
    stock_tag(d, 21, 13)
    return Piece(name, img, (42, 10))


def glass_case():
    img, d = canvas(57, 33)
    d.rectangle((3, 19, 53, 32), WOOD, outline=BROWN)
    board(d, (1, 18, 55, 26), LIGHT, OAK, BROWN)
    d.line((5, 28, 51, 28), OAK)
    d.rectangle((1, 2, 55, 21), (120, 158, 148, 68), outline=FRAME)
    for i, color in enumerate((TEAL, PLUM, CORAL)):
        x = 5 + 16 * i
        d.rectangle((x, 15, x + 12, 19), color, outline=TRIM)
    front, f = canvas(57, 33)
    f.rounded_rectangle((0, 0, 56, 8), 2, fill=None, outline=FRAME)
    f.line((3, 1, 53, 1), GLINT)
    for x in (0, 55):
        f.line((x, 7, x, 21), FRAME)
    f.line((1, 21, 55, 21), FRAME)
    f.line((4, 13, 7, 10), GLINT)
    f.line((44, 13, 47, 10), GLINT)
    return Piece(
        "GlassCase",
        img,
        (54, 11),
        {"TrayLeft": (11, 17), "TrayMiddle": (28, 17), "TrayRight": (44, 17)},
        front,
    )


def cabinet(drawers):
    img, d = canvas(48, 30)
    d.rectangle((2, 7, 45, 29), TRIM, outline=INK)
    d.rectangle((1, 7, 46, 26), CREAM, outline=BROWN)
    if drawers:
        for y in (10, 15, 20):
            d.rectangle((4, y, 43, y + 5), LIGHT, outline=TRIM)
            d.line((20, y + 2, 27, y + 2), FRAME)
    else:
        for x in (4, 25):
            d.rectangle((x, 10, x + 18, 24), LIGHT, outline=TRIM)
        for x in (19, 27):
            d.line((x, 14, x, 18), FRAME, width=2)
    board(d, (0, 0, 47, 9), OAK, WOOD, BROWN, 5)
    return Piece("DrawerCabinet" if drawers else "BaseCabinet", img, (45, 10), {"Top": (24, 6)})


def filled(fixture, name, contents, goods):
    image = fixture.image.copy()
    for socket, product in contents.items():
        item = goods[product]
        x, y = fixture.sockets[socket]
        image.alpha_composite(item, (x - item.width // 2, y - item.height))
    if fixture.front:
        image.alpha_composite(fixture.front)
    return Piece(name, image, fixture.foot)


def furniture():
    pieces = [
        wall_shelf(1),
        wall_shelf(2),
        pegboard(),
        display_table(),
        sloped_rack(),
        wire_bin("WireBinSnacks"),
        wire_bin("WireBinBoxes", True),
        glass_case(),
        cabinet(False),
        cabinet(True),
    ]
    goods = product_shapes()
    rack = sloped_rack()
    for name, titles in [
        ("MagazineRack", ("FaceCover", "CoastPostcard", "RecordSleeve")),
        ("NewBooksRack", ("FaceCover", "BookSpines", "FaceCover")),
        ("RecordRack", ("RecordSleeve", "FaceCover", "RecordSleeve")),
        ("PostcardRack", ("CoastPostcard", "CoastPostcard", "CoastPostcard")),
    ]:
        packed = rack.image.copy()
        for index, (_, (x, y)) in enumerate(rack.sockets.items()):
            left = goods[titles[index]]
            right = goods[titles[(index + 1) % 3]]
            packed.alpha_composite(left, (x - 1 - left.width, y - left.height))
            packed.alpha_composite(right, (x + 1, y - right.height))
        packed.alpha_composite(rack.front)
        pieces.append(Piece(name, packed, rack.foot))
    pieces.append(
        filled(
            pegboard(),
            "RetailPegboard",
            {
                "Hook1_1": "BatteryCard",
                "Hook1_2": "CableCard",
                "Hook1_3": "KeyringCard",
                "Hook2_1": "CableCard",
                "Hook2_2": "BatteryCard",
                "Hook2_3": "HangingPouch",
                "Hook2_4": "KeyringCard",
            },
            goods,
        )
    )
    return pieces
