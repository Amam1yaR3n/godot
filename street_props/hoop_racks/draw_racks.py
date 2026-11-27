"""Native city cycle hoops, frames and wheels."""

from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent
EDGE = "#3e514d"
TUBE = "#72938a"
GLINT = "#b1c5ac"


def hoop(draw, x, y):
    for a in (x, x + 22):
        draw.ellipse((a - 3, y + 16, a + 3, y + 19), fill=TUBE, outline=EDGE)
    path = [
        (x, y + 17),
        (x, y + 5),
        (x + 1, y + 3),
        (x + 4, y + 1),
        (x + 18, y + 1),
        (x + 21, y + 3),
        (x + 22, y + 5),
        (x + 22, y + 17),
    ]
    draw.line(path, fill=EDGE, width=4, joint="curve")
    draw.line(path, fill=TUBE, width=2, joint="curve")
    draw.line(
        [(x - 1, y + 15), (x - 1, y + 5), (x + 2, y + 2), (x + 5, y), (x + 17, y)],
        fill=GLINT,
    )


def single():
    im = Image.new("RGBA", (31, 22))
    hoop(ImageDraw.Draw(im), 4, 1)
    im.save(OUT / "single.png")


def bicycle(d, x, y, paint, light):
    tire = "#4a4a42"
    for dx in (8, 34):
        d.ellipse((x + dx - 7, y + 13, x + dx + 7, y + 28), outline=tire, width=2)
        d.arc((x + dx - 5, y + 15, x + dx + 5, y + 26), 120, 280, fill="#aaa998")
        d.line((x + dx - 4, y + 17, x + dx + 4, y + 24), fill="#a4a28e")
        d.line((x + dx, y + 15, x + dx, y + 25), fill="#9a9e8c")
    frame = [(8, 21), (17, 11), (21, 21), (8, 21), (21, 21), (29, 10), (17, 11)]
    for path in (frame, [(29, 9), (34, 21)]):
        pts = [(x + a, y + b) for a, b in path]
        d.line(pts, fill=tire, width=3, joint="curve")
        d.line(pts, fill=paint, width=2)
    d.line((x + 18, y + 10, x + 27, y + 10), fill=light)
    d.line((x + 16, y + 8, x + 17, y + 11), fill=tire, width=2)
    d.line((x + 12, y + 7, x + 18, y + 7), fill="#665744", width=3)
    d.line(
        [(x + 29, y + 10), (x + 28, y + 5), (x + 30, y + 4), (x + 32, y + 4)],
        fill=tire,
        width=2,
    )
    d.line((x + 21, y + 21, x + 23, y + 24), fill="#9b9b85", width=2)
    d.line((x + 22, y + 24, x + 25, y + 24), fill=tire)
    d.polygon(
        [(x + 30, y + 6), (x + 38, y + 6), (x + 37, y + 12), (x + 32, y + 12)],
        fill="#c2a078",
        outline="#7e7158",
    )


def triple(occupied=0):
    im = Image.new("RGBA", (55, 52))
    d = ImageDraw.Draw(im)
    for x in (16, 38):
        d.rectangle((x - 3, 17, x + 3, 44), fill="#959c8e", outline=EDGE)
        d.line((x - 2, 18, x - 2, 43), fill="#c8c7b4")
    for slot, y in enumerate((1, 12, 23)):
        hoop(d, 16, y)
        if occupied == 2 and slot == 0:
            bicycle(d, 3, y - 4, "#60918a", "#adbc9d")
        if occupied and slot == 2:
            bicycle(d, 7, y - 3, "#ae7060", "#d89a7a")
    im.save(OUT / (("triple", "one_bike", "two_bikes")[occupied] + ".png"))


if __name__ == "__main__":
    single()
    triple()
    triple(1)
    triple(2)
