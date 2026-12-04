"""Palm Press plaster arches, brass fan plaque and two-tone terrazzo."""
from pathlib import Path
from types import SimpleNamespace
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2] / "art_tools"))
from urban_pixel import lettering


def curve(start, control, end):
    pts = []
    for step in range(33):
        t = step / 32
        pts.append(tuple(round((1-t)**2*a + 2*(1-t)*t*b + t*t*c)
                         for a,b,c in zip(start,control,end)))
    return pts


def draw():
    im = Image.new("RGBA",(400,259))
    d = ImageDraw.Draw(im)
    jade, trim, cream = "#6a8577", "#9e9c81", "#e6d8b8"
    d.rectangle((13,12,386,244), fill=cream, outline=jade)
    floor = Image.new("RGB",(365,152),"#ddd5b7")
    f = ImageDraw.Draw(floor)
    root = (172,147)
    for tip, spine, edge in [
        ((-24,104),(57,75),(78,66)), ((-15,48),(35,25),(94,41)),
        ((-5,-6),(45,-18),(105,10)), ((77,-7),(77,-36),(133,-8)),
        ((144,-11),(155,-37),(165,-8)), ((207,-22),(229,-40),(194,10)),
        ((286,-8),(303,-22),(209,40)), ((372,-5),(327,-17),(236,68)),
        ((383,48),(351,28),(254,91)), ((398,110),(365,81),(260,112))]:
        f.polygon(curve(root,spine,tip) + curve(tip,edge,root), fill="#b5c2a8")
    for y in range(12,152,20):
        for x in range(0,365):
            p=floor.getpixel((x,y))
            f.point((x,y),fill=tuple(v-8 for v in p))
        for x in range(14+(y%3)*9,365,32):
            for yy in range(max(0,y-19),y):
                p=floor.getpixel((x,yy))
                f.point((x,yy),fill=tuple(v-7 for v in p))
    im.paste(floor,(18,83))
    d.rectangle((16,62,383,83),fill="#a9bc9f")
    d.rectangle((16,62,383,64),fill="#7d9a86")
    d.rectangle((16,81,383,84),fill=jade)
    d.line((18,80,381,80),fill="#cdd2b3")
    for cx in (96,258,329):
        # Each arch has a sea view under an open louvered transom.
        d.rounded_rectangle((cx-22,22,cx+22,79),21,fill="#d6c9a7",outline=trim)
        d.rectangle((cx-22,48,cx+22,79),fill="#d6c9a7",outline=trim)
        d.rounded_rectangle((cx-19,25,cx+19,76),18,fill="#a7c6bc",outline=jade)
        d.rectangle((cx-19,47,cx+19,76),fill="#a7c6bc",outline=jade)
        for y in range(30,51,4):
            width=min(17,round((max(0,18**2-(max(0,44-y))**2))**0.5)-1)
            d.line((cx-width,y,cx+width,y),fill="#678679",width=2)
            d.line((cx-width+1,y-1,cx+width-1,y-1),fill="#c4c7a8")
        d.rectangle((cx-17,64,cx+17,74),fill="#97b5a9")
        for x in range(cx-16,cx+17):
            top=67-((x-cx+18)//4%3)
            d.line((x,top,x,74),fill="#91a784")
        d.rectangle((cx-1,26,cx,75),fill=jade)
        d.rectangle((cx-19,54,cx+19,55),fill=jade)
        d.rectangle((cx-23,76,cx+23,79),fill="#d9d5b7",outline=trim)
    # A stepped plaque echoes the parapet on the street.
    d.polygon([(142,41),(151,41),(155,35),(163,35),(167,29),(191,29),(195,35),
               (203,35),(207,41),(215,41),(215,61),(142,61)],fill="#526c68",outline="#967a58")
    for ex,ey in [(167,39),(171,36),(176,33),(181,33),(186,34),(192,37),(195,40)]:
        d.line((180,45,ex,ey),fill="#dcbb85")
    lettering(SimpleNamespace(point=lambda x,y:(x,y),pen=d),157,51,"PALM PRESS","#ecdbb8")
    for left,right in ((13,55),(115,386)):
        d.rectangle((left,232,right,244),fill="#7f9b89",outline=jade)
        d.line((left+1,234,right-1,234),fill="#c0c9a8")
    for x in (13,382):
        d.rectangle((x,13,x+4,244),fill="#a0b09a",outline=jade)
        d.line((x+1,15,x+1,240),fill="#d5d7b6")
    d.rectangle((13,12,386,17),fill="#95aa92",outline=jade)
    d.line((15,14,384,14),fill="#ced4b2")
    d.rectangle((56,235,114,244),fill="#bcac91",outline=trim)
    d.line((57,238,113,238),fill=cream)
    im.save(HERE / "room.png")


if __name__ == "__main__":
    draw()
