from PIL import ImageOps
from tile_art import atlas, draw, rotations, tile


def transit(kind):
    image = tile("#d7d6c8")
    pen = draw(image)
    pen.line((0, 0, 31, 0), fill="#b1b6ab")
    pen.line((8, 0, 8, 20), fill="#bfc1b5")
    top = 25 if kind == "narrow" else 20
    if kind != "break":
        start = 8 if kind == "end" else 0
        pen.rectangle((start, top, 31, 30), fill="#93a8a6")
        pen.line((start, top, 31, top), fill="#788e90")
        for x in range(start + 4, 32, 16):
            pen.line((x, top + 1, x, 30), fill="#7e9798")
        pen.line((start, top + 1, 31, top + 1), fill="#a6bab4")
    if kind == "break":
        pen.line((0, 23, 31, 23), fill="#c2c3b6")
    return image


tiles = [
    rot
    for kind in ("run", "end", "narrow", "break")
    for rot in rotations(transit(kind))
]
tiles += rotations(ImageOps.mirror(transit("end")))
atlas("03_transit", tiles)
