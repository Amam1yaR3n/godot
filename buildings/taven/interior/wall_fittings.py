"""Native walnut regulator and brass-labelled watchmaker's drawers."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EDGE, WOOD, LIGHT = "#654c40", "#8e674e", "#ac825e"
BRASS, LIT = "#c3a475", "#eed4a0"


def regulator():
    im = Image.new("RGBA", (31, 47))
    d = ImageDraw.Draw(im)
    d.polygon([(1, 9), (5, 6), (6, 3), (11, 1), (20, 1), (24, 4),
               (25, 6), (29, 8), (30, 11), (26, 13), (26, 41),
               (23, 44), (19, 44), (18, 46), (12, 46), (11, 44),
               (6, 44), (4, 41), (4, 13), (1, 12)], fill=WOOD, outline=EDGE)
    d.line((7, 5, 22, 5), fill=LIGHT)
    d.rounded_rectangle((8, 25, 22, 41), 3, fill="#665c4c", outline="#74553e")
    d.line((15, 26, 15, 37), fill=BRASS)
    d.ellipse((11, 33, 19, 40), fill=BRASS, outline="#89704c")
    d.line((12, 36, 14, 34), fill=LIT)
    d.ellipse((4, 6, 26, 28), fill=BRASS, outline=EDGE)
    d.ellipse((6, 8, 24, 26), fill="#e4d0a8", outline="#967950")
    for x,y in ((15,10),(21,13),(22,17),(20,22),(15,24),(9,21),(8,17),(10,12)):
        d.point((x, y), fill=EDGE)
    d.line([(10, 14), (15, 17), (20, 12)], fill=EDGE)
    im.save(HERE/"regulator_clock.png")


def drawers():
    im = Image.new("RGBA", (181, 37))
    d = ImageDraw.Draw(im)
    d.rectangle((3, 5, 177, 34), fill=WOOD, outline=EDGE)
    for x in (2, 173):
        d.rectangle((x, 7, x+5, 33), fill=LIGHT, outline=EDGE)
        d.line((x+2, 9, x+2, 31), fill="#c09a73")
    for j in range(3):
        for i in range(8):
            x=9+i*20; y=6+j*9
            d.rectangle((x,y,x+18,y+8), fill="#a07b5f", outline="#725440")
            d.line((x+2,y+1,x+16,y+1), fill="#b5906a")
            d.rectangle((x+6,y+3,x+12,y+5), fill="#80613f")
            d.line((x+7,y+3,x+11,y+3), fill=LIT)
            d.point((x+9,y+5), fill=BRASS)
    d.polygon([(0,3),(3,0),(177,0),(180,3),(180,6),(0,6)],fill=WOOD,outline=EDGE)
    d.line((2,3,178,3),fill=LIGHT)
    d.rectangle((1,33,179,36),fill=WOOD,outline=EDGE)
    d.line((3,34,177,34),fill="#b68d67")
    im.save(HERE/"movement_drawers.png")


if __name__ == "__main__":
    regulator()
    drawers()
