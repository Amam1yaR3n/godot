from native import Drawing, STEEL, MINT, METAL_INK, CREAM

art = Drawing((25, 48), (12, 44))
d = art.d
d.rounded_rectangle((6, 40, 18, 46), 2, STEEL, METAL_INK)
d.rectangle((10, 24, 14, 42), fill=MINT, outline=METAL_INK)
d.polygon(
    [(2, 7), (5, 2), (19, 2), (22, 6), (22, 28), (20, 30), (4, 30), (2, 28)],
    "#719590",
    METAL_INK,
)
d.line((6, 3, 18, 3), "#acc0ad")
d.rectangle((4, 8, 20, 27), fill="#526d69", outline=METAL_INK)
d.rectangle((6, 10, 18, 25), fill="#c9bda0", outline="#7b7b68")
d.line([(9, 21), (9, 25), (11, 27), (13, 27), (15, 24)], METAL_INK)
d.line((8, 13, 8, 21), METAL_INK, 2)
for y in [12, 19]:
    d.rounded_rectangle((6, y, 10, y + 3), 1, STEEL, METAL_INK)
d.line((12, 12, 16, 12), "#8c8a76")
for y in [15, 18, 21]:
    for x in [12, 15]:
        d.rectangle((x, y, x + 1, y + 1), fill="#837f6c")
        d.point((x, y), CREAM)
art.save(
    "StreetPayphone",
    [(12, 43, 13, 7)],
    [[(5, 44), (11, 40), (22, 39), (36, 43), (30, 46), (9, 46)]],
)
