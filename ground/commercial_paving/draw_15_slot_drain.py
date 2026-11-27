from tile_art import atlas, draw, rotations, tile


def drain(kind):
    image = tile()
    p = draw(image)
    if kind == "elbow":
        points = [(0, 16), (16, 16), (16, 31)]
    elif kind == "cap":
        points = [(7, 16), (31, 16)]
    else:
        points = [(0, 16), (31, 16)]
    p.line(points, fill="#aba995", width=4)
    p.line(points, fill="#626e66", width=2)
    if kind == "grille":
        p.rectangle((5, 13, 26, 19), fill="#818b7e", outline="#69746a")
        for x in range(7, 26, 3):
            p.line((x, 15, x, 18), fill="#515f57")
    if kind == "cap":
        p.rectangle((5, 14, 8, 18), fill="#b6b29d", outline="#858b7e")
    if kind == "outlet":
        p.polygon([(13, 16), (19, 16), (22, 31), (10, 31)], fill="#929b90")
        p.line((13, 30, 17, 17), fill="#68776f")
    return image


tiles = [
    v for k in ("slot", "grille", "elbow", "cap", "outlet") for v in rotations(drain(k))
]
atlas("15_slot_drain", tiles)
