from tile_art import atlas, draw, tile, turn


def inset(long):
    image = tile()
    p = draw(image)
    x0, y0, x1, y1 = (2, 7, 29, 24) if long else (4, 5, 27, 26)
    p.rectangle((x0, y0, x1, y1), outline="#93968a")
    p.line((x0 + 1, y0 + 1, x1 - 1, y0 + 1), fill="#c7c9b6")
    for x in (x0 + 3, x1 - 3):
        p.line((x, 14, x, 16), fill="#6d766d")
        p.point((x + 1, 16), fill="#c9c7b4")
    return image


tiles = [inset(False), inset(True), turn(inset(True), 1)]
atlas("16_inset_cover", tiles)
