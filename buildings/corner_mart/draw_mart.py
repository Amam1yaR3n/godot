from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade, LIGHT, CREAM, SAND, INK, TRIM, GOLD, FRAME, VIEWS
from urban_pixel import slab, visible_walls, shrub

PLAN=[(-77,-51),(77,-51),(77,24),(16,48),(-16,48),(-77,24)]
BASE=(-77,-51,77,48)
CORAL="#ca806f"
DEEP="#985e52"
GLASS="#769594"


def display(b,a,c):
    def p(u,z):
        return a[0]+(c[0]-a[0])*u,a[1]+(c[1]-a[1])*u,z
    def panel(l,r,lo,hi,color,edge=None):
        b.face([p(l,lo),p(r,lo),p(r,hi),p(l,hi)],color,edge)
    panel(.05,.95,9,53,GLASS,FRAME)
    for j in range(2):
        h=12+j*14
        panel(.09,.92,h,h+2,TRIM)
        for i in range(7):
            start=.10+i*.115
            color=(GOLD,"#a6b18c","#b88676","#c5a583")[(i+j)%4]
            panel(start,start+.079,h+3,h+8+i%3,color)
    panel(.48,.52,9,53,FRAME)
    b.line([p(.12,40),p(.24,50)],"#b3c5b4",2)
    b.line([p(.74,39),p(.84,48)],"#adbeaf")


def draw(b):
    b.ground((-85,-57,85,76))
    b.shadow(BASE)
    b.layer("Shop",BASE)
    b.solid_plans.append(("Shop",PLAN))
    slab(b,PLAN,0,64,CREAM,CREAM)
    f=Facade(b,BASE)
    if b.view=="Front":
        for a,c in visible_walls(b,PLAN):
            if a[1]!=c[1]: display(b,a,c)
        f.door(65,24,h=49)
        f.rect(69,30,84,35,LIGHT,TRIM)
    elif b.view=="Back":
        f.door(17,22,h=47,glass=False)
        f.window(56,106,32,52,3)
        for x in (116,130):
            f.rect(x,8,x+11,31,SAND,TRIM)
            for h in range(12,29,3): f.line(x+2,h,x+9,h,INK)
    else:
        display(b,(77,-47),(77,19))
    slab(b,PLAN,56,61,LIGHT,LIGHT)
    slab(b,PLAN,61,71,CORAL,CORAL,DEEP)
    inset=[(round(x*.94),round(y*.92)) for x,y in PLAN]
    b.face([(*p,71) for p in inset],"#b8ada1",TRIM)
    b.unit((-61,-39,-34,-16),72)
    b.unit((37,-34,57,-18),72)
    if b.view=="Front":
        f.poly([(58,59),(96,59),(96,69),(89,76),(65,76),(58,69)],LIGHT,DEEP)
        f.poly([(69,70),(85,70),(82,64),(72,64)],CORAL)
        f.line(67,72,71,72,DEEP,2)
        for x in (73,80):f.rect(x,60,x+2,62,DEEP)
    cooler=(38,42,68,58)
    b.layer("IceChest",cooler,solid=True)
    b.box(cooler,0,17,CREAM,CREAM)
    for x in (41,53): b.box((x,44,x+11,56),17,18,"#90b0b3",FRAME)
    wall=Facade(b,cooler)
    wall.rect(1,2,wall.width-1,5,CORAL)
    r=(-65,36,-51,49)
    b.layer("Planter",r,solid=True)
    b.box(r,0,10,LIGHT,SAND)
    shrub(b,-58,43,16,9)


if __name__=="__main__":
    for view in VIEWS:
        b=Building(view)
        draw(b)
        b.save(HERE,"CornerMart","")
