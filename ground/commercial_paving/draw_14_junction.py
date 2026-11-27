from tile_art import atlas, draw, rotations, sample


def junction(kind):
    image = sample("02_terrazzo", 0)
    p = draw(image)
    p.rectangle((0, 0, 12, 31), fill="#f8e9cc")
    p.line((0, 15, 12, 15), fill="#d8c6a9")
    if kind == "cut":
        p.polygon(
            [(0, 23), (14, 23), (25, 12), (31, 12), (31, 31), (0, 31)], fill="#b3b2a4"
        )
        p.line([(0, 23), (14, 23), (25, 12), (31, 12)], fill="#d6cbb4", width=2)
    elif kind == "ell":
        p.polygon(
            [(10, 0), (15, 0), (15, 16), (31, 16), (31, 21), (10, 21)], fill="#c9bda5"
        )
        p.line([(10, 0), (10, 21), (31, 21)], fill="#acaa99")
    elif kind == "strip":
        p.rectangle((12, 0, 16, 31), fill="#cbbda5")
        p.line((16, 0, 16, 31), fill="#b6a993")
    else:
        p.line((13, 0, 13, 23), fill="#c0b59e", width=3)
        p.rectangle((0, 23, 31, 31), fill="#b9b9ab")
        p.line((0, 23, 31, 23), fill="#e0d4bc", width=2)
    return image


tiles = [v for k in ("cut", "ell", "strip", "tee") for v in rotations(junction(k))]
atlas("14_junction", tiles)
