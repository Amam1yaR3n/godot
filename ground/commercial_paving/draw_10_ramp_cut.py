from PIL import ImageOps
from tile_art import atlas, draw, rotations, tile


def wing(offset):
    image = tile()
    p = draw(image)
    start = 5 if offset else 0
    outline = [(start, 2), (31, 2), (31, 28), (22, 28), (start, 10)]
    p.polygon(outline, fill="#d2c9b6")
    p.line([(start, 10), (22, 28), (31, 28)], fill="#a69e8f")
    p.line([(start, 9), (22, 27), (31, 27)], fill="#e4d9c3")
    p.line((16, 2, 16, 18), fill="#b9af9c")
    return image


half = tile()
p = draw(half)
p.rectangle((19, 0, 31, 31), fill="#d3cbb9")
p.line((19, 0, 19, 31), fill="#b5a993")
p.line((20, 15, 31, 15), fill="#beb4a1")
tiles = []
for mode in (False, True):
    left = wing(mode)
    tiles += rotations(left) + rotations(ImageOps.mirror(left))
tiles += rotations(half)
atlas("10_ramp_cut", tiles)
