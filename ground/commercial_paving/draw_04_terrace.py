from tile_art import atlas, draw, rotations, tile, turn


def terrace():
    image = tile("#b98e78")
    pen = draw(image)
    colors = ["#d1a58b", "#c99d84", "#c59b85", "#d0a78d"]
    for y in range(0, 32, 8):
        for x in range(0, 32, 8):
            c = colors[(x // 8 + 2 * (y // 8)) % 4]
            pen.rectangle((x + 1, y + 1, x + 7, y + 7), fill=c)
            if (x + y) % 16 == 0:
                pen.line((x, y + 4, x + 7, y + 4), fill="#b98e78")
            else:
                pen.line((x + 4, y, x + 4, y + 7), fill="#b98e78")
    return image


def border(image, quarter):
    image = turn(image, -quarter)
    p = draw(image)
    p.rectangle((0, 0, 31, 5), fill="#d7ad91")
    p.line((0, 5, 31, 5), fill="#ad856e")
    for x in (0, 16):
        p.line((x, 0, x, 4), fill="#b48e76")
    return turn(image, quarter)


plain = terrace()
edge = border(plain, 0)
outside = border(edge, 3)
inside = plain.copy()
draw(inside).rectangle((0, 0, 5, 5), fill="#d7ad91", outline="#b48e76")
opening = plain.copy()
draw(opening).rectangle((0, 0, 31, 5), fill="#c6bba7")
tiles = (
    [plain]
    + rotations(edge)
    + rotations(outside)
    + rotations(inside)
    + rotations(opening)
)
atlas("04_terrace", tiles)
