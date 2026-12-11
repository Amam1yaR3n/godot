from pixel_parts import (
    Piece,
    canvas,
    board,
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
    BLUE,
)


def shopping_baskets():
    basket, d = canvas(30, 12)
    outline, coral, rim = "#966153", "#c1836c", "#dfab8d"
    d.polygon([(0,3),(2,0),(27,0),(29,3),(27,10),(25,11),(4,11),(2,10)],
              coral, outline)
    d.polygon([(2,3),(4,1),(25,1),(27,3),(25,5),(4,5)], "#9e6e5c", outline)
    d.line((4,1,24,1),rim)
    d.line((3,5,26,5),"#e5b699")
    for x in (5,9,13,17,21,25):
        d.line((x,7,x,9), outline)
        d.point((x+1,7), rim)
    # Folded handle sits against the back rim.
    d.line([(4,2),(6,3),(23,3),(25,2)], "#556d61")
    d.line((7,3,22,3), "#789485")
    stand, d = canvas(30,11)
    for x in (2,24):
        d.rounded_rectangle((x,6,x+4,10),1,fill=COAL,outline=FRAME)
        d.point((x+2,8),GLINT)
    d.polygon([(0,3),(3,0),(26,0),(29,3),(28,6),(1,6)],TEAL,FRAME)
    d.line((2,3,27,3),GLINT)
    d.line((4,5,25,5),JADE)
    dock, _ = canvas(30,27)
    dock.alpha_composite(stand,(0,16))
    return [
        Piece("HandBasket",basket,(27,7)),
        Piece("BasketStand",stand,(27,7)),
        Piece("BasketStack",dock,(27,7),stock=tuple(("HandBasket",0,y) for y in (12,8,4,0))),
    ]


def cash_register():
    img, d = canvas(48, 38)
    seam = "#aa9580"
    rim = "#72675a"

    # Closed customer side of the till, with a recessed foot beneath each end.
    for x in (4, 38):
        d.rectangle((x, 35, x + 5, 37), FRAME)
    d.rounded_rectangle((0, 24, 47, 35), 2, fill=TEAL, outline=FRAME)
    d.line((2, 29, 45, 29), GLINT)
    d.line((3, 34, 44, 34), "#668478")

    # The small slip leaves the printer on the cashier's side of the raised cover.
    d.polygon([(31, 7), (32, 5), (34, 6), (37, 5), (39, 6), (40, 12), (31, 12)],
              PAPER, outline=seam)
    d.line((33, 8, 37, 8), "#ccbfa9")
    d.polygon([(28, 14), (29, 11), (31, 9), (40, 9), (42, 11),
               (43, 15), (42, 17), (28, 17)], CREAM, outline=rim)
    d.line((31, 10, 39, 10), PAPER)
    d.line((29, 14, 41, 14), seam)

    # Two stepped corners describe the top plane; the back panel hides the keys.
    d.polygon([(1, 20), (3, 16), (5, 14), (41, 14), (44, 16), (46, 20),
               (46, 26), (44, 28), (3, 28), (1, 26)], CREAM, outline=rim)
    d.polygon([(3, 19), (6, 15), (40, 15), (43, 17), (44, 19)], LIGHT)
    d.line((4, 20, 44, 20), "#e9d4b7")
    d.line((4, 27, 43, 27), "#bba68e")
    for x in (6, 9, 12):
        d.line((x, 23, x, 24), seam)

    # Keep a gap below the head of the display, and a dark margin around 0.00.
    d.rectangle((11, 8, 16, 15), TRIM, outline=rim)
    d.line((12, 11, 12, 14), CREAM)
    d.rounded_rectangle((3, 0, 28, 10), 2, fill=CREAM, outline=rim)
    d.line((6, 1, 25, 1), PAPER)
    d.rounded_rectangle((5, 2, 26, 8), 1, fill=COAL)
    for x in (10, 17, 22):
        d.line((x + 1, 3, x + 2, 3), GLINT)
        d.line((x, 4, x, 6), GLINT)
        d.line((x + 3, 4, x + 3, 6), GLINT)
        d.line((x + 1, 7, x + 2, 7), GLINT)
    d.point((15, 7), GLINT)
    return Piece("CashRegister", img, pixels_per_unit=1.5)


def open_cash_register(register, empty=False):
    # Both states sit on the same feet. Extra canvas extends towards the cashier.
    extension = 11
    width, height = register.image.size
    img, d = canvas(width, height + extension)
    d.rounded_rectangle((3, 0, 44, 31), radius=2, fill=TEAL, outline=COAL)
    d.line((6, 1, 41, 1), GLINT)
    d.rectangle((5, 3, 42, 27), "#465753")
    for x in (13, 22, 31):
        d.line((x, 3, x, 26), "#85958a")

    if not empty:
        # Squashed coin faces share a shadowed lower rim at this camera angle.
        for x, y, face, rim in (
            (7, 4, "#c9cbc0", "#84928b"), (6, 9, "#cad0c7", "#84928b"),
            (15, 6, "#d09978", "#9b705b"),
            (25, 4, "#dfbd7f", "#a78256"), (24, 9, "#e5c384", "#a78256"),
        ):
            d.rounded_rectangle((x, y, x + 4, y + 3), 1, fill=rim)
            d.rounded_rectangle((x, y, x + 4, y + 2), 1, fill=face)

        d.rectangle((33, 4, 40, 14), "#708468")
        d.rectangle((33, 4, 40, 11), "#b7c398")
        d.rectangle((35, 6, 38, 8), "#879b76")
        d.line((33, 13, 40, 13), "#a6b58c")
        d.line((34, 11, 39, 11), "#687a6c")
        d.line((34, 10, 39, 10), "#c5c6ae")
    img.alpha_composite(register.image, (0, extension))
    return Piece("CashRegisterOpen", img, pixels_per_unit=register.pixels_per_unit)


def reader():
    img, d = canvas(13, 12)
    d.rounded_rectangle((0, 1, 11, 11), 2, fill=COAL, outline=FRAME)
    d.line((12, 3, 12, 8), FRAME)
    d.rectangle((2, 1, 9, 4), GLINT, outline=FRAME)
    for x in (2, 5, 8):
        for y in (6, 8):
            d.line((x, y, x + 1, y), LIGHT if x != 8 else CORAL)
    d.line((2, 10, 8, 10), TEAL)
    return Piece("CardReader", img)


def paper_bags(name):
    img, d = canvas(21, 17)
    if name == "OpenBag":
        d.polygon([(3, 2), (17, 2), (18, 15), (2, 16)], OAK, BROWN)
        d.polygon([(3, 2), (14, 0), (18, 2), (16, 5), (5, 5)], BROWN, TRIM)
        d.line((4, 2, 13, 1), LIGHT)
        d.line([(16, 6), (15, 13), (18, 15)], WOOD)
    elif name == "FoldedBags":
        for x, y in ((2, 10), (3, 8), (1, 6), (2, 4)):
            d.polygon(
                [(x, y + 2), (x + 3, y), (x + 17, y), (x + 15, y + 4), (x, y + 4)], OAK, BROWN
            )
            d.line((x + 4, y + 1, x + 14, y + 1), CREAM)
    else:
        board(d, (1, 3, 19, 14), OAK, WOOD, BROWN, 4)
        d.line((4, 6, 16, 6), BROWN, width=2)
        d.polygon([(6, 6), (7, 1), (10, 2), (14, 0), (14, 6)], PAPER, TRIM)
    return Piece(name, img.crop(img.getbbox()))


def wrapped_sweet(color, edge, paper_bag=False):
    image,d = canvas(6,8)
    if paper_bag:
        d.polygon([(0,0),(5,0),(4,2),(5,4),(5,6),(4,7),(1,7),(0,6),(0,4),(1,2)],
                  color,edge)
        d.line((1,2,4,2), edge)
        d.line((2,4,3,4), PAPER)
        d.point((3,5), PAPER)
    else:
        d.polygon([(0,1),(1,0),(4,0),(5,1),(5,6),(4,7),(0,7)],color,edge)
        d.line((1,1,3,1), LIGHT)
        d.line((1,5,4,3), PAPER)
        d.line((1,6,4,4), color)
    return image


def impulse_goods():
    return [Piece("WrappedMint",wrapped_sweet(MOSS,FRAME)),
            Piece("HoneyPouch",wrapped_sweet(GOLD,BROWN,True)),
            Piece("BerryPouch",wrapped_sweet(CORAL,RED,True)),
            Piece("BluePouch",wrapped_sweet(BLUE,COAL,True))]


def candy_tray(bags):
    image,d = canvas(24,11)
    d.polygon([(0,5),(2,2),(21,2),(23,5),(22,10),(1,10)],CREAM,BROWN)
    d.rectangle((2,4,21,8),fill=WOOD,outline=TRIM)
    d.line((2,9,21,9),LIGHT)
    contents = ("HoneyPouch","BluePouch","BerryPouch") if bags else ("WrappedMint",)*3
    stock = tuple((item, x, 0) for item,x in zip(contents,(2,9,16)))
    return Piece("PacketTray" if bags else "CandyTray", image, stock=stock)


def cubby():
    img, d = canvas(44, 22)
    d.rectangle((1, 2, 42, 21), WOOD, outline=BROWN)
    for x in (3, 17, 31):
        d.rectangle((x, 6, x + 9, 18), BROWN, outline=TRIM)
    for y in (11, 13, 15, 17):
        d.line((4, y, 11, y), OAK)
    for x, y in ((18, 14), (23, 14), (20, 10)):
        d.ellipse((x, y, x + 5, y + 4), PAPER, outline=TRIM)
        d.point((x + 2, y + 2), BROWN)
    d.rectangle((32, 11, 39, 17), TEAL, outline=FRAME)
    d.line((32, 12, 39, 12), GLINT)
    board(d, (0, 0, 43, 6), OAK, WOOD, BROWN, 2)
    return Piece("SupplyCubby", img, (41, 8), {"Top": (22, 4)})


def seat(double):
    w = 47 if double else 26
    img, d = canvas(w, 33)
    for x in (3, w - 6):
        d.rectangle((x, 13, x + 2, 28), WOOD, outline=BROWN)
    d.rounded_rectangle((2, 0, w - 3, 15), 3, fill=TEAL, outline=FRAME)
    for y in (4, 8, 12):
        d.line((4, y, w - 5, y), "#66887b")
    for x in (1, w - 4):
        d.rectangle((x, 19, x + 2, 32), OAK, outline=BROWN)
    d.rounded_rectangle((1, 15, w - 2, 24), 2, fill=JADE, outline=FRAME)
    d.line((3, 21, w - 4, 21), GLINT)
    for x in (0, w - 4):
        d.rectangle((x, 12, x + 3, 18), OAK, outline=BROWN)
    return Piece("WaitingBench" if double else "WaitingChair", img, (w - 3, 10))


def waste_bin(square):
    w = 18 if square else 15
    img, d = canvas(w, 22)
    if square:
        d.rounded_rectangle((1, 3, 16, 21), 2, fill=TEAL, outline=FRAME)
        d.rounded_rectangle((0, 0, 17, 9), 2, fill=CREAM, outline=TRIM)
        d.rectangle((3, 2, 14, 6), GLINT, outline=FRAME)
        d.line((4, 3, 13, 3), COAL)
    else:
        d.polygon([(0, 4), (14, 4), (12, 20), (10, 21), (4, 21), (2, 20)], TEAL, FRAME)
        d.ellipse((0, 0, 14, 7), LIGHT, outline=FRAME)
        d.ellipse((2, 1, 12, 5), COAL, outline=TRIM)
        for x in (4, 7, 10):
            d.line((x, 9, x, 17), JADE)
    return Piece("SwingBin" if square else "Wastebasket", img, (w - 3, 6))


def counter():
    register = cash_register()
    return shopping_baskets() + [
        reader(),
        paper_bags("FoldedBags"),
        paper_bags("OpenBag"),
        paper_bags("BagDispenser"),
        candy_tray(False),
        candy_tray(True),
        cubby(),
        seat(False),
        seat(True),
        waste_bin(False),
        waste_bin(True),
        register,
        open_cash_register(register),
    ]
