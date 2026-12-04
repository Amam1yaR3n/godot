from native import Drawing, WOOD, HONEY, TIMBER, STEEL, MINT, METAL_INK, CREAM

art = Drawing((77, 60), (18, 55))
d = art.d
d.ellipse((6, 49, 31, 58), fill=STEEL, outline=METAL_INK)
d.rounded_rectangle((10, 43, 26, 53), 2, MINT, METAL_INK)
d.polygon(
    [
        (15, 33),
        (15, 13),
        (18, 10),
        (45, 10),
        (54, 2),
        (71, 2),
        (72, 7),
        (57, 7),
        (48, 16),
        (22, 16),
        (22, 33),
    ],
    STEEL,
    METAL_INK,
)
d.line([(17, 29), (17, 14), (19, 12), (46, 12), (55, 4), (69, 4)], MINT, 2)
d.line([(23, 30), (36, 16)], METAL_INK, 5)
d.line([(23, 29), (35, 16)], MINT, 2)
d.line([(17, 30), (18, 11), (26, 9), (52, 9), (66, 6)], TIMBER)
d.ellipse((62, 4, 72, 14), fill=HONEY, outline=TIMBER)
d.rectangle((65, 4, 69, 9), fill=STEEL, outline=METAL_INK)
d.line((68, 14, 68, 40), TIMBER, 2)
d.line((68, 15, 68, 38), HONEY)
d.line(
    [(68, 39), (68, 42), (65, 45), (65, 48), (68, 50), (71, 49), (73, 45)], METAL_INK, 3
)
d.line([(67, 44), (66, 46), (67, 48), (70, 49)], MINT)
d.rounded_rectangle((8, 28, 27, 45), 3, STEEL, METAL_INK)
d.rounded_rectangle((11, 32, 24, 41), 2, HONEY, TIMBER)
for x in [14, 17, 20]:
    d.line((x, 33, x + 1, 39), "#967552")
d.line([(12, 37), (7, 38), (6, 43), (2, 43)], METAL_INK, 3)
d.line((1, 43, 5, 43), WOOD, 3)
for x, y in [(18, 13), (12, 30), (24, 43), (10, 53), (26, 54)]:
    d.point((x, y), CREAM)
art.save(
    "DockDavit",
    [(18, 54, 23, 12)],
    [[(6, 54), (17, 48), (33, 49), (49, 54), (37, 58), (13, 58)]],
)
