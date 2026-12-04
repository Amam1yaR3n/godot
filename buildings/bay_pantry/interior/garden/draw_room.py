"""Garden shop: a faceted conservatory, green trellis and honeycomb tiles."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from draw_room import shop_sign


def draw():
    im=Image.new("RGBA",(400,259))
    d=ImageDraw.Draw(im)
    green,dark,stone="#83a18c","#617e6d","#bba689"
    outline=[(15,58),(54,19),(380,19),(380,192),(346,232),(51,232),(15,198)]
    d.rectangle((14,17,382,233),fill="#dbc5a3")
    for row,y in enumerate(range(65,236,12)):
        for x in range(4+8*(row%2),390,16):
            d.line([(x-8,y+3),(x,y-1),(x+8,y+3),(x+8,y+10)], fill="#ceb799")
    d.rectangle((128,74,134,225),fill="#a3af92")
    for y in range(76,225,6):d.line((129,y,133,y),fill="#c6c2a1")
    d.rectangle((50,21,378,75),fill="#e2cba7")
    for x in range(55,378,8):d.line((x,23,x,71),fill="#d8c29f")
    d.rectangle((52,67,378,75),fill=green,outline=dark)
    for x,y in [(60,27),(222,28),(290,27)]:
        d.rectangle((x,y,x+55,y+12),fill="#c9b38f",outline="#b59c7c")
        for xx in range(x+5,x+54,9):d.line((xx,y+1,xx,y+11),fill="#decaab")
        for xx in range(x+2,x+52,6):
            yy=y+((xx-x)%11)
            d.ellipse((xx,yy,xx+5,yy+4),fill="#9dab7d",outline="#889573")
            d.point((xx+2,yy+1),fill="#bdc29a")
    shop_sign(d,165,37)
    d.line([(15,60),(54,20),(379,20)],fill=dark,width=4)
    # Three facets of glazing step out from the main room.
    panes=[[(17,61),(35,42),(35,135),(17,147)],
           [(36,41),(56,23),(56,120),(36,134)],
           [(57,24),(75,31),(75,119),(57,120)]]
    for i,p in enumerate(panes):
        d.polygon(p,fill=("#aed0c0","#b7d1c1","#a8c2af")[i],outline=dark)
        for x in range(min(v[0] for v in p)+2,max(v[0] for v in p)-1):
            u=(x-p[0][0])/(p[1][0]-p[0][0])
            y=round(p[3][1]*(1-u)+p[2][1]*u)
            h=7+((x//5+i*3)%4)*2
            d.line((x,y-h,x,y-1),fill="#a1b391")
            if x%7==2:d.point((x,y-4),fill="#d7c796")
        for t in (.30,.64):
            left=round(p[0][1]*(1-t)+p[3][1]*t)
            right=round(p[1][1]*(1-t)+p[2][1]*t)
            d.line((p[0][0],left,p[1][0],right),fill="#7d9f8e",width=2)
        d.line((p[3],p[2]),fill="#a38f72",width=3)
    d.line([(16,148),(16,196),(52,231),(95,231)],fill=dark,width=6)
    d.line([(147,231),(346,231),(378,193),(378,21)],fill=dark,width=5)
    d.line([(16,147),(17,195),(53,228),(95,228)],fill="#c9c5a4",width=2)
    d.line([(147,228),(345,228),(376,192)],fill="#c9c5a4",width=2)
    d.rectangle((96,224,146,232),fill=stone,outline="#938c76")
    d.line((97,226,145,226),fill="#ead3ad")
    mask=Image.new("L",im.size);ImageDraw.Draw(mask).polygon(outline,fill=255)
    im.putalpha(mask)
    im.save(HERE/"room.png")


if __name__=="__main__":
    draw()
