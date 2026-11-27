from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def swords(d, x, y):
    for dx, dy in [(-5, -6), (-2, -8), (2, -10), (5, -5)]:
        d.polygon(
            [
                (x - 1, y),
                (x + dx // 2 - 1, y + dy // 2),
                (x + dx, y + dy),
                (x + dx // 2 + 1, y + dy // 2),
                (x + 1, y),
            ],
            fill="#505e4b",
        )
        d.line((x, y - 1, x + dx, y + dy + 1), fill="#94a17e")


def concrete(planted=True):
    im = Image.new("RGBA", (55, 26))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 8, 53, 23), 2, fill="#655e55")
    d.rectangle((2, 10, 52, 20), fill="#b8a99b")
    d.line((3, 21, 51, 21), fill="#9c8d82")
    d.rounded_rectangle((0, 7, 54, 16), 2, fill="#756c60")
    d.rounded_rectangle((1, 8, 53, 15), 1, fill="#dacbb8")
    d.rectangle((3, 9, 51, 13), fill="#745d4e")
    if planted:
        for x, y in [(11, 12), (27, 13), (43, 12)]:
            swords(d, x, y)
    else:
        d.rectangle((3, 9, 51, 13), fill="#8c8075")
        d.line((4, 10, 50, 10), fill="#796f66")
        for x in (12, 27, 42):
            d.line((x, 12, x + 1, 12), fill="#5c5a53")
    d.line((3, 14, 51, 14), fill="#e2d5c3")
    im.save(HERE / ("concrete.png" if planted else "empty.png"))


def brick():
    im = Image.new("RGBA", (65, 26))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 4, 64, 23), 2, fill="#754f42")
    d.rectangle((1, 6, 63, 21), fill="#be8169")
    d.rectangle((1, 5, 63, 15), fill="#d59a7b")
    d.rectangle((3, 7, 61, 12), fill="#785f4e")
    for x in range(9, 65, 13):
        d.line((x, 5, x, 6), fill="#a87863")
        d.line((x, 14, x, 16), fill="#a56e59")
        d.line((x, 20, x, 22), fill="#91644f")
    d.line((1, 17, 63, 17), fill="#946956")
    for x in range(3, 63, 13):
        d.line((x, 18, x, 19), fill="#946956")
    for i in range(7):
        x, y = 7 + 8 * i, 8 + (i % 3)
        d.ellipse((x - 4, y - 3, x + 5, y + 3), fill="#55664b")
        d.line((x - 3, y + 1, x, y - 1), fill="#899469", width=2)
        d.line((x + 1, y + 2, x + 4, y), fill="#75845e")
        if i % 3 != 1:
            d.line((x, y - 3, x, y + 1), fill="#dccca4", width=2)
            d.line((x - 1, y - 1, x + 2, y - 1), fill="#f0dfaf")
            d.point((x, y - 1), fill="#b29960")
    im.save(HERE / "brick.png")


def wood():
    im = Image.new("RGBA", (31, 24))
    d = ImageDraw.Draw(im)
    for x in (3, 25):
        d.rectangle((x, 18, x + 3, 22), fill="#684e3e")
    d.rounded_rectangle((0, 9, 30, 20), 1, fill="#674c3d")
    d.rectangle((1, 10, 29, 17), fill="#b78660")
    d.line((2, 15, 28, 15), fill="#90694f")
    d.rectangle((2, 8, 28, 11), fill="#6c5947")
    for x, y in [(5, 6), (10, 3), (14, 7), (19, 6), (25, 8)]:
        d.line((x, y, x, y + 4), fill="#57664b")
        d.ellipse((x - 3, y, x + 1, y + 2), fill="#819164")
        d.ellipse((x, y - 2, x + 2, y), fill="#9da875")
    for x, y in [(18, 4), (24, 6)]:
        d.line((x, y - 2, x, y + 2), fill="#ad7883", width=2)
        d.line((x - 2, y, x + 2, y), fill="#ce939f", width=2)
        d.point((x, y), fill="#e6c88c")
    d.line((1, 12, 29, 12), fill="#cda178")
    for x in (4, 24):
        d.rectangle((x, 11, x + 2, 20), fill="#815f49")
        d.line((x, 12, x, 18), fill="#bc926d")
    im.save(HERE / "wood.png")


if __name__ == "__main__":
    concrete()
    concrete(False)
    brick()
    wood()
