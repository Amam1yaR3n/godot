from native import Drawing, HONEY, TIMBER, STEEL, MINT, METAL_INK, CORAL, RED_INK

art = Drawing((32, 43), (16, 38))
d = art.d
for x in [5, 20]:
    d.rectangle((x, 34, x + 7, 40), fill=CORAL, outline=RED_INK)
body = [
    (6, 11),
    (25, 11),
    (28, 17),
    (30, 24),
    (29, 31),
    (26, 36),
    (21, 38),
    (10, 38),
    (5, 35),
    (2, 29),
    (2, 20),
]
d.polygon(body, "#608b85", METAL_INK)
d.polygon(
    [
        (6, 14),
        (22, 15),
        (26, 18),
        (26, 26),
        (23, 32),
        (17, 34),
        (7, 32),
        (4, 27),
        (4, 19),
    ],
    "#82a6a0",
)
for y in [18, 30]:
    line = [(3, y), (9, y + 2), (22, y + 2), (28, y)]
    d.line(line, METAL_INK, 2)
    d.line([(x, y - 1) for x, y in line], STEEL)
d.ellipse((3, 7, 28, 16), fill=STEEL, outline=METAL_INK)
d.ellipse((6, 9, 25, 14), fill="#465d59")
for x in range(8, 25, 3):
    d.line((x, 11, x, 12), "#71837a")
d.line([(15, 10), (15, 5), (17, 3), (24, 3)], METAL_INK, 4)
d.line([(15, 9), (15, 5), (17, 3), (23, 3)], MINT, 2)
d.line([(13, 28), (19, 28)], TIMBER, 3)
d.line([(16, 28), (16, 32), (19, 32), (19, 35)], TIMBER, 3)
d.line([(14, 28), (17, 28)], HONEY)
d.line([(16, 30), (16, 32), (19, 32), (19, 34)], "#d5b573")
art.save(
    "RainBarrel",
    [(16, 36, 25, 12)],
    [[(4, 37), (10, 32), (27, 31), (39, 36), (36, 40), (12, 41)]],
)
