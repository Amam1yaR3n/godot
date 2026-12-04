from native import Drawing, WOOD, HONEY, TIMBER, WOOD_INK

from random import Random

art = Drawing((78, 35), (39, 30))
d = art.d
d.rectangle((2, 5, 75, 31), fill=TIMBER, outline=WOOD_INK)
d.rectangle((3, 6, 74, 12), fill="#936e52")
d.line((3, 6, 74, 6), HONEY)
for x in range(52, 74, 5):
    d.rectangle((x, 15, x + 3, 24), fill="#89674f")
d.polygon(
    [(26, 21), (27, 16), (34, 15), (38, 12), (44, 14), (50, 18), (51, 24), (27, 25)],
    "#665044",
    "#59473c",
)
rng = Random(147)
for _ in range(26):
    x, y = rng.randrange(5, 23), rng.randrange(15, 23)
    d.polygon(
        [(x - 2, y), (x, y - 2), (x + 3, y - 1), (x + 1, y + 1)],
        rng.choice([WOOD, HONEY, "#a1694b", "#b1a16b"]),
    )
for x in [2, 26, 50, 74]:
    d.rectangle((x - 1, 3, x + 2, 26), fill=WOOD, outline=TIMBER)
    d.line((x, 4, x + 1, 4), HONEY)
d.rectangle((2, 23, 76, 32), fill=WOOD, outline=WOOD_INK)
d.line((3, 24, 75, 24), HONEY)
d.line((3, 28, 75, 28), "#85644e")
for x in [2, 26, 50, 74]:
    d.rectangle((x - 1, 22, x + 2, 33), fill="#997052", outline=TIMBER)
    d.line((x, 23, x + 1, 23), HONEY)
art.save(
    "CompostBays",
    [(39, 25, 74, 20)],
    [[(2, 30), (12, 21), (74, 22), (86, 30), (77, 34), (10, 34)]],
)
