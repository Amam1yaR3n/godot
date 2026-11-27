from tile_art import atlas, draw, tile, turn


def plaque(stop, heading):
    image = tile()
    p = draw(image)
    p.rounded_rectangle((3, 8, 28, 23), radius=2, fill="#b39a6e", outline="#897b60")
    p.line((5, 9, 26, 9), fill="#d9c092")
    p.line([(6, 16), (8, 14), (10, 14), (12, 16), (14, 16)], fill="#606c62")
    for i in range(stop + 1):
        p.line((7 + i * 3, 19, 7 + i * 3, 20), fill="#706f59")
    arrow = tile()
    a = draw(arrow)
    a.line((12, 16, 20, 16), fill="#53655e", width=2)
    a.line([(17, 13), (20, 16), (17, 19)], fill="#53655e", width=2)
    rotated = turn(arrow, heading)
    image.alpha_composite(rotated, (5, -1))
    p.point((5, 11), fill="#e5cc9e")
    p.point((26, 21), fill="#8d7b5a")
    return image


tiles = [plaque(s, h) for s in range(3) for h in range(4)]
atlas("20_mile_plaque", tiles)
