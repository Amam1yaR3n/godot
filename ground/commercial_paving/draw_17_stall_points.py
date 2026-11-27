from tile_art import atlas, draw, rotations, tile


def mark(style):
    image = tile()
    p = draw(image)
    if style != "pin":
        p.line([(5, 13), (5, 5), (13, 5)], fill="#ded0ab", width=2)
        p.point((10, 5), fill="#b9b89d")
    if style != "paint":
        p.rectangle((1, 1, 4, 4), fill="#978257")
        p.rectangle((2, 2, 3, 3), fill="#d9b87b")
    return image


box = tile()
p = draw(box)
p.rectangle((11, 9, 22, 21), fill="#797e6c", outline="#606858")
p.line((12, 10, 21, 10), fill="#b6b89a")
p.rectangle((14, 11, 19, 12), fill="#a9a88e")
p.line((15, 19, 18, 19), fill="#cfb98a")
tiles = (
    rotations(mark("both")) + rotations(mark("pin")) + rotations(mark("paint")) + [box]
)
atlas("17_stall_points", tiles)
