from tile_art import atlas, draw, rotations, sample


def mouth(kind):
    image = sample("06_service", 1)
    stone = sample("01_promenade", 0)
    image.paste(stone.crop((0, 19, 32, 32)), (0, 19))
    p = draw(image)
    p.rectangle((0, 10, 31, 18), fill="#c7bba3")
    p.line((0, 10, 31, 10), fill="#aba58f")
    p.line((0, 18, 31, 18), fill="#a7a391")
    for x in (5, 17, 27):
        p.line((x, 11, x, 17), fill="#afa790")
    if kind == "narrow":
        for x0, x1 in [(0, 3), (28, 31)]:
            p.rectangle((x0, 0, x1, 22), fill="#b4ac98")
    elif kind in ("left", "right"):
        x = 0 if kind == "left" else 28
        p.rectangle((x, 0, x + 3, 19), fill="#b3aa95")
    return image


tiles = [v for k in ("narrow", "left", "middle", "right") for v in rotations(mouth(k))]
atlas("11_alley_mouth", tiles)
