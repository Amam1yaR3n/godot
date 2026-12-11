from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def wood_post(d, x, y, height=21):
    d.rectangle((x + 1, y + 2, x + 5, y + height - 1), fill="#665645")
    d.rectangle((x + 2, y + 4, x + 4, y + height - 2), fill="#ac8865")
    d.line((x + 2, y + 5, x + 2, y + height - 5), fill="#c29d74")
    d.rounded_rectangle((x, y, x + 6, y + 5), 1, fill="#75604d")
    d.rectangle((x + 1, y + 1, x + 5, y + 3), fill="#d3b088")


def rail():
    im = Image.new("RGBA", (55, 23))
    d = ImageDraw.Draw(im)
    for y in (5, 13):
        d.rectangle((4, y, 50, y + 4), fill="#536153")
        d.rectangle((5, y + 1, 49, y + 3), fill="#859b7e")
        d.line((6, y + 1, 47, y + 1), fill="#aab59b")
    d.line((12, 8, 16, 8), fill="#b79a77")
    wood_post(d, 0, 0)
    wood_post(d, 48, 0)
    im.save(HERE / "rail.png")


def gate():
    atlas = Image.new("RGBA", (110, 55))
    for opened in (False, True):
        im = Image.new("RGBA", (55, 55))
        d = ImageDraw.Draw(im)
        if opened:
            d.rectangle((5, 4, 8, 38), fill="#596454")
            d.rectangle((6, 5, 7, 32), fill="#9aa78c")
            d.line((8, 11, 8, 36), fill="#7c9279")
            d.line((6,12,7,15),fill="#c1a07a")
            d.line((6, 18, 6, 21), fill="#a38c6f")
        else:
            d.line((8, 44, 46, 35), fill="#596657", width=4)
            d.line((8, 43, 46, 34), fill="#90a183", width=2)
            for y in (34, 43):
                d.rectangle((5, y, 50, y + 4), fill="#546154")
                d.rectangle((6, y + 1, 49, y + 3), fill="#879c80")
                d.line((6, y + 1, 48, y + 1), fill="#aab59b")
                d.line((6, y + 2, 11, y + 2), fill="#51564b")
            d.rectangle((38,35,49,37), fill="#c1a07a", outline="#927b60")
            d.point((40,36), fill="#756b57")
            d.line((44, 38, 50, 38), fill="#826c4c", width=2)
        wood_post(d, 0, 30)
        wood_post(d, 48, 30)
        atlas.paste(im, (55 * int(opened), 0))
    atlas.save(HERE / "gate.png")


def pier():
    im = Image.new("RGBA", (15, 25))
    d = ImageDraw.Draw(im)
    rim = "#796d5d"
    d.rectangle((2, 5, 12, 22), fill=rim)
    d.rectangle((3, 6, 11, 21), fill="#c3b49a")
    d.line((3, 7, 3, 18), fill="#d9cbb1")
    d.line((11, 8, 11, 19), fill="#a69a85")
    d.rectangle((1, 20, 13, 23), fill=rim)
    d.line((2, 21, 12, 21), fill="#d3c4a9")
    d.polygon([(0, 3), (2, 0), (12, 0), (14, 3), (14, 7), (12, 8), (2, 8), (0, 6)], fill=rim)
    d.polygon([(1, 3), (3, 1), (11, 1), (13, 3), (11, 4), (2, 4)], fill="#e0d3b9")
    d.rectangle((2, 5, 12, 6), fill="#b6a992")
    im.save(HERE / "pier.png")


if __name__ == "__main__":
    rail()
    gate()
    pier()
