from PIL import ImageOps
from tile_art import atlas, draw, rotations, tile


def crossing(kind):
    image = tile()
    p = draw(image)
    start = 8 if kind == "left" else 0
    p.polygon([(start, 5), (31, 5), (31, 26), (0, 26), (0, 16)], fill="#d4cebb")
    p.line([(0, 26), (31, 26)], fill="#b7ae99")
    p.line([(start, 5), (31, 5)], fill="#92958a")
    for x in range(start + 2, 32, 4):
        p.point((x, 5), fill="#686f69")
    p.line((17, 6, 17, 25), fill="#bcb5a4")
    if kind == "track":
        for x in (6, 9, 11, 24, 27):
            p.line((x, 7, x, 25), fill="#c5c1b0")
    return image


left = crossing("left")
tiles = []
for image in (left, crossing("field"), crossing("track"), ImageOps.mirror(left)):
    tiles += rotations(image)
atlas("12_drive_crossing", tiles)
