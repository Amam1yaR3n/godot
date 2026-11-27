from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def mailboxes():
    im = Image.new("RGBA", (37, 33))
    d = ImageDraw.Draw(im)
    frame = "#485b57"
    d.rounded_rectangle((2, 27, 34, 31), 1, fill="#857d6d")
    d.rectangle((3, 27, 33, 29), fill="#c6bba4")
    for x in (6, 28):
        d.rectangle((x, 15, x + 2, 28), fill=frame)
        d.line((x, 18, x, 26), fill="#91a69b")
    d.rectangle((1, 4, 35, 19), fill=frame)
    d.rectangle((2, 5, 34, 18), fill="#748d80")
    for row in range(2):
        for col in range(3):
            x, y = 2 + 11 * col, 5 + row * 7
            d.rectangle((x, y, x + 9, y + 5), fill="#8fa69a")
            d.line((x + 2, y + 1, x + 7, y + 1), fill="#687f73")
            d.point((x + 1, y + 4), fill="#dbd0ac")
    d.polygon([(0, 3), (2, 0), (34, 0), (36, 3), (36, 5), (0, 5)], fill="#756f60")
    d.line((2, 2, 34, 2), fill="#d3cab7", width=2)
    im.save(HERE / "mailboxes.png")


def cabinet():
    im = Image.new("RGBA", (31, 37))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 27, 29, 34), 1, fill="#6e7365")
    d.rectangle((2, 30, 28, 33), fill="#b9b5a2")
    d.rectangle((1, 5, 29, 30), fill="#515e50")
    d.rectangle((2, 6, 28, 29), fill="#7c8a75")
    for x in (3, 16):
        d.rectangle((x, 6, x + 11, 28), fill="#99a68f")
        d.line((x, 7, x, 26), fill="#abb7a0")
        for y in (23, 25):
            d.line((x + 2, y, x + 8, y), fill="#72816c")
    d.line((12, 15, 12, 17), fill="#51594e", width=2)
    d.line((18, 15, 18, 17), fill="#51594e")
    d.polygon([(21, 11), (23, 8), (25, 11)], fill="#9b7954")
    d.point((23, 10), fill="#d3ad6f")
    d.polygon([(0, 4), (2, 0), (28, 0), (30, 4), (30, 6), (0, 6)], fill="#5b6859")
    d.rectangle((2, 2, 28, 4), fill="#b1bea2")
    d.line((2, 6, 28, 6), fill="#86967e")
    im.save(HERE / "cabinet.png")


def telecom():
    im = Image.new("RGBA", (19,31))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0,25,18,30),1,fill="#686d66")
    d.rectangle((1,26,17,28), fill="#b4af9d")
    d.line([(14,20),(17,21),(17,26)],fill="#505d5c",width=2)
    d.rectangle((1,4,15,26),fill="#4a5859")
    d.rectangle((2,5,14,24),fill="#85979a")
    d.line((3,6,3,23),fill="#a4b0a8")
    for y in (8,11,14):
        d.line((5,y,12,y),fill="#a6b3aa")
        d.line((5,y+1,12,y+1),fill="#748788")
    d.line((4,18,4,20),fill="#4d5858")
    d.rectangle((7,19,12,22),fill="#d6c6a1")
    d.line([(8,20),(8,21),(11,21),(11,20)],fill="#73766a")
    d.polygon([(0,3),(2,0),(13,0),(16,3),(16,5),(0,5)],fill="#515f60")
    d.line((2,3,14,3),fill="#a8b5ad")
    im.save(HERE / "telecom.png")


if __name__ == "__main__":
    mailboxes()
    cabinet()
    telecom()
