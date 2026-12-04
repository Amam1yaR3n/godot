from pixel_parts import (
    Piece,
    canvas,
    board,
    native_frame,
    INK,
    TRIM,
    CREAM,
    LIGHT,
    FRAME,
    GLINT,
    CORAL,
    JADE,
    GOLD,
    WOOD,
    OAK,
    BROWN,
    TEAL,
    RED,
    COAL,
    LEAF,
)


def carton(opened):
    img, d = canvas(29, 26)
    d.rectangle((4, 10, 24, 25), WOOD, outline=BROWN)
    d.line((5, 23, 23, 23), OAK)
    d.rectangle((7, 16, 13, 20), CREAM, outline=TRIM)
    d.line((8, 18, 11, 18), TRIM)
    if opened:
        d.polygon([(5, 11), (8, 5), (21, 5), (24, 11), (22, 14), (7, 14)], BROWN, INK)
        d.polygon([(7, 6), (6, 2), (18, 0), (21, 5)], OAK, BROWN)
        for x, y in ((10, 7), (14, 6), (18, 7), (12, 10), (17, 10)):
            d.rectangle((x, y, x + 3, y + 4), LEAF, outline=FRAME)
            d.line((x + 1, y, x + 2, y), GLINT)
        d.polygon([(6, 6), (6, 12), (2, 16), (0, 12)], OAK, BROWN)
        d.polygon([(21, 6), (25, 10), (28, 12), (26, 16), (23, 13)], OAK, BROWN)
        d.polygon([(5, 12), (24, 12), (21, 17), (3, 16)], OAK, BROWN)
    else:
        board(d, (4, 6, 24, 13), OAK, WOOD, BROWN)
        d.rectangle((13, 7, 16, 16), CREAM)
        d.line((5, 10, 23, 10), BROWN)
    return img.crop(img.getbbox())


def crate():
    img, d = canvas(26, 15)
    d.rounded_rectangle((2, 0, 23, 9), 1, fill=JADE, outline=FRAME)
    d.rectangle((4, 2, 21, 6), TEAL, outline=FRAME)
    d.line((6, 3, 19, 3), COAL)
    d.rounded_rectangle((0, 5, 25, 14), 1, fill=JADE, outline=FRAME)
    d.line((2, 6, 23, 6), GLINT)
    d.line((9, 8, 16, 8), COAL, width=2)
    for x in (3, 7, 12, 17, 21):
        d.line((x, 11, x + 1, 11), FRAME)
    d.line((2, 13, 23, 13), TEAL)
    return img


def maintenance():
    img, d = canvas(14, 41)
    d.line((9, 0, 4, 33), BROWN, width=3)
    d.line((9, 1, 5, 30), OAK)
    d.rectangle((3, 30, 8, 33), TEAL, outline=FRAME)
    for x, y in ((0, 39), (3, 40), (6, 39), (10, 40), (13, 38)):
        d.line([(5, 33), ((x + 5) // 2, 36), (x, y)], TRIM, width=3)
        d.line([(5, 33), ((x + 5) // 2, 36), (x, y - 1)], CREAM)
    mop = Piece("Mop", img, (10, 4))
    img, d = canvas(24, 19)
    d.arc((4, 0, 21, 16), 180, 355, FRAME, width=2)
    d.polygon([(1, 6), (22, 6), (20, 17), (18, 18), (5, 18), (3, 16)], TEAL, FRAME)
    d.ellipse((0, 4, 23, 10), GLINT, outline=FRAME)
    d.ellipse((3, 5, 16, 8), COAL, outline=TEAL)
    d.rounded_rectangle((14, 4, 22, 11), 2, fill=CORAL, outline=RED)
    for x in (16, 18, 20):
        d.line((x, 6, x, 8), RED)
    bucket = Piece("WringerBucket", img, (20, 7))
    img, d = canvas(16, 24)
    d.polygon([(6, 0), (12, 0), (15, 22), (12, 22), (9, 7), (4, 22), (0, 23), (4, 3)], GOLD, BROWN)
    d.polygon([(5, 1), (11, 1), (12, 22), (0, 22)], "#ddba72", BROWN)
    d.line((6, 3, 9, 3), BROWN)
    d.polygon([(7, 8), (10, 15), (3, 15)], LIGHT, BROWN)
    d.point((7, 13), RED)
    d.line((3, 19, 10, 19), BROWN)
    return [mop, bucket, Piece("WetFloorSign", img, (14, 6))]


def service():
    closed = carton(False)
    opened = carton(True)
    stacked, _ = canvas(31, closed.height * 2 - 3)
    stacked.alpha_composite(closed, (0, closed.height - 3))
    stacked.alpha_composite(closed, (8, 0))
    empty = crate()
    nested, _ = canvas(26, 23)
    nested.alpha_composite(empty, (0, 8))
    nested.alpha_composite(empty, (0, 0))
    dolly = native_frame("street_props/service/dolly.png", 4)
    dolly = dolly.crop(dolly.getbbox())
    loaded = dolly.copy()
    loaded.alpha_composite(
        closed, ((loaded.width - closed.width) // 2, loaded.height - closed.height - 4)
    )
    bottled = native_frame("street_props/service/crate.png", 4)
    result = [
        Piece("SealedCarton", closed, (19, 8)),
        Piece("OpenCarton", opened, (20, 9)),
        Piece("StackedCartons", stacked, (28, 10)),
        Piece("EmptyCrate", empty, (24, 8)),
        Piece("NestedCrates", nested, (24, 8)),
        Piece("BottleCrates", bottled.crop(bottled.getbbox()), (25, 9)),
        Piece("HandTruck", dolly, (17, 10)),
        Piece("LoadedHandTruck", loaded, (20, 11)),
    ]
    for state in ("Empty", "Loaded"):
        img = native_frame("street_props/commercial/" + state + "StockCage_Art.png")
        result.append(Piece(state + "StockCage", img, (24, 11)))
    result.extend(maintenance())
    return result
