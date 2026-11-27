"""Street, wall and walkway lights. Draw all three lighting layers at game scale."""

from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).parent
EDGE = "#464e46"
DARK = "#6c7569"
METAL = "#9b9f8c"
LIGHT = "#c4c6ad"
GLASS = "#e5d7b2"
SUN = (65, 65, 57, 53)


class Lamp:
    def __init__(self, size):
        self.images = [Image.new("RGBA", size) for _ in range(3)]
        self.pen, self.emission, self.shadow = map(ImageDraw.Draw, self.images)

    def save(self, name):
        for layer, suffix in zip(self.images, ("", "_glass", "_shadow")):
            layer.save(OUT / (name + suffix + ".png"))


def residential():
    lamp = Lamp((52, 75))
    d = lamp.pen
    lamp.shadow.line((8, 66, 36, 70, 44, 69), fill=SUN, width=3)
    lamp.shadow.ellipse((38, 67, 50, 71), fill=SUN)
    d.rounded_rectangle((4, 62, 14, 68), 2, fill=DARK, outline=EDGE)
    d.ellipse((4, 61, 14, 65), fill=METAL, outline=EDGE)
    d.polygon([(7, 7), (10, 7), (11, 62), (7, 62)], fill=DARK, outline=EDGE)
    d.line((8, 9, 8, 60), fill=LIGHT)
    d.rounded_rectangle((6, 54, 12, 63), 2, fill=DARK, outline=EDGE)
    d.line((7, 56, 9, 56), fill=METAL)
    d.line([(9, 11), (15, 10), (19, 5), (24, 5), (24, 12)], fill=EDGE, width=3)
    d.line([(10, 10), (15, 9), (19, 4), (24, 4)], fill=METAL)
    d.ellipse((21, 15, 27, 21), fill=GLASS, outline=EDGE)
    lamp.emission.rectangle((23, 17, 25, 19), fill="#ffedc2")
    d.polygon(
        [
            (15, 15),
            (17, 13),
            (22, 11),
            (25, 11),
            (30, 13),
            (32, 15),
            (31, 17),
            (16, 17),
        ],
        fill=METAL,
        outline=EDGE,
    )
    d.line((18, 14, 22, 12), fill=LIGHT)
    d.rounded_rectangle((5, 5, 13, 12), 2, fill=DARK, outline=EDGE)
    d.line((7, 7, 10, 6), fill=LIGHT)
    lamp.save("residential")


def wall_cap():
    lamp = Lamp((20, 14))
    d = lamp.pen
    d.rectangle((2, 9, 12, 11), fill="#a38a61", outline="#615947")
    d.rectangle((3, 5, 11, 9), fill="#b29c70", outline="#655c46")
    d.rectangle((5, 6, 9, 8), fill=GLASS)
    lamp.emission.rectangle((5, 6, 9, 8), fill="#ffedc2")
    d.polygon(
        [(1, 5), (4, 2), (9, 2), (13, 5), (13, 6), (1, 6)], fill=METAL, outline=EDGE
    )
    d.line((4, 6, 10, 6), fill="#8d8b75")
    d.line((4, 3, 8, 3), fill=LIGHT)
    d.point((7, 1), fill="#9a8056")
    lamp.shadow.ellipse((3, 10, 16, 13), fill=SUN)
    lamp.save("wall_cap")


def shielded():
    lamp = Lamp((25, 26))
    d = lamp.pen
    edge = "#51463e"
    d.rounded_rectangle((3, 4, 13, 21), 2, fill="#806753", outline=edge)
    d.line((4, 13, 4, 18), fill="#9e836c")
    d.rectangle((5, 7, 11, 13), fill="#84725c")
    for y in (8, 10, 12):
        d.line((6, y, 10, y), fill=GLASS)
        lamp.emission.line((6, y, 10, y), fill="#ffe4ab")
    d.ellipse((2, 1, 14, 7), fill="#846b58", outline=edge)
    d.line((5, 3, 8, 2), fill="#a68c76")
    d.arc((3, 17, 13, 22), 0, 180, fill=EDGE, width=2)
    lamp.shadow.ellipse((4, 18, 21, 24), fill=SUN)
    lamp.save("shielded")


def step():
    lamp = Lamp((14, 5))
    d = lamp.pen
    d.rounded_rectangle((0, 0, 13, 3), 1, fill="#836c52", outline="#5a5147")
    d.line((3, 1, 10, 1), fill=GLASS)
    d.point((1, 1), fill="#c4ae8a")
    d.point((12, 1), fill="#b29a7e")
    lamp.emission.line((3, 1, 10, 1), fill="#fff0bc")
    lamp.shadow.line((2, 4, 12, 4), fill=SUN)
    lamp.save("step")


if __name__ == "__main__":
    residential()
    wall_cap()
    shielded()
    step()
