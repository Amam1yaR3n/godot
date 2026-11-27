"""Native modular seats, using the park's wooden slats and painted iron feet."""
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).parent
WOOD_EDGE = "#765d4c"


def arc(radius, lift=0):
    return [(34 + round(radius*cos(i*pi/40)), 3 + lift + round(.6*radius*sin(i*pi/40)))
            for i in range(41)]


def tree_arc():
    image = Image.new("RGBA",(69,34))
    d = ImageDraw.Draw(image)
    for i in (3,11,20,29,37):
        x,y = arc(28)[i]
        d.rounded_rectangle((x-2,y,x+2,y+9),radius=1,fill="#515b50")
        d.line((x-1,y+1,x-1,y+7),fill="#88927b")
        d.line((x-2,y+8,x+2,y+8),fill="#707c68")
    d.polygon(arc(32,2) + arc(20)[::-1],fill=WOOD_EDGE)
    for inside,outside in ((20,26),(26,32)):
        d.polygon(arc(outside)+arc(inside)[::-1],fill="#bb946e",outline=WOOD_EDGE)
        d.line(arc(inside+2),fill="#d3ae81")
        for i in (10,30):
            d.line((arc(inside)[i],arc(outside)[i]),fill="#967354")
    image.save(OUT/"tree_arc.png")


def backed_ends():
    for west in (True,False):
        image = Image.new("RGBA",(32,28))
        d = ImageDraw.Draw(image)
        for x in ((5,26) if west else (4,25)):
            d.rectangle((x,3,x+2,25),fill="#52605a")
            d.line((x,4,x,23),fill="#83918a")
        for y,depth in ((1,5),(8,4),(14,7)):
            rounded = 1 if y<14 else 0
            start,end = (rounded,31) if west else (0,31-rounded)
            outer = start if west else end
            d.rectangle((start,y,end,y+depth),fill=WOOD_EDGE)
            one,two = (start+1,end) if west else (start,end-1)
            d.rectangle((one,y+1,two,y+depth-1),fill="#bc946f")
            d.line((one,y+1,two,y+1),fill="#d9b38b")
            d.point((outer,y),fill=(0,0,0,0))
            if y==14:
                d.line((one,17,two,17),fill="#a47f60")
        x=2 if west else 28
        d.line([(x,18),(x,13),(x+1,11)],fill="#52605a",width=3)
        d.line((x,12,x+1,11),fill="#9da79b")
        image.save(OUT / ("backed_west.png" if west else "backed_east.png"))


if __name__ == "__main__":
    tree_arc()
    backed_ends()
