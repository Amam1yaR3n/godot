from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade, VIEWS, LIGHT, CREAM, SAND, INK, TRIM, FRAME, GOLD
from urban_pixel import curtain, slab, shrub

CORE=(-153,-66,-84,89)
WING=(-84,-88,148,89)
LOBBY=(-84,-88,137,49)
COPPER="#b77f67"
BRICK="#995f50"


def curved(rect, radius=24):
    l,t,r,s=rect
    return [(l,t),(r,t),(r,s-radius),(r-2,s-radius//2),(r-8,s-5),(r-radius,s),(l,s)]


def clock(b):
    rect=(-160,45,-138,78)
    f=Facade(b,rect)
    x,y=f.point(f.width//2,255)
    pen=b.pen
    pen.line((x,y-16,x,y-31),INK,3)
    pen.line((x,y-31,x+14,y-31),BRICK,4)
    pen.rounded_rectangle((x-13,y-14,x+13,y+14),radius=3,fill=COPPER,outline=INK)
    pen.rectangle((x-10,y-10,x+10,y+10),LIGHT,TRIM)
    for dx,dy in ((0,-8),(-8,0),(8,0),(0,8)):
        pen.point((x+dx,y+dy),INK)
    pen.line((x-5,y-4,x,y+1,x+6,y-5),FRAME,2)


def core(b):
    b.box(CORE,0,303,'#d8a68a',COPPER)
    f=Facade(b,CORE)
    for i in range(5):
        h=9+i*54
        f.line(2,h+43,f.width-2,h+43,BRICK)
        if b.view!='Side':
            k=21
            f.window(k,k+25,h+5,h+41,1,"#5c7a76")
            for step in range(6):
                l=k+3+step*3
                f.rect(l,h+7+step*3,l+3,h+10+step*3,SAND)
            f.line(k+3,h+16,k+21,h+34,GOLD)
    b.box((-149,-62,-88,85),303,307,'#c6957a',BRICK)
    b.unit((-140,-40,-100,-13),307)
    if b.view in ("Front","Back"):
        clock(b)


def glass_wing(b):
    wing=curved(WING)
    b.box(LOBBY,0,101,CREAM,"#688580")
    curtain(b,curved(LOBBY,10),2,98,31)
    f=Facade(b,LOBBY)
    if b.view=='Front':
        f.rect(30,8,70,21,"#b9a88b",TRIM)
        f.rect(45,22,56,28,FRAME,INK)
        f.door(156,23,h=49)
        f.door(179,23,h=49)
    elif b.view=='Back':
        f.rect(0,0,f.width,98,"#bba999",TRIM)
        for x in (12,108):
            f.window(x,x+40,57,80,3)
        f.shutter(24,91,48)
        f.door(161,23,h=48,glass=False)
    else:
        f.door(14,24,h=48)
    if b.view!="Front":
        b.box((121,66,131,80),0,100,LIGHT,CREAM)
    for h in (100,155,210):
        slab(b,wing,h,h+8,LIGHT,CREAM)
        curtain(b,wing,h+8,h+55)
        pane=Facade(b,WING)
        for x in range(15,pane.width-23,65):
            pane.rect(x,h+12,x+19,h+15,"#687a6e")
            pane.rect(x+6,h+17,x+15,h+24,"#57746e",FRAME)
            pane.line(x+9,h+15,x+9,h+18,FRAME)
    slab(b,wing,265,272,LIGHT,CREAM)
    garden=curved((-80,-84,144,84),23)
    b.face([(*p,272) for p in garden],"#c8bda6",TRIM)
    for x in (-54,-19,61,94):
        b.box((x,-29,x+23,-5),272,279,LIGHT,SAND)
        for dx in (4,13,21):
            shrub(b,x+dx,-15,282,8)
    b.box((89,8,111,32),272,280,CREAM,SAND)
    b.box((97,16,101,23),280,303,"#9c7d60","#8b7058")
    for dx,dy,dz,r in ((-8,1,0,13),(7,4,2,15),(-2,-1,9,13)):
        shrub(b,99+dx,20+dy,305+dz,r)
    # The pergola's open cross beams throw gaps against the sky.
    for x in (-6,49):
        for y in (-56,-14):
            b.box((x,y,x+3,y+4),272,305,GOLD,"#9c795c")
    for x in range(-9,55,9):
        b.box((x,-60,x+3,-9),304,308,"#cfa97d","#947358")
    b.box((-10,-17,56,-12),302,306,GOLD,"#96745e")
    for a,c in zip(garden,garden[1:]+garden[:1]):
        b.rail(a,c,272,22)


def draw(b):
    b.ground((-166,-94,157,113))
    b.shadow(CORE,LOBBY)
    b.layer("Office",LOBBY if b.view=="Front" else WING)
    if b.view=='Side':
        core(b)
        glass_wing(b)
    else:
        glass_wing(b)
        core(b)
    if b.view=="Front":
        column=(121,66,131,80)
        b.layer("PorchPier",column)
        b.box(column,0,100,LIGHT,CREAM)
    b.solids.extend([("StairTower",CORE),("Lobby",LOBBY),("ArcadePier",(121,66,131,80))])


if __name__=="__main__":
    for view in VIEWS:
        b=Building(view)
        draw(b)
        b.save(HERE,"CornerOffices","")
