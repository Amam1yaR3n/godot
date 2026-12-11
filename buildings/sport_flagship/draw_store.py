from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade, VIEWS, LIGHT, CREAM, SAND, TRIM, INK, FRAME, GOLD, corners
from urban_pixel import shrub
import pacer

BODY=(-111,-78,111,61)
CLAY="#c68c6e"
CHARCOAL="#5e605f"


def mesh(f,l,r,b,t):
    f.rect(l,b,r,t,CLAY,"#896753")
    for y in range(b+3,t-2,5):
        for x in range(l+3,r-2,6):
            f.rect(x,y,x+1,y+2,"#946e57")
    for x in range(l+20,r-2,23): f.line(x,b+1,x,t-1,"#ad795d")


def mannequin(f,x,h,variant):
    coat=("#c48164","#c5ba9f")[variant]
    f.rect(x-9,h,x+10,h+3,SAND,TRIM)
    for dx in (-4,4):
        f.line(x+dx,h+4,x+dx//2,h+21,"#b7b1a0",3)
        f.line(x+dx-2,h+4,x+dx+2,h+4,LIGHT,2)
    f.poly([(x-6,h+19),(x+5,h+19),(x+4,h+26),(x-4,h+26)],CHARCOAL)
    f.poly([(x-4,h+25),(x+5,h+25),(x+5,h+36),(x+2,h+39),
            (x-3,h+39),(x-6,h+35)],coat,TRIM)
    f.line(x-5,h+36,x-9,h+29,coat,3)
    f.line(x-9,h+29,x-5,h+26,"#bfb6a2",2)
    f.line(x+5,h+35,x+8,h+26,coat,3)
    f.rect(x-3,h+39,x+3,h+46,"#d6ceba",TRIM)
    if not variant: f.line(x-4,h+46,x+5,h+46,CLAY,2)


def draw(b):
    b.ground((-119,-85,119,98))
    b.shadow(BODY)
    b.layer("Flagship",BODY,solid=True)
    b.box(BODY,0,121,CREAM,"#d6c8b4")
    f=Facade(b,BODY)
    if b.view=="Front":
        f.rect(11,4,142,117,CHARCOAL,INK)
        f.rect(14,7,139,114,"#a39a8b",FRAME)
        f.rect(15,7,138,13,SAND)
        for y in (22,31,73,82):
            f.line(20,y,52,y,"#887c69",2)
            for i in range(3):
                x=22+i*9
                f.rect(x,y+2,x+5,y+4,("#c29372","#89958a",SAND)[i])
        pacer.shoes(f)
        for i,x in enumerate((66,104)):mannequin(f,x,11,i)
        f.rect(58,79,92,104,CLAY,TRIM)
        for i in range(3):
            f.poly([(61+i*8,83),(67+i*8,83),(77+i*8,99),(72+i*8,99)],LIGHT)
        for x in (39,81,117): f.line(x,5,x,117,CHARCOAL,3)
        f.line(11,62,142,62,CHARCOAL,3)
        mesh(f,144,209,4,118)
        pacer.entry(f)
        pacer.wordmark(f)
        b.instance("PacerEntrance","res://buildings/sport_flagship/entrance/PacerDoor.tscn",65,63)
        for x in (2,212):
            f.rect(x,51,x+7,88,CLAY,TRIM)
            f.line(x+1,55,x+5,59,CREAM)
    elif b.view=="Side":
        f.window(8,70,12,104,3,"#8a9794")
        mesh(f,76,f.width-4,8,116)
        f.door(91,24,h=49)
    else:
        f.shutter(19,98,53)
        f.door(150,23,h=49,glass=False)
        for x in (21,85,150): f.window(x,x+45,76,102,3)
    b.box((-113,-80,113,63),116,122,SAND,CHARCOAL)
    b.roof(BODY,123)
    b.unit((-89,-60,-56,-34),124)
    b.box((14,-49,74,-14),124,130,LIGHT,TRIM)
    b.face([(x,y,130) for x,y in corners((17,-46,71,-17))],"#91a6a4",FRAME)
    for x in (35,54): b.line([(x,-45,130),(x,-18,130)],LIGHT,2)
    if b.view=="Front":
        b.layer("EntrySteps",(-105,60,105,89),-1)
        b.steps((-105,60,105,89),5,3)
    for i,x in enumerate((-108,95)):
        r=(x,64,x+12,78)
        b.layer("Planter"+str(i),r,solid=True)
        b.box(r,0,9,LIGHT,SAND)
        shrub(b,x+6,71,13,8)
    b.merge_disjoint_parts(("Planter0", "Planter1"))


if __name__=='__main__':
    pacer.draw_leaf()
    for v in VIEWS:
        b=Building(v)
        draw(b)
        b.save(HERE,'SportFlagship','')
