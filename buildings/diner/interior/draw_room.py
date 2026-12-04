"""Native capsule-shaped dining room and the wraparound east window."""
from pathlib import Path
from math import sqrt
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EDGE, CHROME, LIGHT = "#8c8b7e", "#bdbdaf", "#ede3ce"
WALL, LINE, RED = "#e6d5ba", "#c0aa8d", "#b47560"

def draw():
    im = Image.new("RGBA",(400,259))
    d = ImageDraw.Draw(im)
    # The window head, sill and stripes follow the same quarter ellipse.
    def bend(x):
        t = max(0,(x-308)/78)
        return round(64*(1-sqrt(max(0,1-t*t))))
    for x in range(14,387):
        top = 17 + bend(x)
        bottom = 233-bend(x)
        if x < 24:
            top += 24-x
        for y in range(top,bottom+1):
            tile = ("#e7dac4","#d3c5ae")[(x//16+y//16)%2]
            if y<top+5: color = (EDGE,CHROME,LIGHT,CHROME,EDGE)[y-top]
            elif y<top+52: color=WALL
            elif y<top+55: color=EDGE
            elif y>bottom-11: color=WALL
            else: color=tile
            d.point((x,y),color)
        for yy in (top+31,top+34,bottom-6,bottom-4):
            d.point((x,yy), RED)
        d.point((x,bottom),EDGE)
        if x>=252:
            upper,lower=top+8,top+49
            d.line((x,upper,x,lower),fill="#8ca99f")
            for y in range(upper+2,lower-1):
                depth=y-upper
                if depth<24:
                    color=("#b8c9ba" if (x+depth)%91 in range(2,6) else "#a9bfb2")
                else:
                    color=("#86a89e" if depth<33 else "#a3b8a8")
                d.point((x,y),color)
            for yy,col in [(upper,EDGE),(upper+1,LIGHT),(lower-1,CHROME),(lower,EDGE)]:
                d.point((x,yy),col)
            if x in (253,254,285,286,318,319,349,350,371,372):
                d.line((x,upper,x,lower),fill=CHROME if x%2 else EDGE)
    # Island silhouettes beyond the long pane.
    d.polygon([(254,51),(261,48),(268,48),(271,46),(276,46),(281,50),(283,50),
               (283,52),(254,52)],fill="#8ca290")
    d.line((255,55,276,55),fill="#c3cbb5")
    d.line((290,57,305,57),fill="#c0cbbb")
    for x in (14,385):
        y=17+bend(x)+(10 if x==14 else 0)
        d.line((x,y,x,232-bend(x)),fill=EDGE,width=2)
    # The southern door cuts through the double stripe.
    d.rectangle((72,220,117,235),fill="#c1bba9",outline=EDGE)
    d.line((74,230,115,230),fill=LIGHT,width=2)
    d.rounded_rectangle((75,207,114,220),2,fill="#8aa298",outline="#667f74")
    d.line((79,210,110,210),fill="#b6c3aa")
    d.rounded_rectangle((96,22,187,39),4,fill=RED,outline="#8b6452")
    d.rounded_rectangle((98,24,185,37),2,outline="#d4aa84")
    d.ellipse((103,27,115,35),fill="#eedfc4",outline="#a28362")
    d.ellipse((106,28,112,33),fill="#e0ac62")
    # Cast type including the diner's ampersand.
    letters = {"E":(7,4,6,4,7),"G":(3,4,5,5,3),"&":(2,5,2,5,3),
               "R":(6,5,6,5,5),"Y":(5,5,2,2,2)," ":(0,0,0,0,0)}
    for i,ch in enumerate("EGG & RYE"):
        for j,row in enumerate(letters[ch]):
            for k in range(3):
                if row & (4>>k): d.point((124+i*5+k,28+j),fill="#f6e6c6")
    im.save(HERE/"room.png")

if __name__=="__main__":
    draw()
