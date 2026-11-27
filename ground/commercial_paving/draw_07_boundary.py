from PIL import Image, ImageDraw
from tile_art import atlas, draw, rotations, sample, tile


def boundary(kind):
    stone = sample("01_promenade", 0)
    walk = tile("#fff0d4")
    draw(walk).line((15, 0, 15, 31), fill="#ddcbb0")
    mask = Image.new("1", (32, 32))
    mark = ImageDraw.Draw(mask)
    if kind == "outer":
        mark.rectangle((0, 0, 15, 15), fill=1)
        path = [(0, 16), (16, 16), (16, 0)]
    elif kind == "inner":
        mark.rectangle((0, 0, 31, 15), fill=1)
        mark.rectangle((0, 0, 15, 31), fill=1)
        path = [(16, 31), (16, 16), (31, 16)]
    elif kind == "offset":
        mark.polygon([(0, 0), (31, 0), (31, 24), (16, 24), (16, 8), (0, 8)], fill=1)
        path = [(0, 8), (16, 8), (16, 24), (31, 24)]
    else:
        y = 16
        mark.rectangle((0, 0, 31, y), fill=1)
        path = [(0, y), (31, y)]
    stone.paste(walk, (0, 0), mask)
    pen = draw(stone)
    if kind == "tee":
        pen.rectangle((17, 17, 31, 31), fill="#d5aa91")
        pen.line((16, 16, 16, 31), fill="#aaa28e", width=3)
    pen.line(path, fill="#afa58f", width=3)
    pen.line(path, fill="#d2c5aa", width=1)
    return stone


tiles = [
    v
    for kind in ("straight", "outer", "inner", "offset", "tee")
    for v in rotations(boundary(kind))
]
atlas("07_boundary", tiles)
