from tile_art import atlas, draw, rotations, tile


def field(shift):
    image = tile("#e8d8bc")
    pen = draw(image)
    for x, y, c in [
        (4, 9, "#baad9e"),
        (12, 23, "#d1bca7"),
        (27, 5, "#c4b9a8"),
        (22, 17, "#bfb7a7"),
        (7, 30, "#d3c5b0"),
    ]:
        x, y = (x + shift * 11) % 32, (y + shift * 7) % 32
        pen.line((x, y, x + (shift == 1), y), fill=c)
    return image


def band(points):
    image = field(0)
    pen = draw(image)
    pen.line(points, fill="#ac7769", width=3)
    pen.line(points, fill="#c68d76", width=1)
    return image


tiles = [field(i) for i in range(3)]
tiles += rotations(band([(0, 16), (31, 16)]))
tiles += rotations(band([(0, 16), (16, 16), (16, 0)]))
cap = band([(0, 16), (17, 16)])
draw(cap).rectangle((16, 14, 19, 18), fill="#b49369")
tiles += rotations(cap)
for side in (0, 1):
    door = field(side)
    draw(door).rectangle((0, 7, 31, 9), fill="#b17c6d")
    draw(door).rectangle(
        (29 if side == 0 else 0, 7, 31 if side == 0 else 2, 12), fill="#bd995f"
    )
    tiles.append(door)
atlas("02_terrazzo", tiles)
