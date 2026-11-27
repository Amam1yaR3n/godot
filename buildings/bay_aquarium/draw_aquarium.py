from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from commercial_pixel import draw_views, Facade, LIGHT, CREAM, SAND, INK, TRIM, FRAME
from urban_pixel import visible_walls
from aquarium_form import STATIONS, front_y, height, ring

TEAL="#739d99"
WOOD="#b59373"


def porthole(f,x,z,r=12):
    cx,cy=f.point(x,z)
    for rad,fill,edge in ((r,LIGHT,INK),(r-2,TEAL,FRAME),(r-4,"#6f9299",FRAME)):
        f.pen.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),fill,edge)
    f.pen.line((cx-r+4,cy,cx+r-4,cy),"#c1ccc1")
    f.pen.line((cx,cy-r+4,cx,cy+r-4),"#c1ccc1")


def tank(f,x):
    f.window(x,x+23,12,43,1,"#759da0")
    for i in range(2):
        l=x+5+i*5
        h=22+i*8
        f.poly([(l,h),(l+3,h+3),(l+7,h+2),(l+9,h+4),(l+9,h-1),(l+6,h),(l+3,h-2)],FRAME)


def exhibit(b):
    plan=ring()
    sort=(-174,-100,174,-14 if b.view=="Front" else 62)
    b.layer("MarineExhibits",sort)
    b.solid_plans.append(("Exhibits",plan))
    for a,c in visible_walls(b,plan):
        wall=[(*a,0),(*c,0),(*c,height(c[0])),(*a,height(a[0]))]
        b.face(wall,CREAM,TRIM)
        b.face([(*a,0),(*c,0),(*c,7),(*a,7)],SAND,TRIM)
    if b.view=="Front":
        f=Facade(b,(-42,-100,42,-14))
        f.door(30,24,h=50)
        for x in (3,58):tank(f,x)
        f.poly([(13,61),(13,71),(28,71),(34,79),(44,82),(52,79),(57,72),
                (71,72),(71,61)],TEAL,FRAME)
        f.poly([(30,72),(37,72),(40,68),(47,68),(53,74),(55,73),
                (51,67),(45,64),(36,65),(32,67)],LIGHT)
        for x in (-130,130):
            wing=Facade(b,(x-21,-100,x+21,62))
            porthole(wing,21,41)
            cx,cy=wing.point(21+(24 if x>0 else -24),28)
            for r,fill in ((7,"#bf876d"),(4,CREAM),(2,"#bda88e")):
                b.pen.ellipse((cx-r,cy-r,cx+r,cy+r),fill,INK if r==7 else None)
            for dx,dy in ((-5,-3),(4,3)):
                b.pen.rectangle((cx+dx-1,cy+dy-1,cx+dx+1,cy+dy+1),LIGHT)
    else:
        f=Facade(b,(-174,-100,174,62))
        for x in range(26,f.width-15,60):porthole(f,x,44,11)
        if b.view=="Back":
            f.door(157,22,h=48,glass=False)
            f.rect(196,9,226,34,SAND,TRIM)
            for h in range(16,31,4):f.line(201,h,221,h,INK)
    # The eave folds into the court with the ticket hall, leaving the approach open.
    for l,r in zip(STATIONS,STATIONS[1:]):
        corner=lambda x,v:(x,-103+v*(front_y(x)+107),height(x)+3)
        a,c,d,e=corner(l,0),corner(r,0),corner(r,1),corner(l,1)
        b.face([a,c,d,e],("#92afa5","#8aaaa1","#83a59e","#799e99")[
               min(3,(l+174)//87)],"#718f88")
        for v in (0,1):
            x,y,h=corner(l,v)
            xx,yy,k=corner(r,v)
            if (v==1 and b.view=="Front") or (v==0 and b.view=="Back"):
                b.face([(x,y,h),(xx,yy,k),(xx,yy,k-5),(x,y,h-5)],TEAL,FRAME)
    for x in (-42,35):b.unit((x,-85,x+18,-71),height(x)+3)


def deck(b,side):
    edge=174*side
    outer=243*side
    l,r=sorted((edge,outer))
    rect=(l,-53,r,61)
    b.layer("DeckBoards"+str(side+1),rect,-1)
    b.box(rect,0,5,WOOD,TRIM)
    for y in range(-49,60,9):b.line([(l+1,y,5),(r-1,y,5)],"#967a63")
    b.steps((l+14,60,r-10,76),5,3)
    for index,(a,c) in enumerate([((edge,-53),(outer,-53)),((outer,-53),(outer,61)),
                                  ((outer,61),(outer-10*side,61))]):
        bounds=(min(a[0],c[0])-1,min(a[1],c[1])-1,max(a[0],c[0])+1,max(a[1],c[1])+1)
        b.layer("DeckRail%d_%d"%(side+1,index),bounds,solid=True)
        b.rail(a,c,8,15)
        for x,y in (a,c):b.box((x-2,y-2,x+2,y+2),0,19,CREAM,WOOD)
    x=outer-17*side
    r=(x-4,-28,x+4,-19)
    b.layer("ViewingScope"+str(side+1),r,solid=True)
    b.box(r,5,8,SAND,INK)
    b.line([(x,-24,8),(x,-24,30)],FRAME,3)
    b.line([(x-6*side,-22,28),(x+8*side,-26,34)],INK,5)
    b.line([(x-5*side,-22,30),(x+8*side,-26,36)],SAND,3)


def draw(b):
    b.ground((-176,-103,176,82))
    b.shadow((-174,-100,174,-14))
    exhibit(b)
    deck(b,-1)
    deck(b,1)


if __name__=="__main__":
    draw_views(__file__,"BayAquarium",draw)
