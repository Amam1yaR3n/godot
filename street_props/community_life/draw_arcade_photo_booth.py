from native import (
    Drawing,
    WOOD,
    HONEY,
    TIMBER,
    WOOD_INK,
    STEEL,
    MINT,
    METAL_INK,
    CORAL,
    RUST,
    RED_INK,
    CREAM,
)

art = Drawing((44, 61), (22, 56))
d = art.d
for x in [4, 34]:
    d.rectangle((x, 50, x + 5, 59), fill=STEEL, outline=METAL_INK)
d.rectangle((3, 10, 40, 56), fill=CREAM, outline=TIMBER)
d.rectangle((18, 13, 38, 53), fill="#69665d", outline=WOOD_INK)
d.rectangle((19, 47, 37, 52), fill="#948a74")
d.rectangle((22, 41, 24, 50), fill=STEEL, outline=METAL_INK)
d.rounded_rectangle((19, 39, 28, 43), 2, CORAL, RED_INK)
d.polygon(
    [(28, 13), (38, 13), (38, 49), (35, 50), (32, 49), (29, 50), (27, 49)],
    CORAL,
    RED_INK,
)
d.line((31, 14, 30, 47), RUST, 2)
d.line((35, 14, 35, 47), "#cf9077")
d.line((28, 46, 37, 46), HONEY)
d.rectangle((18, 12, 38, 14), fill=WOOD, outline=TIMBER)
d.polygon([(1, 8), (4, 2), (39, 2), (42, 8), (42, 12), (1, 12)], STEEL, METAL_INK)
d.rectangle((4, 4, 38, 8), fill=MINT)
d.rectangle((5, 17, 15, 28), outline="#b5aa8e")
d.rectangle((7, 21, 13, 25), fill=STEEL)
d.point((10, 23), CREAM)
d.line((8, 20, 10, 20), STEEL)
d.rectangle((6, 32, 14, 35), fill=STEEL, outline=METAL_INK)
d.rectangle((8, 35, 12, 45), fill="#efe4c9", outline="#a49c84")
for y in [36, 38, 40, 42]:
    d.line((9, y, 11, y), "#819391")
art.save(
    "ArcadePhotoBooth",
    [(22, 51, 37, 17)],
    [[(3, 55), (16, 45), (40, 47), (58, 55), (48, 59), (11, 59)]],
)
