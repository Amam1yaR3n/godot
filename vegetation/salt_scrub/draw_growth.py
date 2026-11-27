"""Native branch and leaf forms of the island's grey-green coastal scrub."""
from PIL import Image, ImageDraw

from draw_scrub import HERE, tuft


def twig(d, points, width=2):
    d.line(points, fill="#72634f", width=width)
    if width > 2:
        d.line([(x, y - 1) for x, y in points], fill="#aa9172")


def creeping():
    image = Image.new("RGBA", (62, 21))
    d = ImageDraw.Draw(image)
    twig(d, [(1, 14), (8, 15), (13, 13), (21, 16), (30, 14),
             (35, 17), (45, 14), (54, 15), (60, 12)], 3)
    twig(d, [(15, 15), (18, 13), (21, 9)])
    for i, (x, y) in enumerate(((20, 11), (11, 16), (42, 13), (30, 17), (51, 17))):
        tuft(d, x, y, -1 if i % 2 else 1)
    image.save(HERE / "creeping.png")


def half_dry():
    image = Image.new("RGBA", (46, 29))
    d = ImageDraw.Draw(image)
    twig(d, [(18, 25), (23, 20), (25, 15), (31, 11), (36, 10), (41, 6)], 4)
    twig(d, [(21, 24), (28, 21), (33, 17), (39, 17), (43, 13)], 3)
    for pts in ([(31, 11), (33, 7), (31, 4)], [(35, 8), (38, 5), (38, 2)],
                [(32, 18), (32, 14)], [(40, 7), (44, 7)]):
        twig(d, pts, 1)
    d.polygon([(39, 16), (42, 17), (43, 19), (41, 19)], fill="#ad8d68")
    tuft(d, 13, 13)
    tuft(d, 9, 20, -1)
    tuft(d, 19, 23)
    image.save(HERE / "half_dry.png")


def joined():
    image = Image.new("RGBA", (77, 32))
    d = ImageDraw.Draw(image)
    left, right = (22, 26), (54, 20)
    twig(d, [left, (32, 22), (38, 23), (46, 20), right], 3)
    for root, fans in ((right, ((45, 12), (58, 11), (66, 17), (52, 19))),
                        (left, ((13, 16), (27, 15), (38, 19), (16, 23), (26, 25)))):
        for x, y in fans:
            twig(d, [root, ((root[0] + x) // 2, y + 4), (x, y - 2)], 3)
        for i, (x, y) in enumerate(fans):
            tuft(d, x, y, -1 if i % 2 else 1)
    image.save(HERE / "joined.png")


if __name__ == "__main__":
    creeping()
    half_dry()
    joined()
