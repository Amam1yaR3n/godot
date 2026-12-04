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


def wordmark(pen, x, y):
    letters = {
        "S": (15,16,16,14,1,1,30), "U": (17,17,17,17,17,17,14),
        "N": (17,25,25,21,19,19,17), "M": (17,27,27,21,17,17,17),
        "A": (14,17,17,31,17,17,17), "R": (30,17,17,30,20,18,17),
        "T": (31,4,4,4,4,4,4),
    }
    for char in "SUNMART":
        for row, bits in enumerate(letters[char]):
            for col in range(5):
                if bits & (16 >> col):
                    left, top = x + 2*col, y + 2*row
                    pen.rectangle((left,top,left+1,top+1),"#613e36")
        x += 12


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
        door_x, door_mount = 77, (0,50)
    elif b.view=="Back":
        door_x, door_mount = 28, (49,-53)
        f.window(56,106,32,52,3)
        for x in (116,130):
            f.rect(x,8,x+11,31,SAND,TRIM)
            for h in range(12,29,3): f.line(x+2,h,x+9,h,INK)
    else:
        display(b,(77,-47),(77,19))
        door_x, door_mount = 78, (79,-30)
    f.rect(door_x-12,0,door_x+12,51,"#c0b197",INK)
    f.rect(door_x-10,2,door_x+10,48,"#434f4a",FRAME)
    f.rect(door_x-9,16,door_x+8,27,"#697664","#556151")
    for x,tone in ((-7,GOLD),(-2,CORAL),(4,"#99aca2")):
        f.rect(door_x+x,18,door_x+x+3,23,tone)
    f.line(door_x-10,16,door_x+9,16,"#baa88b")
    f.line(door_x-11,1,door_x+11,1,LIGHT)
    slab(b,PLAN,56,61,LIGHT,LIGHT)
    slab(b,PLAN,61,71,CORAL,CORAL,DEEP)
    inset=[(round(x*.94),round(y*.92)) for x,y in PLAN]
    b.face([(*p,71) for p in inset],"#b8ada1",TRIM)
    b.unit((-61,-39,-34,-16),72)
    b.unit((37,-34,57,-18),72)
    # Raised enamel box on two roof brackets. The printed face faces the camera.
    mount = (0,31)
    sx, sy = b.project(*mount,87)
    for dx in (-26,25):
        b.pen.rectangle((sx+dx,sy+7,sx+dx+3,sy+14), "#857e6a", INK)
    plate = [(-54,-8),(-50,-13),(50,-13),(54,-8),(54,6),(50,11),(-50,11),(-54,6)]
    b.pen.polygon([(sx+x,sy+y) for x,y in plate], "#944e42", "#603e38")
    b.pen.rounded_rectangle((sx-52,sy-11,sx+52,sy+8),radius=3,fill="#f8e3b8",outline="#bb775e")
    b.pen.rounded_rectangle((sx-50,sy-8,sx-35,sy+5),radius=2,fill="#ad594b")
    b.pen.line([(sx-48,sy-5),(sx-46,sy-5),(sx-44,sy),(sx-39,sy),(sx-37,sy-4),(sx-45,sy-4)],fill="#fff0cc")
    for dx in (-44,-39):
        b.pen.point((sx+dx,sy+2),"#fff0cc")
    wordmark(b.pen,sx-31,sy-8)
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
    b.instance("Entrance","res://buildings/corner_mart/entrance/ShopEntrance.tscn",*door_mount)


if __name__=="__main__":
    for view in VIEWS:
        b=Building(view)
        draw(b)
        b.save(HERE,"CornerMart","")
