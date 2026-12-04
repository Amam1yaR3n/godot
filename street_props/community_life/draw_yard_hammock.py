from native import Drawing, WOOD, HONEY, TIMBER, WOOD_INK, MINT, CREAM

art = Drawing((84, 40), (42, 35))
d = art.d
bow = [
    (3, 4),
    (4, 13),
    (9, 22),
    (17, 29),
    (27, 33),
    (56, 33),
    (66, 29),
    (74, 22),
    (79, 13),
    (80, 4),
]
for x in (23, 60):
    d.rectangle((x - 2, 29, x + 2, 38), fill=HONEY, outline=TIMBER)
d.line(bow, WOOD_INK, 5)
d.line(bow, WOOD, 3)
d.line([(x, y - 1) for x, y in bow[1:-1]], HONEY)
for pole, spread in [(5, 17), (78, 66)]:
    for y in [9, 13, 17]:
        d.line((pole, 5, spread, y), TIMBER)
    d.point((pole, 5), MINT)
back = [(17, 9), (29, 12), (39, 13), (49, 13), (58, 12), (66, 9)]
rim = [(17, 16), (29, 19), (38, 20), (49, 20), (57, 19), (66, 16)]
hem = [(17, 17), (27, 23), (37, 26), (49, 26), (57, 24), (66, 17)]
d.polygon(back + list(reversed(hem)), CREAM, "#726b54")
for x in [25, 35, 48, 57]:
    y = 12 if x in [25, 57] else 14
    d.polygon([(x, y), (x + 3, y), (x + 4, y + 5), (x + 1, y + 5)], MINT)
    d.polygon([(x, 19), (x + 3, 19), (x + 4, 23), (x + 1, 23)], "#899e86")
d.line(rim, "#958e76")
d.line([(30, 20), (38, 21), (48, 21)], "#f0e0c2")
art.save(
    "YardHammock",
    [(42, 31, 70, 15)],
    [[(14, 31), (24, 27), (65, 26), (84, 31), (72, 36), (26, 38)]],
)
