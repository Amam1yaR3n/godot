from native import Drawing, TIMBER, STEEL, MINT, METAL_INK, RUST, CREAM

art = Drawing((40, 59), (9, 55))
d = art.d
d.rounded_rectangle((2, 51, 16, 57), 2, MINT, METAL_INK)
d.polygon(
    [(6, 53), (6, 5), (9, 2), (34, 2), (34, 8), (12, 8), (12, 53)], STEEL, METAL_INK
)
d.line([(8, 50), (8, 6), (10, 4), (31, 4)], MINT)
d.polygon([(12, 8), (19, 8), (12, 15)], "#86978b", METAL_INK)
d.point((14, 10), CREAM)
d.line((28, 8, 28, 19), TIMBER, 2)
d.rectangle((26, 11, 30, 15), outline=TIMBER)
d.ellipse((19, 17, 37, 35), fill=MINT, outline=METAL_INK)
d.ellipse((21, 19, 35, 33), fill=CREAM, outline="#817d69")
for x, y in [(28, 20), (23, 26), (33, 26), (28, 32)]:
    d.point((x, y), TIMBER)
d.line((28, 26, 31, 22), METAL_INK)
d.point((28, 26), RUST)
d.line(
    [(28, 35), (28, 38), (26, 41), (26, 44), (28, 46), (31, 45), (32, 42)], METAL_INK, 3
)
d.line([(28, 37), (27, 41), (27, 44), (29, 45)], MINT)
art.save(
    "CatchScale",
    [(9, 54, 14, 8)],
    [[(3, 54), (9, 50), (31, 50), (44, 54), (33, 56), (10, 57)]],
)
