from native import (
    Drawing,
    HONEY,
    TIMBER,
    WOOD_INK,
    STEEL,
    MINT,
    METAL_INK,
    CORAL,
    RUST,
    RED_INK,
    CREAM,
)

art = Drawing((36, 40), (18, 36))
d = art.d
d.rounded_rectangle((8, 31, 27, 37), 2, MINT, METAL_INK)
d.line((10, 36, 25, 36), STEEL)
for y in [29, 26, 23]:
    d.ellipse((13, y, 22, y + 4), outline=METAL_INK, width=2)
    d.line((15, y + 3, 19, y + 3), MINT)
d.polygon(
    [
        (6, 8),
        (6, 4),
        (9, 4),
        (11, 1),
        (14, 2),
        (15, 4),
        (19, 4),
        (18, 8),
        (20, 10),
        (17, 13),
        (16, 17),
        (23, 20),
        (24, 17),
        (27, 15),
        (31, 16),
        (34, 19),
        (34, 23),
        (31, 26),
        (26, 27),
        (23, 26),
        (18, 28),
        (12, 27),
        (8, 24),
        (6, 20),
        (7, 16),
        (9, 14),
        (7, 12),
        (2, 13),
        (1, 10),
        (2, 9),
    ],
    HONEY,
    WOOD_INK,
)
d.polygon(
    [
        (7, 7),
        (8, 4),
        (11, 4),
        (12, 2),
        (14, 5),
        (18, 5),
        (16, 9),
        (17, 11),
        (15, 15),
        (13, 14),
        (14, 9),
        (12, 6),
    ],
    CORAL,
)
d.line([(8, 17), (8, 20), (11, 24), (15, 26)], CREAM, 2)
d.ellipse((26, 18, 31, 23), fill=(0, 0, 0, 0), outline=TIMBER)
d.rounded_rectangle((13, 15, 24, 20), 2, RUST, RED_INK)
d.line((15, 16, 22, 16), CORAL, 2)
d.point((9, 9), WOOD_INK)
d.point((4, 10), CREAM)
art.save(
    "SeahorseRider",
    [(18, 35, 19, 8)],
    [[(8, 35), (17, 31), (32, 32), (38, 35), (26, 38), (13, 38)]],
)
