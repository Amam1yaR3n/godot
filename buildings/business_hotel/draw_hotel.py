from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade, VIEWS, LIGHT, CREAM, SAND, INK, TRIM, FRAME, GOLD, corners
from urban_pixel import shrub

PODIUM=(-173,-90,173,73)
TOWER=(-75,-80,75,48)
HEAD=(-20,-57,38,-20)
WARM="#ddc2a9"
BLUE="#718b9c"
COPPER="#b57d5d"
HEIGHT=502


def flag(b,x):
    y=28
    b.line([(x,y,115),(x,y,157)],"#836e57",2)
    b.face([(x+1,y,154),(x+10,y,152),(x+19,y,154),(x+19,y,140),(x+10,y,138),(x+1,y,140)],BLUE,FRAME)
    b.line([(x+8,y,143),(x+8,y,150)],LIGHT)
    b.line([(x+5,y,144),(x+8,y,142),(x+11,y,144)],LIGHT)


def lobby(b):
    b.box(PODIUM,0,113,CREAM,WARM)
    f=Facade(b,PODIUM)
    if b.view=='Front':
        for x in (10,64,237,291):
            f.window(x,x+44,9,48,2,BLUE)
            f.rect(x+7,12,x+17,19,"#9c7e65",TRIM)
            f.line(x+22,17,x+34,17,GOLD,2)
            f.line(x+28,9,x+28,17,TRIM,2)
            f.window(x,x+44,71,102,2,BLUE)
        f.door(148,25,h=50)
        f.door(173,25,h=50)
        # A shell-shaped escutcheon sits above the copper drive canopy.
        f.poly([(138,73),(138,87),(150,87),(153,97),(161,104),(173,108),
                (185,104),(193,97),(196,87),(208,87),(208,73)],COPPER,TRIM)
        for dx in (-8,-4,0,4,8):
            f.line(173,86,173+dx,96-abs(dx)//2,GOLD,2)
    elif b.view=='Back':
        f.shutter(20,79,49)
        f.door(146,23,h=48,glass=False)
        for x in (95,192,248):
            f.window(x,x+42,67,101,3,BLUE)
        for x in (205,231,257):
            f.rect(x,5,x+20,32,SAND,TRIM)
            for h in range(9,30,4): f.line(x+3,h,x+17,h,INK)
    else:
        f.door(25,23,h=48,glass=False)
        for x in (62,105):
            f.window(x,x+31,13,47,2,BLUE)
            f.window(x,x+31,72,102,2,BLUE)
    f.rect(0,53,f.width,57,LIGHT,TRIM)
    b.roof(PODIUM,113)
    for x in (-139,121): flag(b,x)


def rooms(b):
    b.box(TOWER,114,HEIGHT,CREAM,WARM)
    f=Facade(b,TOWER)
    for i in range(8):
        h=114+i*48
        for x in (8,f.width//2+4):
            w=f.width//2-13
            f.window(x,x+w,h+5,h+37,3,BLUE)
            curtain_x=x+3 if i%3 else x+w-11
            f.rect(curtain_x,h+8,curtain_x+7,h+33,"#b9b4a2")
            if b.view in ("Front","Back"):
                for dx in range(2,w,6): f.line(x+dx,h+4,x+dx,h+15,FRAME)
                f.line(x,h+15,x+w,h+15,INK,2)
                f.rect(x+12,h+3,x+33,h+9,COPPER,TRIM)
                f.rect(x+13,h+9,x+32,h+13,"#87966e")
                for dx in (15,22,29): f.line(x+dx,h+13,x+dx+2,h+14,"#cf927a")
        f.rect(0,h+39,f.width,h+43,LIGHT,TRIM)
    b.box((-79,-84,79,52),495,503,COPPER,"#985f4c")
    b.roof(TOWER,504)
    b.box(HEAD,505,527,LIGHT,CREAM)
    f=Facade(b,HEAD)
    f.rect(4,509,18,520,SAND,TRIM)
    for h in range(511,521,3): f.line(6,h,16,h,INK)
    b.unit((-63,-45,-39,-20),505)


def canopy(b):
    for i,x in enumerate((-92,92)):
        r=(x-4,123,x+4,135)
        b.layer("DrivePillar"+str(i),r,solid=True)
        b.box(r,0,82,COPPER,"#9b745f")
        b.box((x-6,121,x+6,138),0,7,SAND,TRIM)
    r=(-108,68,108,143)
    b.layer("CopperCanopy",r)
    b.box(r,80,86,COPPER,"#926951")
    for j in range(6):
        y=68+j*12
        h=(87,92,96,96,92,87)[j]
        nxt=(92,96,96,92,87,86)[j]
        b.face([(-108,y,h),(108,y,h),(108,y+12,nxt),(-108,y+12,nxt)],
               ("#b27b60","#c98f6e","#d8a57e","#d1a078","#c28a69","#ab7559")[j])
        for x in range(-102,107,23):
            b.line([(x,y,h),(x,y+12,nxt)],"#a4775c")


def draw(b):
    b.ground((-183,-95,183,176))
    b.shadow(PODIUM)
    b.layer("Hotel",PODIUM,solid=True)
    lobby(b)
    rooms(b)
    if b.view!="Back":
        canopy(b)
    else:
        for i,x in enumerate((-92,92)):
            b.solids.append(("DrivePillar"+str(i),(x-4,123,x+4,135)))
    if b.view=="Front":
        for i,x in enumerate((-154,126)):
            r=(x,76,x+23,91)
            b.layer("LobbyPlanter"+str(i),r,solid=True)
            b.box(r,1,11,CREAM,SAND)
            for dx in (4,12,20): shrub(b,x+dx,82,16,7)


if __name__=="__main__":
    for view in VIEWS:
        b=Building(view)
        draw(b)
        b.save(HERE,"BusinessHotel","")
