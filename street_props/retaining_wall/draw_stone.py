"""Draw sandstone wall courses at the island's 32-pixel connection pitch."""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).parent
RIM = "#817565"
CAP = "#d9caae"
LIGHT = "#e6d7b9"
LIP = "#b3a38b"
GROUT = "#a19077"


def section(draw, x0, x1, top, bottom, depth=3):
    draw.rectangle((x0, top, x1, bottom), fill=RIM)
    draw.rectangle((x0, top + 1, x1, top + depth), fill=CAP)
    draw.line((x0, top + depth, x1, top + depth), fill=LIGHT)
    draw.line((x0, top + depth + 1, x1, top + depth + 1), fill=LIP)
    for x in range(x0, x1 + 1):
        if x % 16 == 3:
            draw.line((x, top + 1, x, top + depth + 1), fill=LIP)
        for y in range(top + depth + 3, bottom):
            course, row = divmod(bottom - 1 - y, 4)
            joint = (x + course * 7) % 16 == 8 or row == 3
            shade = ("#c6af8e", "#ceb99a")[((x + course * 7 + 7) // 16 + course) % 2]
            draw.point((x, y), fill=GROUT if joint else shade)


def retaining():
    image = Image.new("RGBA", (32, 18))
    section(ImageDraw.Draw(image), 0, 31, 1, 16)
    image.save(OUT / "retaining.png")


def stepped():
    image = Image.new("RGBA", (32, 18))
    draw = ImageDraw.Draw(image)
    for x0, x1, top in ((0, 10, 1), (11, 21, 5), (22, 31, 9)):
        section(draw, x0, x1, top, 16)
        draw.line((x1, top, x1, min(top + 4, 16)), fill=RIM)
    draw.line((31, 13, 31, 16), fill=RIM)
    image.save(OUT / "stepped.png")


def corner_cap():
    image = Image.new("RGBA", (16, 28))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 7, 25), fill=RIM)
    draw.rectangle((1, 1, 6, 11), fill=CAP)
    draw.line((1, 1, 1, 11), fill=LIGHT)
    draw.line((1, 6, 6, 6), fill=LIP)
    section(draw, 0, 15, 11, 26)
    draw.rectangle((0, 10, 7, 15), fill=RIM)
    draw.rectangle((1, 11, 6, 13), fill=CAP)
    draw.line((1, 13, 6, 13), fill=LIGHT)
    draw.line((1, 14, 6, 14), fill=LIP)
    draw.line((0, 15, 0, 26), fill=RIM)
    image.save(OUT / "corner_cap.png")


def sitting_cap():
    image = Image.new("RGBA", (32, 23))
    draw = ImageDraw.Draw(image)
    section(draw, 0, 31, 1, 21, depth=8)
    # The cut stone projects beyond the course toward the sitter.
    draw.line((0, 10, 31, 10), fill=RIM)
    draw.line((0, 11, 31, 11), fill="#af9d84")
    image.save(OUT / "sitting_cap.png")


if __name__ == "__main__":
    retaining()
    stepped()
    corner_cap()
    sitting_cap()
