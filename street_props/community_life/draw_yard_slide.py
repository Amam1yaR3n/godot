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
)


def draw():
    art = Drawing((89, 61), (43, 55))
    d = art.d
    for x, bottom in [(13, 48), (37, 53)]:
        d.rectangle((x, 20, x + 3, bottom), fill=STEEL, outline=METAL_INK)
    for y in [30, 37, 44, 51]:
        x = 12 - (y - 30) // 3
        d.rectangle((x, y, x + 13, y + 3), fill=HONEY, outline=TIMBER)
    for x in [6, 20]:
        d.polygon([(x + 5, 23), (x + 8, 23), (x - 1, 56), (x - 5, 56)], WOOD, WOOD_INK)
    d.rectangle((11, 17, 39, 27), fill=STEEL, outline=METAL_INK)
    d.rectangle((12, 18, 38, 22), fill=MINT)
    for x, y in [(16, 3), (10, 9)]:
        d.line(
            [
                (x, y + 13),
                (x, y + 2),
                (x + 2, y),
                (x + 21, y),
                (x + 23, y + 2),
                (x + 23, y + 13),
            ],
            METAL_INK,
            4,
        )
        d.line([(x, y + 13), (x, y + 2), (x + 2, y), (x + 20, y)], MINT, 2)
        d.line((x + 9, y + 2, x + 9, y + 12), STEEL, 2)
    back = [(36, 16), (42, 16), (73, 40), (82, 40), (85, 43)]
    front = [(34, 23), (40, 23), (72, 49), (82, 49), (85, 51)]
    d.polygon(back + list(reversed(front)), fill=CORAL, outline=RED_INK)
    d.line(back, RUST, 3)
    d.line([(37, 17), (42, 17), (73, 41), (82, 41)], "#dea38a")
    d.polygon(
        front + [(85, 55), (70, 55), (39, 29), (34, 29)], fill=RUST, outline=RED_INK
    )
    d.line(front[:-1], "#d89377")
    art.save(
        "YardSlide",
        [(12, 53, 17, 8), (38, 51, 6, 7), (76, 52, 17, 10)],
        [
            [(5, 53), (20, 46), (48, 46), (62, 53), (53, 55), (27, 50), (13, 57)],
            [(59, 50), (77, 46), (92, 52), (78, 56)],
        ],
    )


if __name__ == "__main__":
    draw()
