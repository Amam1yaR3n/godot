from native import Drawing, HONEY, TIMBER, STEEL, MINT, METAL_INK, CREAM

art = Drawing((32, 44), (15, 40))
d = art.d
d.ellipse((7, 36, 23, 42), fill=MINT, outline=METAL_INK)
d.rectangle((12, 21, 18, 39), fill=STEEL, outline=METAL_INK)
d.rectangle((13, 25, 17, 30), fill=HONEY, outline=TIMBER)
d.line((15, 26, 15, 28), METAL_INK)
fork = [(8, 14), (9, 19), (12, 21), (18, 21), (21, 18), (21, 11)]
d.line(fork, TIMBER, 4)
d.line(fork, HONEY, 2)
d.polygon(
    [(3, 9), (7, 7), (24, 2), (28, 3), (30, 7), (29, 11), (12, 16), (6, 16), (3, 14)],
    STEEL,
    METAL_INK,
)
d.polygon([(5, 10), (8, 8), (24, 3), (27, 4), (27, 6), (10, 12)], MINT)
for x, y in [(3, 11), (7, 12)]:
    d.ellipse((x - 1, y - 1, x + 3, y + 3), fill=METAL_INK, outline=STEEL)
    d.point((x, y), MINT)
d.ellipse((18, 10, 23, 15), fill=HONEY, outline=TIMBER)
d.point((20, 12), CREAM)
art.save(
    "ViewingScope",
    [(15, 39, 14, 8)],
    [[(7, 40), (12, 36), (20, 35), (36, 39), (31, 42), (12, 43)]],
)
