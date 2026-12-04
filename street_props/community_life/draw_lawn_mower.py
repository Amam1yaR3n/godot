from native import Drawing, HONEY, TIMBER, MINT, METAL_INK, CORAL, RUST, RED_INK, CREAM

art = Drawing((45, 36), (22, 31))
d = art.d
d.line([(21, 20), (34, 3), (40, 5)], METAL_INK, 2)
d.polygon([(21, 20), (30, 16), (37, 18), (36, 30), (24, 31)], "#87947b", METAL_INK)
d.line([(23, 21), (29, 18), (35, 19)], MINT)
d.rounded_rectangle((2, 22, 26, 31), 3, RUST, RED_INK)
d.polygon([(3, 24), (7, 20), (22, 20), (25, 23), (23, 26), (4, 26)], CORAL, RED_INK)
d.rounded_rectangle((8, 16, 19, 23), 2, CREAM, TIMBER)
d.rectangle((10, 15, 14, 16), fill=METAL_INK)
d.line((11, 21, 16, 21), TIMBER)
d.line([(24, 25), (30, 21), (41, 6), (40, 4)], METAL_INK, 3)
d.line([(25, 24), (30, 21), (40, 7)], MINT)
d.line((33, 3, 40, 4), TIMBER, 3)
for x in [7, 23]:
    d.ellipse((x - 3, 27, x + 3, 33), fill="#555951", outline="#3f4841")
    d.ellipse((x - 1, 29, x + 1, 31), fill=HONEY)
art.save(
    "LawnMower",
    [(20, 29, 34, 12)],
    [[(2, 30), (13, 25), (35, 26), (44, 31), (38, 34), (10, 34)]],
)
