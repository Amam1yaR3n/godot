from native import Drawing, TIMBER, STEEL, MINT, METAL_INK, CORAL, RUST, RED_INK, CREAM

art = Drawing((53, 73), (8, 68))
d = art.d
d.rounded_rectangle((2, 64, 14, 70), 2, STEEL, METAL_INK)
d.rectangle((7, 4, 10, 66), fill=MINT, outline=METAL_INK)
d.rectangle((6, 2, 11, 6), fill=STEEL, outline=METAL_INK)
d.rectangle((9, 7, 23, 9), fill=MINT, outline=METAL_INK)
d.line([(22, 9), (21, 14), (10, 23), (21, 29)], TIMBER)
outline = [
    (21, 13),
    (31, 15),
    (41, 18),
    (49, 20),
    (51, 21),
    (50, 25),
    (42, 25),
    (33, 27),
    (22, 29),
]
d.polygon(outline, CORAL, RED_INK)
for section in [
    [(29, 16), (34, 17), (35, 25), (30, 26)],
    [(41, 19), (46, 20), (46, 24), (42, 24)],
]:
    d.polygon(section, CREAM)
d.line([(24, 27), (30, 26), (34, 26)], RUST)
d.ellipse((18, 13, 24, 29), fill=MINT, outline=METAL_INK)
d.ellipse((19, 15, 22, 27), fill="#8c7861")
art.save(
    "HarborWindsock",
    [(8, 67, 13, 7)],
    [[(3, 68), (9, 63), (45, 63), (53, 65), (17, 68), (11, 70)]],
)
