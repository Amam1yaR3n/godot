from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def timber():
    im = Image.new("RGBA", (13, 23))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 3, 11, 21), 2, fill="#6f5a4b")
    d.rectangle((2, 4, 10, 19), fill="#af9277")
    d.line((9, 5, 9, 19), fill="#957b67", width=2)
    d.line((3, 9, 3, 16), fill="#c4a98a")
    d.line((2, 7, 8, 7), fill="#dfc5a0")
    d.ellipse((1, 1, 11, 5), fill="#d0b595", outline="#74624f")
    d.line((4, 3, 7, 2), fill="#a78a70")
    d.line((6, 13, 6, 17), fill="#9d8069")
    im.save(HERE / "timber.png")


def flex():
    im = Image.new("RGBA", (11, 23))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 17, 10, 21), fill="#5c5b56", outline="#464842")
    d.rounded_rectangle((3, 0, 7, 18), 2, fill="#865742")
    d.rectangle((4, 2, 6, 16), fill="#c9825f")
    d.line((4, 3, 4, 15), fill="#d79872")
    for y in (5, 9):
        d.rectangle((4, y, 6, y + 1), fill="#e8debe")
    d.point((2, 19), fill="#a7a899")
    d.point((8, 19), fill="#989a8e")
    im.save(HERE / "flex.png")


if __name__ == "__main__":
    timber()
    flex()
