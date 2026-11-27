from math import cos, sin, pi
from pathlib import Path
from random import Random
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Facade, draw_views, CREAM, LIGHT, SAND, TRIM, INK, FRAME, CORAL, GOLD

HALL=(-124,-59,124,52)
BRICK='#c69479'
MORTAR='#ceaa8c'
STEEL='#4f7066'


def arch(f,x,w):
    def outline(span,base):
        return [(x-span,50),(x-span,base)]+[(x+span*cos(pi-i*pi/16),base+span*sin(pi-i*pi/16)) for i in range(17)]+[(x+span,50)]
    f.poly(outline(w,75),CREAM,TRIM)
    f.poly(outline(w-5,75),'#637e75',FRAME)
    for dx in (-(w//2),0,w//2):
        h=75+((w-5)**2-dx**2)**.5
        f.line(x+dx,51,x+dx,h,SAND)
    f.line(x-w+5,75,x+w-5,75,SAND)
    f.line(x-w+5,61,x+w-5,61,SAND)
    for j in (2,4,6):
        a=pi*j/8
        f.line(x+(w-5)*cos(a),75+(w-5)*sin(a),x+w*cos(a),75+w*sin(a),TRIM)


def draw(b):
    b.ground((-133,-96,134,117))
    b.shadow(HALL)
    b.layer('BrickMarket',HALL,solid=True)
    b.box(HALL,0,116,CREAM,BRICK)
    f=Facade(b,HALL)
    rng=Random(831)
    for z in range(4,115,5):
        for x in range(-7 if z%2 else 0,f.width-2,13):
            if rng.random()<.32: f.rect(max(1,x+1),z,min(f.width-1,x+10),z+2,rng.choice([MORTAR,'#bc886f','#d3a78b']))
    if b.view=='Front':
        for i,x in enumerate((40,123,206)):
            arch(f,x,32)
            l,r=x-28,x+28
            f.rect(l,15,r,50,'#706b5e',INK)
            f.rect(l-2,13,r+2,17,LIGHT,TRIM)
            for j in range(3):
                p=l+8+15*j
                if i==0: f.poly([(p,18),(p+1,22),(p+4,25),(p+8,24),(p+10,18)],GOLD,TRIM)
                elif i==1: f.rect(p,18,p+7,25,(CORAL,GOLD,CREAM)[j],TRIM)
                else:
                    f.poly([(p,23),(p+7,23),(p+3,17)],GOLD,TRIM)
                    f.rect(p,23,p+7,28,(CREAM,CORAL,GOLD)[j],TRIM)
            f.awning(l-3,r+3,50,CORAL)
            for p,dx in ((l,4),(r,-4)):
                f.poly([(p,18),(p+dx,22),(p+dx,43),(p,47)],'#91a597',FRAME)
        f.door(79,21,h=46)
        for x in (2,73,161,243): f.rect(x,0,x+3,114,STEEL,FRAME)
    elif b.view=='Back':
        f.shutter(47,144,54,b=11); f.door(192,24,glass=False)
        for x in (17,164,219):
            f.window(x,x+16,71,93,1)
    else:
        # An old painted sun and wave remain visible through the faded limewash.
        f.rect(11,34,100,78,'#ccab8c','#b49377')
        a,y=f.point(52,58)
        b.pen.ellipse((a-10,y-10,a+10,y+10),'#cfab79')
        for z in (40,46):
            pts=[f.point(x,z+3*sin(x/9)) for x in range(16,95)]
            b.pen.line(pts,'#a4a58a',3)
        for x in range(20,97,15): f.line(x,52,x+5,52,MORTAR)
    f.rect(0,110,f.width,116,STEEL,FRAME)
    b.roof(HALL,117)
    for x in (-87,66): b.unit((x,-44,x+25,-22),119)
    for x in (-16,2): b.box((x,-13,x+6,-5),119,133,'#c1b6a4',TRIM)
    dock=(-22,-92,85,-59)
    b.layer('DeliveryPlatform',dock,solid=True)
    b.box(dock,0,11,'#c0b097','#a2927d')
    for x in (-13,63): b.box((x,-93,x+12,-89),2,8,INK,FRAME)
    for i,x in enumerate((-95,-30,40,99)):
        y=89
        r=(x-14,y-7,x+14,y+7)
        b.layer('DiningTable'+str(i),r,solid=True)
        for j,dx in enumerate((-12,12)):
            color=(GOLD,CORAL,'#80a698')[(i+j)%3]
            b.box((x+dx-3,y-3,x+dx+3,y+4),3,9,color,TRIM)
            b.box((x+dx-3,y+3,x+dx+3,y+5),8,19,color,TRIM)
        b.box((x-2,y-2,x+2,y+2),0,14,STEEL,FRAME)
        b.box((x-8,y-6,x+8,y+6),14,16,LIGHT,TRIM)
    for i,(a,c) in enumerate(((-123,-52),(-12,24),(62,124))):
        r=(a,111,c,114)
        b.layer('TerraceRail'+str(i),r,solid=True)
        b.rail((a,112),(c,112),0,14)


if __name__=='__main__': draw_views(__file__,'RioFoodHall',draw)
