"""Luma's shell parapet, dressing window and arched rose-bronze door."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from swing_door import swing_sheet

BODY=(-76,-54,76,40)
PINK, CREAM, ROSE="#d8aa95","#eddbbb","#b88376"
COPPER, EDGE, MAUVE="#bc9679","#887266","#835d6e"
GLASS, SAGE="#a89c9c","#9aa992"


def display(b,f):
    x,y=f.point(100,34)
    p=b.pen
    p.rounded_rectangle((x-44,y-21,x+43,y+20),5,ROSE,EDGE)
    p.rounded_rectangle((x-41,y-19,x+40,y+17),4,"#baaa9c","#8e7e74")
    p.polygon([(x+27,y-18),(x+38,y-18),(x+38,y+13),
               (x+33,y+12),(x+33,y-1)],"#a88991","#886e79")
    p.line((x+34,y-17,x+36,y-2),"#c2a5a3",2)
    # Eight individual bulbs surround an inset brass-ring vanity mirror.
    p.ellipse((x-20,y-18,x+8,y+8),"#c19b72",EDGE)
    p.ellipse((x-17,y-15,x+5,y+5),GLASS,"#8c8185")
    p.line((x-14,y+1,x-4,y-11),"#d1c0b3",2)
    for dx,dy in ((-16,-14),(-7,-17),(2,-14),(7,-6),(5,2),(-18,0),(-20,-7)):
        p.ellipse((x+dx-1,y+dy-1,x+dx+1,y+dy+1),"#f4ddab")
    p.rectangle((x-33,y+7,x+25,y+10),CREAM,EDGE)
    for dx in (-31,22):
        p.rectangle((x+dx,y+11,x+dx+2,y+16),COPPER)
    # Products share a counter, with pumps and towel spirals in silhouette.
    for dx,h,fill in ((-30,7,"#a68088"),(-25,5,SAGE),(13,6,ROSE)):
        p.rectangle((x+dx,y+6-h,x+dx+3,y+6),fill,EDGE)
        p.line((x+dx+1,y+5-h,x+dx+1,y+3-h,x+dx+4,y+3-h),EDGE)
    for dx,dy in ((21,4),(27,4),(24,0)):
        p.rounded_rectangle((x+dx-2,y+dy-2,x+dx+4,y+dy+2),2,CREAM,"#aa9783")
        p.point((x+dx,y+dy),"#bba78f")
    p.rounded_rectangle((x-14,y+10,x+1,y+15),3,"#b48686","#8c6f70")
    p.line((x-12,y+15,x-12,y+17),EDGE)
    p.line((x-1,y+15,x-1,y+17),EDGE)
    f.rect(55,3,144,9,SAGE,EDGE)
    for u in range(62,144,10):
        f.line(u,4,u,8,"#c4cab0")


def tower(b,f):
    # A fluted shell steps down towards the roof. The plaque overlaps its foot.
    for u,w,peak in ((3,49,82),(7,41,92),(12,31,100),(18,19,106)):
        f.rect(u,1,u+w,peak,CREAM,"#ab907b")
        f.line(u+2,60,u+2,peak-2,"#f6e5c8")
    cx,cy=f.point(28,74)
    p=b.pen
    crest=[(-26,0),(-25,-5),(-20,-7),(-16,-12),(-10,-12),(-5,-16),(4,-16),
           (10,-13),(16,-13),(21,-8),(26,-6),(28,-1),(28,6),(22,11),(-20,11),(-26,7)]
    p.polygon([(cx+a,cy+d) for a,d in crest],COPPER,EDGE)
    p.polygon([(cx+round(a*.93),cy+round(d*.87)) for a,d in crest],MAUVE,"#725365")
    for dx in (-6,0,6):
        p.line((cx+dx//2,cy-7,cx+dx,cy-11),"#f0cea1",2)
    letters=((16,16,16,16,31),(17,17,17,17,14),(17,27,21,17,17),(14,17,31,17,17))
    for i,rows in enumerate(letters):
        for j,row in enumerate(rows):
            for k in range(5):
                if row & (16>>k):
                    a,c=cx-21+i*11+k*2,cy-4+j*2
                    p.rectangle((a,c,a+1,c+1),"#f5e2b8")
    for w,h,tone,trim in ((16,53,CREAM,EDGE),(13,50,ROSE,EDGE),(11,48,"#66595d","#806565")):
        points=[(-w,0),(-w,h-12),(-w+2,h-6),(-w+7,h-1),(0,h+1),
                (w-7,h-1),(w-2,h-6),(w,h-12),(w,0)]
        f.poly([(28+a,d) for a,d in points],tone,trim)
    f.line(19,9,37,9,"#ba9d86",2)
    for u in (7,48):
        f.rect(u-2,26,u+2,40,"#f4ddab",EDGE)
        f.line(u,28,u,38,"#efc697")


def leaf(s):
    pts=[(0,36),(0,9),(2,4),(6,1),(10,0),(15,1),(19,4),(21,9),(21,36)]
    s.pen.polygon([s.point(x,y) for x,y in pts],ROSE,"#866c65")
    s.pen.polygon([s.point(x,y) for x,y in ((2,32),(2,10),(4,6),(8,3),(14,3),(18,6),(19,10),(19,32))],
                  GLASS,"#856f71")
    s.line([(3,17),(12,7)],"#cebcb2",2)
    s.line([(17,18),(17,27)],"#805f52",2)
    s.line([(16,18),(16,26)],"#e5c29b",2)
    s.line([(3,33),(18,33)],CREAM)


def build():
    b=Building("Front")
    b.ground((-82,-60,82,64))
    b.shadow(BODY)
    b.layer("Salon",BODY,solid=True)
    b.box(BODY,0,66,PINK,"#e0af9c")
    f=Facade(b,BODY)
    f.rect(0,1,152,4,CREAM,EDGE)
    b.box((-78,-56,78,42),63,67,CREAM,"#c7a78f")
    b.roof((-75,-53,75,39),68)
    b.unit((46,-41,64,-24),69)
    b.box((-76,-54,76,-51),68,75,CREAM,"#c9ad95")
    for x in (-76,73):
        b.box((x,-54,x+3,40),68,75,CREAM,"#c9ad95")
    b.box((-77,36,77,42),68,75,CREAM,PINK)
    f.line(62,59,140,59,CREAM,3)
    display(b,f)
    tower(b,f)
    b.instance("LumaEntrance","res://buildings/luma_salon/entrance/LumaDoor.tscn",-48,42)
    b.save(HERE,"LumaSalon","")
    swing_sheet((28,53),(2,11),leaf).save(HERE/"entrance/luma_leaf.png")


if __name__=="__main__":
    build()
