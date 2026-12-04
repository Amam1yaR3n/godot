from native import Drawing, WOOD, HONEY, TIMBER, WOOD_INK, MINT, METAL_INK, CORAL, CREAM


def make_board(near):
    art = Drawing((30, 36), (14, 30))
    d = art.d
    bottom = 24 if near else 31
    for x in (5, 21):
        d.rectangle((x, bottom - 2, x + 3, 33), fill=WOOD, outline=WOOD_INK)
    d.rectangle((3, 3, 25, bottom), fill=HONEY, outline=TIMBER)
    d.rectangle((4, 4, 24, bottom - 3), fill="#7d9b90")
    d.rectangle((4, 10, 24, 17), fill=CREAM)
    d.rectangle((4, 12, 24, 15), fill=CORAL)
    hole = bottom - 7 if near else 7
    d.ellipse((10, hole - 3, 18, hole + 3), fill=TIMBER, outline=WOOD_INK)
    d.ellipse((11, hole - 1, 17, hole + 2), fill=(0, 0, 0, 0))
    if near:
        d.polygon([(18, 8), (22, 9), (21, 13), (17, 12)], MINT, METAL_INK)
    art.save(
        "CornholeReturn" if near else "CornholeBoard",
        [(14, 25, 22, 21)],
        [[(3, 30), (11, 21), (28, 23), (32, 29), (24, 33), (8, 33)]],
    )


make_board(False)
make_board(True)
