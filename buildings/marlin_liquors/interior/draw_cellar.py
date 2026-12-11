"""Cellar rack, front lattice and resting bottle heel at the alcove's scale."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def draw():
    back = Image.new("RGBA", (38, 29))
    d = ImageDraw.Draw(back)
    d.rounded_rectangle((1, 1, 36, 28), 2, fill="#916a50", outline="#5f5044")
    d.rectangle((3, 4, 34, 25), fill="#665347", outline="#735741")
    d.polygon([(0,3),(3,0),(34,0),(37,3),(37,5),(0,5)],
              fill="#9c7357", outline="#6a5041")
    d.line((2, 3, 35, 3), fill="#bf9670")
    back.save(HERE/"cellar_case.png")
    lattice = Image.new("RGBA", back.size)
    l = ImageDraw.Draw(lattice)
    for x in (0,16,32):
        for y in (4,15):
            points=[(max(3,x),y),(min(34,x+15),min(25,y+11))]
            if x<32:
                l.line(points,fill="#785840",width=2)
                l.line(points,fill="#a78161")
            points=[(min(34,x+15),y),(max(3,x),min(25,y+11))]
            if x<32:
                l.line(points,fill="#9e795b",width=2)
    l.rectangle((1,25,36,27),fill="#8b674d",outline="#6c5241")
    for x in (2, 32):
        for y in (3, 24):
            l.line((x,y,x+2,y),fill="#c5a572")
    lattice.save(HERE/"cellar_dividers.png")
    bottle = Image.new("RGBA", (7,6))
    d = ImageDraw.Draw(bottle)
    d.ellipse((0,0,6,5),fill="#7f8a71",outline="#536352")
    d.arc((1,1,5,4),160,270,fill="#afbaa0")
    d.ellipse((2,1,4,3),fill="#8f7c5d")
    bottle.save(HERE/"bottle_heel.png")


if __name__ == "__main__":
    draw()
