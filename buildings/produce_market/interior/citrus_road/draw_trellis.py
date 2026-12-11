"""The orchard window, hanging lattice and removable citrus stems in the tasting alcove."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def window():
    image = Image.new("RGBA", (57, 46))
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((1, 1, 55, 43), 2, "#b79a72", "#736750")
    d.rectangle((3, 3, 53, 41), "#b4c8b6", outline="#889e8f")
    d.polygon([(4, 28), (14, 24), (21, 25), (32, 21), (43, 23),
               (52, 19), (52, 40), (4, 40)], "#a4baa5")
    d.line((5, 6, 50, 6), "#c9d1bb")
    d.rectangle((0, 42, 56, 45), "#ba9d74", outline="#806e57")
    d.line((2, 43, 54, 43), "#e3cba1")
    return image


def lattice():
    image = Image.new("RGBA", (55, 43))
    d = ImageDraw.Draw(image)
    for x in (3, 49):
        d.rounded_rectangle((x, 0, x + 4, 5), 1, "#b59365", outline="#806c4f")
        d.point((x + 2, 2), "#6f6050")
    for x in (1, 12, 22, 32, 42, 51):
        d.rectangle((x, 4, x + 2, 40), "#af9069", outline="#917858")
        d.line((x + 1, 5, x + 1, 39), "#c3a579")
    for y in (4, 13, 22, 31, 40):
        d.rectangle((0, y, 54, y + 2), "#b99769", outline="#887154")
        d.line((1, y + 1, 53, y + 1), "#ceb083")
        for x in (2, 52):
            d.point((x, y + 1), "#92775a")
    return image


def leaf(d, points, face):
    d.polygon(points, face, "#617451")
    d.line((points[0], points[len(points) // 2]), "#9cab71")


def hanging_branch():
    image = Image.new("RGBA", (25, 38))
    d = ImageDraw.Draw(image)
    d.line([(9, 0), (9, 5), (12, 10), (12, 15), (16, 21), (16, 26), (21, 32)],
           "#6c704c", 2)
    d.line([(11, 8), (6, 10), (3, 13)], "#798051")
    leaf(d, [(8, 7), (9, 12), (6, 17), (1, 20), (1, 14), (3, 9)], "#839560")
    leaf(d, [(11, 10), (16, 10), (21, 13), (23, 17), (17, 17), (13, 15)], "#8d9c64")
    d.line([(13, 14), (11, 19), (8, 22)], "#69764e")
    d.ellipse((4, 20, 14, 31), "#d49c59", "#9c784b")
    d.arc((6, 22, 12, 29), 170, 259, "#edbb76", 2)
    d.line((8, 21, 10, 21), "#77804e")
    leaf(d, [(13, 17), (16, 19), (18, 24), (16, 28), (13, 25), (11, 21)], "#91a16a")
    leaf(d, [(18, 25), (21, 26), (24, 30), (24, 34), (21, 33), (18, 30)], "#84945d")
    d.line((20, 31, 18, 35, 16, 37), "#73804f")
    return image


def short_branch():
    image = Image.new("RGBA", (22, 28))
    d = ImageDraw.Draw(image)
    d.line([(12, 0), (12, 4), (9, 10), (11, 16), (7, 23)], "#727951", 2)
    leaf(d, [(11, 4), (15, 5), (19, 9), (20, 13), (15, 12), (12, 9)], "#93a06a")
    leaf(d, [(10, 8), (10, 12), (6, 17), (1, 18), (2, 13), (5, 10)], "#819460")
    leaf(d, [(10, 15), (15, 16), (18, 20), (19, 23), (14, 22), (11, 19)], "#899c66")
    leaf(d, [(8, 20), (9, 23), (7, 26), (3, 27), (4, 23)], "#82955e")
    return image


def laden_branch():
    image = Image.new("RGBA", (24, 41))
    d = ImageDraw.Draw(image)
    d.line([(17, 0), (16, 7), (12, 12), (13, 18), (10, 24), (9, 31)],
           "#6d754e", 2)
    leaf(d, [(16, 5), (18, 6), (22, 10), (23, 16), (18, 13), (15, 10)], "#91a16b")
    leaf(d, [(13, 9), (12, 13), (7, 16), (1, 16), (4, 11), (8, 9)], "#82955f")
    leaf(d, [(12, 17), (18, 17), (21, 21), (22, 26), (16, 23), (13, 20)], "#869a65")
    d.line([(11, 22), (8, 25), (6, 27)], "#728052")
    d.ellipse((1, 26, 12, 38), "#d59b57", "#a07d4e")
    d.arc((3, 28, 10, 36), 175, 255, "#edbb76", 2)
    d.line([(4, 27), (6, 26), (8, 27)], "#778453")
    leaf(d, [(10, 25), (14, 27), (16, 31), (15, 36), (11, 32), (9, 29)], "#93a26c")
    return image


def draw():
    for name, image in (("orchard_window", window()), ("citrus_trellis", lattice()),
                        ("hanging_branch", hanging_branch()), ("short_branch", short_branch()),
                        ("laden_branch", laden_branch())):
        image.save(HERE / (name + ".png"))


if __name__ == "__main__":
    draw()
