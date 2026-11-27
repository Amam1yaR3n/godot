from tile_art import atlas, draw, rotations, tile


def concrete(kind):
    image = tile("#c0c2b7" if kind != "repair" else "#adb4ac")
    p = draw(image)
    if kind in ("h", "cross", "half", "repair"):
        p.line((0, 0, 31, 0), fill="#949d95")
        p.line((0, 1, 31, 1), fill="#cdcec1")
    if kind in ("v", "cross", "repair"):
        p.line((0, 0, 0, 31), fill="#969e96")
    if kind == "half":
        p.line((0, 16, 31, 16), fill="#9da39a")
    if kind == "road":
        p.rectangle((0, 23, 31, 31), fill="#92a2ae")
        p.line((0, 22, 31, 22), fill="#899492")
    if kind == "repair":
        for x, y in [(25, 5), (7, 19), (4, 21)]:
            p.point((x, y), fill="#9ba69e")
    return image


tiles = [concrete(k) for k in ("plain", "h", "v", "cross", "repair")]
tiles += rotations(concrete("half")) + rotations(concrete("road"))
atlas("06_service", tiles)
