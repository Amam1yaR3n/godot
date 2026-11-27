from tile_art import atlas, draw, rotations, tile


def fixture(kind, lit):
    image = tile()
    p = draw(image)
    if kind == "dot":
        if lit:
            p.ellipse((10, 10, 21, 21), fill=(236, 185, 106, 32))
            p.ellipse((14, 14, 17, 17), fill="#f6dca0")
        else:
            p.ellipse((12, 12, 19, 19), fill="#859086", outline="#768078")
            p.ellipse((14, 14, 17, 17), fill="#c7c9af")
    else:
        path = {
            "line": [(0, 16), (31, 16)],
            "bend": [(0, 16), (16, 16), (16, 31)],
            "end": [(0, 16), (19, 16)],
        }[kind]
        if lit:
            p.line(path, fill=(238, 179, 88, 35), width=7)
            p.line(path, fill="#f3d598", width=2)
        else:
            p.line(path, fill="#7d867c", width=4)
            p.line(path, fill="#c7c8b0", width=2)
    return image


tiles = [
    v
    for lit in (False, True)
    for k in ("dot", "line", "bend", "end")
    for v in rotations(fixture(k, lit))
]
atlas("19_paver_lights", tiles)
