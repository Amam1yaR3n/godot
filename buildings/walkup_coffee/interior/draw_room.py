"""Copper Cup's tiled takeaway room and the street-facing serving hatch."""
from pathlib import Path
from types import SimpleNamespace
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
from urban_pixel import lettering


def draw():
    room = Image.new("RGBA", (400, 259))
    d = ImageDraw.Draw(room)
    ink, copper, brass = "#756052", "#ae7b58", "#dfad78"
    teal, glaze = "#49665e", "#749489"
    d.rectangle((35, 40, 365, 219), fill="#e2d3b5", outline=ink)
    for row, y in enumerate(range(46, 80, 8)):
        for x in range(38 - (row % 2) * 11, 364, 22):
            left, right = max(x, 38), min(x + 21, 362)
            d.rectangle((left, y, right, y + 7), fill=["#d5b397", "#dcc1a2", "#d9bba0"][(x // 22 + row) % 3])
            d.line((left, y + 7, right, y + 7), fill="#c6a88e")
            d.point((right, y + 4), fill="#c7a990")
    d.rectangle((38, 78, 362, 102), fill="#64857b")
    for y in (79, 89, 99):
        d.line((38, y, 362, y), fill=teal)
        for x in range(40 + (y % 3) * 7, 362, 21):
            d.line((x, y + 1, x, min(101, y + 9)), fill=teal)
            d.line((x + 2, y + 2, min(x + 10, 362), y + 2), fill=glaze)
    d.rectangle((38, 102, 362, 105), fill=copper, outline=ink)
    d.rectangle((35, 40, 365, 45), fill=copper, outline=ink)
    d.line((37, 41, 363, 41), fill=brass)
    for x in (35, 361):
        d.rectangle((x, 43, x + 4, 219), fill=copper, outline=ink)
        d.line((x + 1, 46, x + 1, 216), fill=brass)
    # Cream terrazzo panels with small, spaced mineral chips.
    for y in (126, 155, 184, 211):
        d.line((40, y, 360, y), fill="#cfc0a5")
        for x in range(49 + y % 26, 359, 48):
            d.line((x, max(106, y - 27), x, y - 1), fill="#d1c1a8")
    for x in range(42, 359, 8):
        for y in range(110, 210, 7):
            code = (x * 173 + y * 137) % 53
            if code < 6:
                d.point((x + code, y + code % 3), fill=("#cbbb9e", "#eadebf")[code % 2])
    d.rounded_rectangle((157, 48, 238, 73), 4, fill="#b88e67", outline=ink)
    d.rounded_rectangle((159, 50, 236, 71), 3, fill="#f1d8b4", outline="#ab805d")
    lettering(SimpleNamespace(point=lambda x,y:(x,y), pen=d), 177, 53, "COPPER CUP", "#865d48")
    d.arc((201, 62, 207, 67), 250, 100, fill=copper, width=2)
    d.rounded_rectangle((191, 62, 202, 68), 2, fill=copper, outline="#94674e")
    d.line((189, 69, 205, 69), fill="#aa805f")
    for left, right in ((36, 282), (339, 364)):
        d.rectangle((left, 208, right, 219), fill=glaze, outline=teal)
        d.line((left + 1, 209, right - 1, 209), fill="#abc0a7")
    d.rectangle((283, 210, 338, 219), fill="#bdac91", outline=ink)
    d.line((284, 212, 337, 212), fill="#e8d7ae")
    d.rounded_rectangle((284, 188, 338, 203), 2, fill="#729185", outline=teal)
    d.line((287, 190, 334, 190), fill="#b4bc9f")
    room.save(HERE / "room.png")

    # Near wall sits in front of customers who approach the hatch.
    hatch = Image.new("RGBA", (140, 54))
    h = ImageDraw.Draw(hatch)
    h.rectangle((2, 38, 137, 53), fill="#668478", outline=teal)
    for x in range(8, 137, 17):
        h.line((x, 39, x, 52), fill="#547568")
    h.rectangle((0, 32, 139, 39), fill="#bc916c", outline=ink)
    h.line((2, 33, 137, 33), fill="#edc697")
    for x in (3, 132):
        h.rectangle((x, 5, x + 4, 31), fill=copper, outline=ink)
        h.line((x + 1, 8, x + 1, 30), fill=brass)
    h.rectangle((1, 0, 138, 5), fill=copper, outline=ink)
    for i in range(17):
        x = 3 + i * 8
        c = ("#d6a265", "#edce98")[i % 2]
        h.rectangle((x, 5, x + 7, 11), fill=c)
        h.line((x + 1, 12, x + 6, 12), fill="#ac8a62")
    hatch.save(HERE / "hatch.png")


if __name__ == "__main__":
    draw()
