"""Wall-mounted enamel deck oven at the branch's native scale."""
from pathlib import Path

from PIL import Image, ImageDraw


def draw():
    im = Image.new("RGBA", (39, 40))
    d = ImageDraw.Draw(im)
    edge, metal, enamel = "#505650", "#887c6d", "#667f72"
    d.polygon([(1, 6), (5, 0), (33, 0), (37, 6)], fill=metal, outline=edge)
    for x in (12, 19, 26):
        d.line((x, 2, x+3, 2), fill=edge)
    d.rounded_rectangle((0, 5, 38, 39), 2, fill=enamel, outline=edge)
    d.line((2, 6, 35, 6), fill="#97a28b")
    d.rounded_rectangle((4, 9, 34, 36), 2, fill="#806e60", outline="#504e47")
    d.rounded_rectangle((8, 12, 30, 25), 2, fill="#a87a53", outline="#604e43")
    d.rectangle((10, 14, 28, 22), fill="#b88959")
    d.line((10, 22, 28, 22), fill="#dfac73")
    d.line((10, 21, 14, 16), fill="#cea274")
    d.line((24, 21, 27, 17), fill="#c29665")
    for x in (8, 28):
        d.rectangle((x, 28, x+2, 33), fill="#947952", outline="#665848")
    d.rectangle((9, 29, 29, 31), fill="#b79868", outline="#6f5d4a")
    d.line((10, 29, 27, 29), fill="#d4b880")
    for y in (13, 27):
        d.rectangle((3, y, 6, y+4), fill=metal, outline=edge)
    for x in (2, 35):
        for y in (8, 36):
            d.point((x, y), fill="#c0b195")
    im.save(Path(__file__).with_name("deck_oven.png"))


if __name__ == "__main__":
    draw()
