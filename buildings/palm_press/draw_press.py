"""Palm Press, a small Deco coffeehouse on Retail Cross."""
from math import cos, radians, sin
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from urban_pixel import lettering

WALL=(-79,-44,79,40)
MINT, CREAM, EDGE="#a5b99d","#edddbf","#756e60"
WOOD, WALNUT, GLASS="#ab805e","#715a4b","#81978a"


def arch(pen,left,top,right,bottom,fill):
    diameter=right-left
    pen.pieslice((left,top,right,top+diameter),180,360,fill=fill)
    pen.rectangle((left,top+diameter//2,right,bottom),fill)


def shopwindow(f, left, dining):
    x,y=f.point(left,10)
    pen=f.pen
    arch(pen,x,y-49,x+36,y,"#e4d4af")
    arch(pen,x+2,y-47,x+34,y-2,WALNUT)
    arch(pen,x+4,y-45,x+32,y-4,GLASS)
    pen.line((x+8,y-25,x+18,y-37),"#afc0ad",2)
    pen.line((x+24,y-39,x+24,y-31),"#776e58")
    pen.pieslice((x+20,y-32,x+28,y-22),180,360,fill="#edd69f",outline="#a98c5f")
    if dining:
        pen.rounded_rectangle((x+5,y-19,x+30,y-6),3,"#be8967","#986e58")
        for dx in (10,16,23):
            pen.line((x+dx,y-17,x+dx,y-12),"#a5765e")
        pen.rectangle((x+12,y-13,x+27,y-11),"#e6c69a","#997f60")
        pen.line((x+20,y-10,x+20,y-5),WALNUT)
        pen.rectangle((x+18,y-17,x+20,y-14),"#b0b191")
    else:
        pen.rectangle((x+4,y-10,x+32,y-6),"#be9a70",WALNUT)
        pen.polygon([(x+8,y-12),(x+9,y-19),(x+14,y-19),(x+15,y-12)],"#ceccc0","#7f8275")
        pen.line([(x+9,y-15),(x+6,y-17),(x+5,y-19)],"#d6d2bf")
        pen.ellipse((x+19,y-16,x+25,y-11),"#906a50",WALNUT)
        pen.polygon([(x+18,y-22),(x+26,y-22),(x+23,y-17),(x+21,y-17)],CREAM,WOOD)
        pen.line((x+7,y-23,x+16,y-23),WOOD,2)
    f.rect(left+1,7,left+35,10,CREAM,EDGE)
    f.rect(left+2,1,left+34,6,MINT,"#91a78e")


def sign(b,f):
    cx,cy=f.point(79,83)
    plate=[(-64,-5),(-60,-10),(59,-10),(64,-5),(64,5),(59,10),(-60,10),(-64,5)]
    b.pen.polygon([(cx+x,cy+y+1) for x,y in plate],WOOD,EDGE)
    b.pen.polygon([(cx+x,cy+y) for x,y in plate],CREAM,EDGE)
    b.pen.polygon([(cx+round(x*.96),cy+round(y*.77)) for x,y in plate],"#425e66")
    for x,y in ((-55,-1),(-55,-5),(-52,-7),(-49,-7),(-46,-7),(-43,-6),(-40,-3),(-39,0)):
        b.pen.line((cx-48,cy+3,cx+x,cy+y),"#cea26e",2)
    b.pen.line((cx-48,cy+3,cx-50,cy+6),"#bf9460",2)
    lettering(f,47,89,"PAL","#f8e8c9",scale=2)
    # The middle notch in the wider M separates it from an H on the street sign.
    x,y=f.point(71,89)
    for row,bits in enumerate((17,27,21,17,17)):
        for col in range(5):
            if bits & (16 >> col):
                px,py=x+2*col,y+2*row
                b.pen.rectangle((px,py,px+1,py+1),"#f8e8c9")
    lettering(f,87,89,"PRESS","#f8e8c9",scale=2)


def potted_palm(b):
    rect=(-71,45,-55,57)
    b.layer("Palm",rect,solid=True)
    x,y=b.project(-63,52)
    b.pen.polygon([(x-8,y-11),(x+8,y-11),(x+6,y),(x-6,y)],CREAM,EDGE)
    b.pen.ellipse((x-8,y-14,x+8,y-9),"#a59b7f",EDGE)
    b.pen.line((x,y-11,x+1,y-25),WOOD,3)
    for dx,dy in ((-15,-23),(-13,-30),(-7,-34),(6,-37),(13,-32),(16,-25)):
        b.pen.polygon([(x,y-22),(x+dx//2,y+dy-3),(x+dx,y+dy),
                       (x+dx,y+dy+3),(x+dx//2,y+dy),(x+1,y-21)],"#85a073","#586f56")


def elevation():
    b=Building("Front")
    b.ground((-83,-49,83,75))
    b.shadow(WALL)
    b.layer("Coffeehouse",WALL,solid=True)
    b.box(WALL,0,89,"#c1b59e",MINT,EDGE)
    f=Facade(b,WALL)
    for x in (1,152):
        f.rect(x,2,x+5,87,"#b6c6ab","#8a9d87")
        f.rect(x,13,x+6,16,CREAM)
    shopwindow(f,65,False)
    shopwindow(f,106,True)
    x,y=f.point(16,0)
    arch(b.pen,x,y-60,x+44,y,CREAM)
    arch(b.pen,x+4,y-56,x+40,y,WALNUT)
    arch(b.pen,x+6,y-54,x+38,y-1,GLASS)
    for dx in (8,19,32):
        b.pen.line((x+22,y-37,x+dx,y-(49 if dx!=19 else 53)),WOOD,2)
    b.pen.rectangle((x+6,y-38,x+38,y-1),"#555b4f",WALNUT)
    b.pen.line((x+7,y-10,x+37,y-10),"#b09570",2)
    b.pen.line((x+4,y,x+40,y),CREAM)
    for dx in (2,7,33,39):
        b.pen.line((x+dx,y-42,x+dx+2,y-44),"#c9b99f")
    f.line(12,50,12,58,WOOD,2)
    f.poly([(7,45),(8,49),(12,52),(16,48),(17,45)],"#cfaa72","#937650")
    f.line(9,44,15,44,"#f6dc9d",2)
    b.roof(WALL,90)
    b.unit((28,-33,49,-15),91)
    b.box((-3,-33,7,-24),91,98,"#c9bcab","#a49d8e",EDGE)
    # The parapet steps up over the arched door; it sits against the roof's front edge.
    crown=[(-79,88),(-79,98),(-63,98),(-63,103),(-45,103),(-45,109),
           (-28,109),(-28,115),(-13,115),(-13,108),(3,108),(3,102),
           (19,102),(19,98),(78,98),(78,88)]
    b.face([(x,39,z) for x,z in crown],CREAM,EDGE)
    b.line([(x,39,z-3) for x,z in crown[1:-1]],"#99ad94",2)
    for x,z in ((-28,101),(-24,105),(-20,109),(-16,105)):
        b.line([(x,39,93),(x,39,z)],"#9bb398",2)
    sign(b,f)
    potted_palm(b)
    b.instance("Entrance","res://buildings/palm_press/entrance/PalmDoor.tscn",-41,42)
    b.save(HERE,"PalmPress","")


def oak_doors():
    sheet=Image.new("RGBA",(38*7,50))
    for frame in range(7):
        im=Image.new("RGBA",(38,50))
        pen=ImageDraw.Draw(im)
        angle=radians(frame*13)
        for hinge,side in ((3,1),(33,-1)):
            def pt(x,y):
                return hinge+side*round(x*cos(angle)),9+y-round(.4*x*sin(angle))
            def panel(l,t,r,b,tone,edge):
                pen.polygon([pt(l,t),pt(r,t),pt(r,b),pt(l,b)],tone,edge)
            panel(0,0,15,36,WOOD,WALNUT)
            panel(3,3,12,23,GLASS,WALNUT)
            pen.line([pt(4,12),pt(8,6)],"#aebab0")
            panel(3,27,12,33,"#a0795d","#89664e")
            pen.line([pt(13,17),pt(13,24)],"#e6bd7b",2)
        sheet.paste(im,(38*frame,0))
    sheet.save(HERE/"entrance"/"oak_pair.png")


if __name__=="__main__":
    elevation()
    oak_doors()
