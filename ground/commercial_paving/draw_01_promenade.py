from tile_art import atlas, draw, rotations, tile, turn


def slab(phase, variant):
    colors = ["#d7cebb", "#d5ccba", "#c8c6b7"]
    image = tile(colors[variant])
    pen = draw(image)
    pen.line((0, 0, 31, 0), fill="#b0aa9d")
    pen.line((0, 1, 31, 1), fill="#e0d8c5")
    if phase == 0:
        pen.line((0, 1, 0, 31), fill="#b3ad9e")
        pen.line((1, 2, 1, 30), fill="#ddd4c2")
    if variant:
        for x, y in [(9, 12), (26, 23), (18, 29)]:
            pen.point((x, y), fill="#bdb8a8")
    return image


tiles = [slab(p, v) for v in range(3) for p in range(2)]
tiles += [turn(image, 1) for image in tiles]
half = slab(0, 0)
draw(half).line((16, 1, 16, 31), fill="#b0aa9d")
edge = slab(1, 0)
draw(edge).rectangle((0, 24, 31, 31), fill="#c6bda9", outline="#b4aa98")
tiles += rotations(half) + rotations(edge)
atlas("01_promenade", tiles)
