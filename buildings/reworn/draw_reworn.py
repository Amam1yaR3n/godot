"""Adapted cottage with a projecting dress window and a treadle-machine display."""
from pathlib import Path
from math import cos, sin, tau
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from urban_pixel import lettering
from swing_door import swing_sheet

BODY=(-70,-51,70,39)
WINE, TRIM, CREAM="#805e6e","#a97d84","#e8d3ad"
EDGE, SLATE, ROOF="#6a6155","#6d796b","#8d9580"
GLASS="#88998a"


def coat_rail(f):
    f.line(4,43,38,43,EDGE,3)
    for i,(x,tone) in enumerate(((10,"#c6a073"),(21,"#7f97a3"),(32,"#93a17c"))):
        f.line(x,40,x,43,EDGE)
        f.poly([(x-4,35),(x,40),(x+4,35)],"#b28d63",EDGE)
        hem=(12,20,17)[i]
        f.poly([(x-3,37),(x-6,33),(x-7,22),(x-4,21),(x-3,25),(x-4,hem),
                (x+4,hem),(x+4,25),(x+5,21),(x+7,22),(x+6,33),(x+3,37)],
               tone,EDGE)
        f.line(x-2,36,x,32,EDGE)
        f.line(x,32,x,hem+2,EDGE)
        if i==0: f.line(x-3,24,x+3,24,"#927550")
        if i==2: f.line(x-3,30,x+3,30,CREAM)


def bow_window(b):
    outline=[(10,40),(62,40),(62,46),(55,52),(17,52),(10,46)]
    for z in (8,54):
        b.face([(*p,z) for p in outline],TRIM,WINE)
    for i in range(2,5):
        a,c=outline[i],outline[i+1]
        b.face([(*a,9),(*c,9),(*c,53),(*a,53)],GLASS,WINE)
        b.line([(*a,11),(*a,52)],TRIM,2)
    b.face([(10,39,60),(62,39,60),(62,46,56),(55,52,54),(17,52,54),(10,46,56)],ROOF,SLATE)
    f=Facade(b,(17,48,55,52))
    f.rect(1,9,36,13,"#bb9276","#8f6c57")
    f.rect(11,39,14,44,"#d5b088",EDGE)
    f.poly([(7,40),(10,41),(15,41),(19,38),(20,32),(16,31),(15,28),(21,15),
            (5,15),(10,28),(9,31),(5,32)],"#bc7569","#8d615a")
    for h,l,r in ((20,8,18),(24,10,16),(31,11,16),(35,7,18)):
        f.line(l,h,r,h,"#d09b7e")
    f.line(12,16,12,38,"#d2a084")
    f.line(10,28,16,28,"#86665b",2)
    f.rect(24,16,34,24,"#ad835f","#7f6652")
    f.poly([(25,24),(26,28),(29,29),(32,28),(33,24),(31,24),(30,27),(28,27),(27,24)],"#a18362",EDGE)


def gable(b,f):
    for sign in (-1,1):
        x=sign*75
        b.face([(0,-55,110),(x,-55,65),(x,43,65),(0,43,110)],ROOF if sign<0 else "#83907d",SLATE)
        for d in range(10,76,13):
            h=110-45*d/75
            b.line([(sign*d,-53,h),(sign*d,42,h)],"#778573")
            for y in range(-48+(d%2)*9,40,22):
                dd=d+7
                b.line([(sign*d,y,h),(sign*dd,y,110-45*dd/75)],"#778573")
    b.face([(-73,42,64),(0,42,109),(73,42,64)],CREAM,EDGE)
    b.line([(-74,43,66),(0,43,111),(74,43,66)],SLATE,3)
    b.line([(-70,43,66),(0,43,108),(70,43,66)],"#ded1b0")
    x,y=b.project(0,42,98)
    b.pen.ellipse((x-5,y-4,x+5,y+4),WINE,"#a48876")
    b.pen.line((x-3,y-1,x+3,y-1),TRIM)
    b.pen.line((x-3,y+2,x+3,y+2),TRIM)
    cx,cy=f.point(70,68)
    form=[(-40,-6),(-35,-9),(-13,-9),(-8,-14),(7,-14),(13,-9),(35,-9),(40,-6),
          (40,9),(36,12),(-36,12),(-40,9)]
    b.pen.polygon([(cx+x,cy+y) for x,y in form],WINE,"#654f59")
    b.pen.line([(cx-9,cy-8),(cx-1,cy-11),(cx-1,cy-13),(cx+1,cy-13)],"#ebc9a0")
    b.pen.line([(cx-9,cy-8),(cx+8,cy-8),(cx+1,cy-11)],"#ebc9a0")
    letters=((30,17,30,20,18,17),(31,16,30,16,16,31),(17,17,21,21,27,17),
             (14,17,17,17,17,14),(30,17,30,20,18,17),(17,25,21,19,17,17))
    for i,rows in enumerate(letters):
        for row,bits in enumerate(rows):
            for col in range(5):
                if bits & (16 >> col):
                    x,y=cx-35+i*12+col*2,cy-6+row*2
                    b.pen.rectangle((x,y,x+1,y+1),"#f7e6bf")
    lettering(f,59,59,"THRIFT","#eac69c")


def sewing_table(b):
    rect=(29,58,67,70)
    b.layer("SewingTable",rect,solid=True)
    x,y=b.project(47,65)
    p=b.pen
    for dx in (-15,12):
        p.line([(x+dx,y),(x+dx+1,y-14)],EDGE,2)
    p.line((x-14,y-3,x+13,y-3),EDGE)
    p.ellipse((x+5,y-12,x+14,y-1),outline=EDGE,width=2)
    p.line((x+7,y-4,x+12,y-10),EDGE)
    b.box(rect,15,18,"#bf996e","#947655",EDGE)
    p.polygon([(x-10,y-16),(x-10,y-18),(x-6,y-18),(x-5,y-22),(x-12,y-22),
               (x-12,y-20),(x-14,y-20),(x-14,y-24),(x-4,y-25),(x-3,y-28),
               (x,y-28),(x+1,y-18),(x+5,y-17),(x+5,y-15)],"#5f6660","#4f5750")
    p.line((x-12,y-19,x-12,y-16),"#b9b9a5")


def elevation():
    b=Building("Front")
    b.ground((-76,-54,76,73))
    b.shadow(BODY)
    b.layer("ThriftShop",BODY,solid=True)
    b.box(BODY,0,65,CREAM,CREAM,EDGE)
    f=Facade(b,BODY)
    for z in range(6,65,8): f.line(1,z,139,z,"#ceb996")
    coat_rail(f)
    f.rect(41,0,70,54,TRIM,WINE)
    f.rect(44,2,67,50,"#586056","#706457")
    f.line(45,20,65,20,"#b79c71",2)
    f.line(41,1,70,1,"#f4dfbd")
    f.rect(72,26,76,32,"#c6a573","#9a805b")
    bow_window(b)
    b.solids.append(("WindowBay",(11,39,61,52)))
    gable(b,f)
    sewing_table(b)
    b.instance("Entrance","res://buildings/reworn/entrance/ThriftDoor.tscn",-15,42)
    b.save(HERE,"Reworn","")


def door(face):
    face.panel(0,0,22,38,TRIM,"#775d63")
    points=[face.point(11+round(6*cos(i*tau/20)),14+round(11*sin(i*tau/20))) for i in range(20)]
    face.pen.polygon(points,GLASS,WINE)
    face.line([(7,18),(13,9)],"#c3c9b4",2)
    face.panel(3,27,19,35,"#9c747c",WINE)
    face.line([(18,21),(18,25)],"#e2be81",2)


if __name__=="__main__":
    elevation()
    swing_sheet((31,54),(2,12),door).save(HERE/"entrance/oval_leaf.png")
