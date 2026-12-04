from native import Drawing, WOOD, HONEY, TIMBER, STEEL, METAL_INK, CORAL, RED_INK, CREAM

from random import Random

art = Drawing((202, 48), (101, 24))
d = art.d
d.rectangle((1, 2, 200, 45), fill=WOOD, outline=TIMBER)
d.rectangle((4, 6, 197, 40), fill="#ddc7a3", outline="#a78966")
d.line((4, 3, 197, 3), HONEY)
d.line((3, 42, 198, 42), HONEY)
random = Random(3157)
for _ in range(60):
    x, y = random.randrange(7, 193), random.randrange(8, 39)
    d.line((x, y, x + random.randrange(1, 4), y), random.choice(["#d4bd97", "#e6d1af"]))
for x in [2, 51, 101, 151, 198]:
    for y in [2, 41]:
        d.rectangle((x - 1, y - 1, x + 2, y + 3), fill=WOOD, outline=TIMBER)
        d.line((x, y, x + 1, y), HONEY)
for x, y, r, color, ink in [
    (18, 18, 3, CORAL, RED_INK),
    (26, 29, 3, STEEL, METAL_INK),
    (40, 17, 3, CORAL, RED_INK),
    (31, 20, 2, CREAM, TIMBER),
]:
    d.ellipse((x - r + 1, y - r + 2, x + r + 1, y + r + 1), fill="#bea783")
    d.ellipse((x - r, y - r, x + r, y + r), fill=color, outline=ink)
    d.point((x - 1, y - 1), CREAM)
art.save("BocceLane", ground=True, wheel_contact=True)
