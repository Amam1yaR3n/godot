from native import Drawing, WOOD, HONEY, TIMBER, CREAM, LEAF, GREEN, DARK_GREEN


def trellis(name, bays):
    width = 26 * bays + 15
    art = Drawing((width, 36), (width // 2, 31))
    d = art.d
    for x in range(8, width - 5, 26):
        for end, foot, color in [(x + 5, 28, WOOD), (x - 4, 33, HONEY)]:
            d.line((x, 3, end, foot), TIMBER, 4)
            d.line((x, 4, end, foot - 1), color, 2)
    d.rectangle((2, 6, width - 3, 9), fill=HONEY, outline=TIMBER)
    for x in range(8, width - 5, 26):
        d.line((x - 2, 10, x + 2, 5), TIMBER, 3)
        d.line((x - 2, 9, x + 1, 6), CREAM)
    vine = [(4, 30), (9, 24), (7, 18), (15, 14), (18, 8), (28, 7)]
    d.line(vine, GREEN, 2)
    for x, y in [
        (4, 25),
        (9, 20),
        (5, 16),
        (13, 13),
        (9, 8),
        (16, 5),
        (23, 5),
        (21, 11),
    ]:
        d.polygon(
            [
                (x - 3, y),
                (x - 1, y - 3),
                (x + 3, y - 3),
                (x + 4, y),
                (x + 1, y + 2),
                (x - 2, y + 3),
            ],
            LEAF,
            DARK_GREEN,
        )
        d.line((x - 1, y - 1, x + 1, y - 2), "#a0b47c")
    for x, y in [(15, 18), (20, 13)]:
        d.line([(x, y), (x, y + 4), (x - 2, y + 7)], GREEN, 3)
        d.line((x, y, x, y + 3), "#a9ba79")
    art.save(
        name,
        [(width // 2, 29, width - 5, 11)],
        [
            [
                (3, 31),
                (10, 26),
                (width - 10, 24),
                (width + 3, 29),
                (width - 4, 31),
                (13, 33),
            ]
        ],
    )


trellis("BeanTrellis", 2)
trellis("BeanTrellisShort", 1)
