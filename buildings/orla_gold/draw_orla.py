"""Orla Gold, a stepped terrazzo showroom with a naturally lit goldsmith's loft."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from urban_pixel import lettering
from shop_fittings import showcase, till, street_entry, glazed_leaf
from swing_door import swing_sheet

CREAM, SHADE, EDGE = "#e6d2b2","#c6af91","#847365"
TILE, GROUT, GOLD = "#ba8171","#a57564","#d4ab69"
VELVET, GLASS = "#945d64","#847e78"


def goldsmith(b):
    loft=(-88,-201,87,-127)
    b.box(loft,81,110,CREAM,SHADE,EDGE)
    f=Facade(b,loft)
    for left in (7,65,121):
        f.window(left,left+44,84,106,3,"#9eaa9d")
        f.rect(left+5,85,left+38,89,"#ac8b70",EDGE)
    b.box((-91,-204,90,-125),109,114,CREAM,SHADE,EDGE)
    for y in (-192,-156):
        for x in (-75,-39,-3,33):
            b.face([(x,y,114),(x+31,y,127),(x+31,y+18,127),(x,y+18,114)],CREAM,EDGE)
            b.face([(x,y+18,114),(x+31,y+18,127),(x+31,y+18,114)],"#8da9a5",EDGE)
            b.line([(x+16,y+18,120),(x+16,y+18,114)],SHADE)


def sunburst(f):
    f.poly([(75,55),(75,68),(83,76),(92,78),(97,85),(106,90),(116,92),
            (129,91),(139,86),(144,80),(154,78),(163,69),(163,55)],CREAM,EDGE)
    for x,h in ((82,69),(93,77),(110,86),(146,77),(156,69)):
        f.line(119,57,x,h,"#d3ba97")
    f.rect(91,56,148,72,CREAM)
    lettering(f,97,70,"ORLA","#976b3e",3)
    px,py=f.point(136,80)
    f.pen.ellipse((px-4,py-4,px+4,py+4),GOLD,"#9d794d")
    for dx,dy in ((0,-6),(-6,-3),(6,-3),(6,3)):
        f.pen.point((px+dx,py+dy),"#ac8053")


def build():
    b=Building("Front")
    body=(-118,-210,118,0)
    b.ground((-121,-214,121,16))
    b.shadow(body)
    b.layer("GoldHall",body,solid=True)
    b.box(body,0,78,CREAM,CREAM,EDGE)
    f=Facade(b,body)
    f.rect(0,0,236,11,TILE,GROUT)
    for x in range(6,236,11): f.line(x,1,x,10,"#d1947e")
    street_entry(b,f,118,"res://buildings/orla_gold/entrance/OrlaDoor.tscn",TILE,GOLD,GLASS)
    for left,right,items in ((7,53,("chain","chain")),(56,98,("pearl","chain")),
                             (138,182,("bangles","rings")),(185,229,("brooch","bangles"))):
        showcase(f,left,right,10,51,items,glass=GLASS,trim=GOLD,velvet=VELVET)
    till(f,143,31)
    for x in (102,134):
        f.rect(x-1,29,x+2,39,GOLD,EDGE)
        f.line(x-1,35,x+2,35,"#f4dfaa")
    for h in (56,62,68):
        f.rect(1,h,235,h+2,GOLD,EDGE)
    b.roof(body,80)
    b.face([(-115,-208,82),(115,-208,82),(115,-2,82),(-115,-2,82)],"#ae8374",EDGE)
    for x in range(-104,112,19):
        b.line([(x,-205,82),(x,-3,82)],"#99786e")
    goldsmith(b)
    sunburst(f)
    b.save(HERE,"OrlaGold","")
    swing_sheet((26,49),(2,10),lambda s:glazed_leaf(s,"#946e58",GOLD,"#9dada2")).save(HERE/"entrance/leaf.png")


if __name__=="__main__":
    build()
