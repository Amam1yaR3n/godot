from pathlib import Path
from math import cos, sin, pi
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade, VIEWS, LIGHT, CREAM, SAND, TRIM, FRAME, INK, GOLD, corners
from urban_pixel import shrub

STUDIO=(-193,-68,32,53)
OFFICES=(31,-74,192,61)
LOBBY=(-48,35,42,77)
RED="#a56960"
LIP="#bc8273"
STEEL="#7d8580"


def stage(b):
    b.layer("Soundstage",STUDIO,solid=True)
    b.box(STUDIO,0,122,LIP,RED)
    f=Facade(b,STUDIO)
    f.rect(0,0,f.width,8,SAND,TRIM)
    for x in range(3,f.width-2,10):
        f.line(x,9,x,118,"#925f57")
    if b.view=="Back":
        f.shutter(20,110,68)
        f.door(135,23,h=48,glass=False)
        f.rect(19,70,110,75,LIGHT,TRIM)
    for x in range(-189,29,36):
        b.box((x,-67,x+4,53),122,127,LIP,RED)
    for y in range(-45,52,24):
        b.line([(-191,y,122),(31,y,122)],"#ad7364")


def dish(b):
    b.box((89,-43,133,-4),205,210,LIGHT,SAND)
    b.box((102,-32,119,-14),210,235,"#9b9b8d",STEEL)
    # An offset paraboloid. Its rim plane faces up and to the southeast.
    # Both interior ribs and the far support use the same world-space circle.
    def surface(angle,r=1):
        u=36*cos(angle)*r
        v=36*sin(angle)*r
        inset=7*(1-r*r)
        return (111+.82*u-.35*v-.43*inset,-23-.57*u-.50*v-.62*inset,260+.79*v-.65*inset)
    b.line([(109,-25,228),surface(0,0)],STEEL,6)
    b.line([(119,-17,229),surface(pi/2,.45)],TRIM,3)
    ring=[surface(i*2*pi/36) for i in range(36)]
    b.face(ring,"#d9d2c4",INK)
    for i in range(0,36,4):
        b.line([surface(i*pi/18,r) for r in (.08,.3,.55,.8,1)],"#b6ac9e")
    for r in (.55,.88):
        b.line([surface(i*pi/18,r) for i in range(37)],"#c1b8aa")
    b.line(ring+[ring[0]],INK,2)
    feed=(139,13,286)
    for j in (2,16,27):
        b.line([ring[j],feed],STEEL,2)
    b.box((136,10,143,16),282,291,LIGHT,SAND)


def mast(b):
    x,y=61,-45
    for dx in (-8,8):
        b.line([(x+dx,y,205),(x,y,285)],STEEL,3)
    for j in range(5):
        lo,hi=205+14*j,219+14*j
        a,c=8*(285-lo)/80,8*(285-hi)/80
        b.line([(x-a,y,lo),(x+c,y,hi)],RED,2)
        b.line([(x+a,y,lo),(x-c,y,hi)],STEEL)
    b.line([(x,y,280),(x,y,302)],INK,2)
    b.box((x-2,y-2,x+2,y+2),295,300,LIP,RED)


def newsroom(b):
    b.layer("Newsroom",OFFICES,solid=True)
    b.box(OFFICES,0,204,LIGHT,CREAM)
    f=Facade(b,OFFICES)
    for floor in range(4):
        z=3+floor*50
        for j in range(3):
            x=7+j*((f.width-10)//3)
            f.window(x,x+(f.width-20)//3-4,z+7,z+38,3,"#748d9e")
        f.rect(0,z+42,f.width,z+48,LIGHT,TRIM)
    if b.view=="Back":
        f.door(68,23,h=48,glass=False)
    b.roof(OFFICES,204)
    mast(b)
    dish(b)
    b.unit((144,-22,175,-3),205)


def foyer(b):
    b.layer("Reception",LOBBY,solid=True)
    b.box(LOBBY,0,66,LIGHT,CREAM)
    b.roof(LOBBY,66)
    f=Facade(b,LOBBY)
    if b.view=="Front":
        f.door(22,23,h=49)
        f.door(45,23,h=49)
        f.rect(2,53,88,72,CREAM,TRIM)
        f.rect(9,56,31,68,FRAME,INK)
        for j,c in enumerate((GOLD,"#8fa27e","#b78379","#839cb1")):
            f.rect(11+5*j,58,15+5*j,66,c)
        for x,bits in zip((39,49,59,69),("110101110101110","101101111101101","111010010010010","101101101101010")):
            for i,v in enumerate(bits):
                if v=="1": f.rect(x+2*(i%3),56+2*(4-i//3),x+2*(i%3)+1,57+2*(4-i//3),FRAME)
    else:
        f.window(5,f.width-5,11,47,2)


def draw(b):
    b.ground((-198,-80,197,103))
    b.shadow(STUDIO,OFFICES)
    stage(b)
    newsroom(b)
    foyer(b)


if __name__=="__main__":
    for view in VIEWS:
        b=Building(view)
        draw(b)
        b.save(HERE,"CoastTelevision","")
