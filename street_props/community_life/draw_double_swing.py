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


def draw():
    art = Drawing((112, 67), (55, 58))
    d = art.d
    for x, side in [(13, 1), (97, -1)]:
        for end, y, tone in [(x + side * 7, 46, TIMBER), (x - side * 8, 62, WOOD)]:
            d.polygon(
                [(x - 3, 6), (x + 3, 6), (end + 3, y), (end - 3, y)], tone, WOOD_INK
            )
            if y == 62:
                d.line([(x - 1, 10), (end - 2, y - 2)], HONEY, 2)
            d.rectangle((end - 3, y - 3, end + 3, y), fill=STEEL, outline=METAL_INK)
    d.rounded_rectangle((9, 2, 101, 9), radius=2, fill=STEEL, outline=METAL_INK)
    d.line((12, 3, 98, 3), MINT, 2)
    for x in [10, 94]:
        d.rectangle((x, 1, x + 7, 10), fill=STEEL, outline=METAL_INK)
        d.line((x + 1, 2, x + 6, 2), MINT)
        d.point((x + 4, 7), CREAM)
    for left, right, y in [(27, 46, 43), (64, 83, 49)]:
        for x in [left, right]:
            d.rectangle((x - 2, 9, x + 2, 12), fill=STEEL, outline=METAL_INK)
            d.line((x, 12, x, y), METAL_INK)
            for link in range(14, y - 2, 4):
                d.line((x + 1, link, x + 1, link + 1), STEEL)
        d.rounded_rectangle(
            (left - 3, y - 2, right + 3, y + 4), radius=2, fill=RUST, outline=RED_INK
        )
        d.rectangle((left - 2, y - 1, right + 2, y + 1), fill=CORAL)
        for x in [left, right]:
            d.point((x, y - 1), METAL_INK)
    art.save(
        "DoubleSwing",
        [
            (5, 61, 8, 6),
            (105, 61, 8, 6),
            (20, 46, 7, 5),
            (90, 46, 7, 5),
            (36, 52, 23, 6),
            (73, 56, 23, 6),
        ],
        [
            [(3, 61), (18, 44), (43, 47), (21, 52), (10, 63)],
            [(87, 46), (96, 45), (123, 53), (114, 54), (105, 63), (100, 62)],
            [(38, 52), (61, 52), (66, 55), (42, 55)],
            [(76, 57), (100, 57), (103, 60), (80, 60)],
        ],
    )


if __name__ == "__main__":
    draw()
