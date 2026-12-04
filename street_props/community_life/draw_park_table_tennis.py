from native import Drawing, STEEL, MINT, METAL_INK, CREAM

art = Drawing((78, 45), (39, 38))
d = art.d
for x in [11, 55]:
    d.rounded_rectangle((x, 20, x + 11, 41), 2, "#b1aa92", "#716f60")
    d.rectangle((x + 1, 26, x + 8, 37), fill="#c6bda3")
d.rounded_rectangle((2, 9, 75, 31), 2, "#567c79", "#455f59")
d.rectangle((3, 9, 74, 26), fill="#7fa29a", outline="#4f7069")
d.rectangle((5, 11, 72, 24), outline="#e6e0c7")
d.line((6, 17, 71, 17), "#d4d8bc")
d.line((4, 28, 73, 28), "#678984")
d.rectangle((38, 5, 41, 27), fill=STEEL, outline=METAL_INK)
d.line((39, 6, 39, 24), CREAM)
for y in range(8, 25, 3):
    d.point((40, y), MINT)
d.rectangle((37, 24, 42, 29), fill=MINT, outline=METAL_INK)
art.save(
    "ParkTableTennis",
    [(39, 32, 72, 21)],
    [[(8, 37), (19, 27), (71, 28), (84, 35), (76, 41), (23, 43)]],
)
