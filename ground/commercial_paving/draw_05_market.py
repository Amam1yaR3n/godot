from tile_art import atlas, draw, rotations, tile, turn


def field():
    image = tile("#a9ac96")
    pen = draw(image)
    for y in range(0, 32, 8):
        for x in range(0, 32, 8):
            c = ["#bcbda6", "#bfc1ac", "#b6baa3"][(x // 8 + 2 * y // 8) % 3]
            pen.rectangle((x + 1, y + 1, x + 7, y + 7), fill=c)
    return image


def trim(image, side, begin=0, end=31):
    copy = turn(image, -side)
    pen = draw(copy)
    pen.rectangle((begin, 0, end, 4), fill="#b57f6b")
    for x in range(begin, end + 1, 8):
        pen.line((x, 0, x, 4), fill="#997764")
    return turn(copy, side)


core = field()
edge = trim(core, 0)
corner = trim(edge, 3)
gap = trim(trim(core, 0, 0, 5), 0, 26, 31)
shared = core.copy()
draw(shared).rectangle((14, 0, 17, 31), fill="#b98270")
for y in (0, 8, 16, 24):
    draw(shared).line((14, y, 17, y), fill="#9b7666")
half = core.copy()
draw(half).rectangle((0, 0, 3, 31), fill="#c5c5ac")
tiles = (
    [core]
    + rotations(edge)
    + rotations(corner)
    + rotations(gap)
    + rotations(shared)
    + rotations(half)
)
atlas("05_market", tiles)
