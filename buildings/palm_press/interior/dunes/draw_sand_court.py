"""Limestone oval bed and a single mature sea-oat clump at native room scale."""
from pathlib import Path
from math import cos, sin, radians
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def planter():
    im = Image.new("RGBA", (91, 50))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 5, 90, 49), fill="#bba990", outline="#907e69")
    d.ellipse((0, 0, 90, 44), fill="#dfcdae", outline="#a28e75")
    d.ellipse((5, 5, 85, 37), fill="#a78c6c", outline="#9b8368")
    d.ellipse((7, 8, 83, 36), fill="#d7bc8e")
    for angle in (0, 36, 66, 96, 126, 160, 190, 220, 251, 285, 318):
        dx, dy = cos(radians(angle)), sin(radians(angle))
        x, y = 45+round(44*dx), 22+round(21*dy)
        d.line((45+round(40*dx), 21+round(16*dy), x, y), fill="#ac987d")
        if dy > 0:
            d.line((x, y+1, x, y+4), fill="#a48e73")
    for x, y in ((21, 22), (38, 30), (58, 23), (65, 18), (40, 16)):
        d.line((x, y, x+2, y-1), fill="#c8ac82")
    im.save(HERE/"sand_planter.png")


def oats():
    im = Image.new("RGBA", (24, 28))
    d = ImageDraw.Draw(im)
    for tip, shoulder, root in [((1, 16), (4, 11), 11), ((3, 21), (7, 15), 13),
                                ((21, 17), (18, 11), 13), ((23, 21), (19, 17), 12)]:
        x, y = shoulder
        d.polygon([tip, (x, y), (x+1, y), (root+1, 26), (root-1, 26),
                   (x, y+3)], fill="#8f9a70", outline="#697957")
    for tip, shoulder, base in [((2, 7), (7, 4), 11), ((10, 2), (14, 0), 13),
                                ((22, 11), (19, 7), 13)]:
        x, y = shoulder
        d.line([(base, 26), ((base+x)//2, y+6), (x, y), tip], fill="#918357")
        for k in range(3):
            t = k/3
            sx, sy = round(x+(tip[0]-x)*t), round(y+(tip[1]-y)*t)
            d.polygon([(sx, sy), (sx+2, sy+1), (sx+3, sy+4), (sx+1, sy+3)],
                      fill="#d4b478", outline="#aa8d5e")
    d.line((10, 26, 15, 26), fill="#7a825e")
    im.save(HERE/"sea_oats.png")


if __name__ == "__main__":
    planter()
    oats()
