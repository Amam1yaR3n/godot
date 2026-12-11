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
    d.rectangle((2, 3, width - 3, 51), "#c49e78", outline=BROWN)
    for x in range(8, width - 3, 13):
        d.line((x, 4, x, 50), "#b68f6d")
    d.polygon([(2,1),(width-3,1),(width-1,3),(width-1,5),(0,5),(0,3)],
              fill=TEAL, outline=FRAME)
    d.line((3,2,width-4,2),GLINT)
    anchors = {}
    for bay in range(bays):
        start = bay * 58
        for name, y in [("Upper", 13), ("Middle", 31), ("Lower", 49)]:
            d.polygon([(start+4,y-4),(start+55,y-4),(start+57,y),(start+57,y+1),
                       (start+2,y+1),(start+2,y)], fill=CREAM, outline=BROWN)
            d.line((start+4,y-1,start+55,y-1), LIGHT)
            edge.rectangle((start+2,y,start+57,y+2), WOOD, outline=BROWN)
            edge.line((start+4,y+1,start+55,y+1), OAK)
            edge.rectangle((start+26,y,start+33,y+3), GOLD, outline=BROWN)
            edge.line((start+28,y+1,start+31,y+1), LIGHT)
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
        d.rectangle((x, 8, x + 3, 24), TEAL, outline=FRAME)
    d.polygon([(6,17),(53,17),(56,21),(56,24),(3,24),(3,21)],fill=WOOD,outline=BROWN)
    for x in range(10,54,7):
        d.line((x,18,x-1,21), "#ab8060")
    d.line((4,22,55,22),OAK)
    for x in (1, 54):
        d.rectangle((x, 10, x + 4, 29), TEAL, outline=FRAME)
        d.line((x + 1, 14, x + 1, 26), GLINT)
    d.polygon([(3,0),(56,0),(59,6),(59,11),(57,13),(2,13),(0,11),(0,6)],
              fill=CORAL,outline=BROWN)
    d.polygon([(4,1),(55,1),(57,6),(2,6)], fill=OAK)
    d.line((2,7,57,7),LIGHT)
    d.line((3,11,56,11), "#af7661")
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


def wire_bin_front():
    front, d = canvas(46,17)
    d.rounded_rectangle((0,1,45,16),2,outline=FRAME,width=2)
    d.line((3,2,42,2), "#aab8a4")
    for x in range(5,44,6):
        d.line((x,3,x,14), "#768d80")
    for y in (8,13):
        d.line((2,y,43,y), "#788f82")
    stock_tag(d,21,2)
    return Piece("WireBinFront",front)


def wire_bin(name, boxed=False):
    image,d = canvas(46,31)
    for x in (3,39):
        d.rounded_rectangle((x,23,x+3,30),1,fill=COAL,outline=FRAME)
        d.point((x+1,28),TEAL)
    d.rounded_rectangle((2,4,43,23),2,outline=FRAME,width=2)
    for x in range(5,42,6):
        d.line((x,6,x,19),TEAL)
    for y in (8,14):
        d.line((4,y,41,y),TEAL)
    d.line((4,5,40,5),"#a4b3a0")
    d.polygon([(2,19),(43,19),(45,24),(1,24)], "#879d8c",FRAME)
    if boxed:
        contents = [("TallCarton",x,y) for x,y in ((3,6),(12,5),(21,7),(30,6))]
    else:
        contents = [("SnackBag",x,y) for x,y in ((3,5),(13,4),(23,6),(8,10),(19,10))]
    contents.append(("WireBinFront",0,10))
    return Piece(name,image,(42,10),stock=tuple(contents))


def display_trays():
    trays = []
    for name,color,edge,light in (("OchreTray","#d6b382","#a58964","#ecd5a4"),
                                  ("SageTray","#9ca888","#75866d","#cbd3b3"),
                                  ("CoralTray","#cb9380","#a37063","#e6b6a0")):
        image,d = canvas(13,6)
        d.polygon([(0,3),(2,0),(10,0),(12,2),(12,5),(0,5)],color,edge)
        d.line((2,1,10,1),light)
        d.line((1,4,11,4),light)
        trays.append(Piece(name,image))
    return trays


def glass_case():
    img, d = canvas(57, 33)
    d.rectangle((3, 19, 53, 32), WOOD, outline=BROWN)
    board(d, (1, 18, 55, 26), LIGHT, OAK, BROWN)
    d.line((5, 28, 51, 28), OAK)
    d.rectangle((1, 2, 55, 21), (120, 158, 148, 68), outline=FRAME)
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
        stock=(("OchreTray",5,14), ("SageTray",21,14), ("CoralTray",37,14)),
    )


def cabinet(drawers):
    img, d = canvas(48, 30)
    d.rectangle((2, 7, 45, 29), TRIM, outline=INK)
    d.rectangle((1, 7, 46, 26), "#c9b69a", outline=BROWN)
    if drawers:
        for y in (10, 16, 22):
            d.rectangle((4, y, 43, y + 4), CREAM, outline=TRIM)
            d.line((6,y+1,40,y+1),LIGHT)
            d.line((19,y+2,28,y+2),BROWN)
            d.line((20,y+1,27,y+1),GOLD)
    else:
        for x in (4, 25):
            d.rectangle((x, 10, x + 18, 25), CREAM, outline=TRIM)
            d.rectangle((x+2,12,x+16,23), outline="#bda682")
            d.line((x+3,22,x+14,22),LIGHT)
        for x in (19, 27):
            d.line((x, 14, x, 18), FRAME, width=2)
    d.polygon([(2,0),(45,0),(47,4),(47,8),(0,8),(0,4)],fill=WOOD,outline=BROWN)
    d.polygon([(3,1),(44,1),(46,4),(1,4)],fill=OAK)
    d.line((1,5,46,5),LIGHT)
    return Piece("DrawerCabinet" if drawers else "BaseCabinet", img, (45, 10), {"Top": (24, 6)})


def filled(fixture, name, contents, goods):
    stock = []
    for socket, product in contents.items():
        item = goods[product]
        x, y = fixture.sockets[socket]
        stock.append((product, x - item.width // 2, y - item.height))
    return Piece(name, fixture.image, fixture.foot, stock=tuple(stock))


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
        stock = []
        for index, (x, y) in enumerate(rack.sockets.values()):
            left = titles[index]
            right = titles[(index + 1) % len(titles)]
            stock.append((left, x - 1 - goods[left].width, y - goods[left].height))
            stock.append((right, x + 1, y - goods[right].height))
        stock.append(("SlopedRackLip", 0, 0))
        pieces.append(Piece(name, rack.image, rack.foot, stock=tuple(stock)))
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
