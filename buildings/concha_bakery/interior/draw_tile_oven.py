"""Coral brick oven, drawn at its installed size from art/tile_oven_concept.png."""
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def draw():
    im = Image.new("RGBA", (87, 74))
    d = ImageDraw.Draw(im)
    brick, seam, edge = "#b67e68", "#996c5d", "#785c51"
    d.rectangle((34, 4, 52, 24), fill=brick, outline=edge)
    d.line((35, 12, 51, 12), fill=seam)
    d.line((43, 13, 43, 21), fill=seam)
    d.polygon([(32, 5), (35, 0), (51, 0), (54, 5), (54, 8), (32, 8)],
              fill="#d2ad8c", outline=edge)
    d.rectangle((36, 2, 50, 4), fill="#785d52")
    d.line((34, 6, 52, 6), fill="#e3c19a")
    d.pieslice((3, 16, 83, 94), 180, 360, fill=brick, outline=edge)
    d.rectangle((3, 55, 83, 70), fill=brick, outline=edge)
    # The brick courses follow the dome. The inner arch covers their cut ends.
    for y, left, right, joints in ((23, 23, 63, (35, 53)),
                                   (32, 12, 74, (21, 41, 63)),
                                   (43, 6, 80, (15, 34, 55, 73)),
                                   (55, 4, 82, (10, 27, 49, 69))):
        d.line((left, y, right, y), fill=seam)
        for x in joints:
            d.line((x, y+1, x+1, y+6), fill=seam)
    d.pieslice((13, 31, 73, 85), 180, 360, fill="#ddbc95", outline="#8f705c")
    d.rectangle((13, 57, 73, 61), fill="#dfbd97", outline="#997960")
    for deg in range(200, 350, 22):
        angle = deg*pi/180
        d.line((43+round(21*cos(angle)),58+round(18*sin(angle)),
                43+round(29*cos(angle)),58+round(26*sin(angle))), fill="#ac8c72")
    d.pieslice((22, 39, 64, 79), 180, 360, fill="#654e46", outline="#896550")
    d.rectangle((22, 58, 64, 61), fill="#654e46")
    for x, y, h in ((30, 60, 4), (39, 60, 7), (48, 59, 5), (55, 61, 3)):
        d.polygon([(x-4, y), (x-1, y-3), (x, y-h), (x+2, y-h+1),
                   (x+2, y-3), (x+4, y-1), (x+3, y)], fill="#c78153")
        d.line((x-1, y-1, x+1, y-3), fill="#edba77")
    d.rectangle((5, 65, 81, 73), fill=brick, outline=edge)
    for x in (18, 40, 63):
        d.line((x, 67, x, 72), fill=seam)
    d.polygon([(4, 60), (82, 60), (86, 63), (85, 68),
               (2, 68), (0, 65)], fill="#b59a80", outline=edge)
    d.line((4, 62, 81, 62), fill="#dbc2a2")
    for x in (22, 47, 68):
        d.line((x, 61, x-2, 65), fill="#a18871")
    im.save(HERE/"tile_oven.png")


if __name__ == "__main__":
    draw()
