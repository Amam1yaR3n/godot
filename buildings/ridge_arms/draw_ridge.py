"""Ridge Road timber shop, folded metal roof and frosted timber door."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from swing_door import swing_sheet

BODY=(-61,-46,61,34)
PINE, DARK, WOOD="#758e7c","#54675e","#a8806a"
GRAIN, EDGE, CREAM="#92725e","#715b50","#e2c8a2"
LETTER, MAPLE="#684f47","#d8b382"


def ridge_roof(b):
    for side in (-1,1):
        x=side*65
        b.face([(0,-50,119),(x,-50,72),(x,39,72),(0,39,119)],
               PINE if side<0 else "#678270",DARK)
        for a in (14,32,50):
            z=119-a*47/65
            b.line([(side*a,-49,z),(side*a,39,z)],DARK)
            b.line([(side*a+1,-49,z),(side*a+1,39,z)],"#859b87")
    b.face([(-65,39,71),(0,39,118),(65,39,71)],WOOD,EDGE)
    for x in range(-54,57,9):
        b.line([(x,39,72),(x,39,116-abs(x)*47/65)],GRAIN)
    for side in (-1,1):
        b.line([(side*65,40,72),(0,40,120)],DARK,4)
        b.line([(side*62,40,74),(0,40,119)],"#8ea18a")


def insignia(f):
    cx,cy=f.point(61,81)
    p=f.pen
    shape=[(-31,-6),(-26,-11),(-12,-11),(0,-18),(12,-11),(26,-11),
           (31,-6),(31,11),(26,16),(-26,16),(-31,11)]
    p.polygon([(cx+x,cy+y) for x,y in shape],MAPLE,EDGE)
    p.line([(cx-10,cy-8),(cx-5,cy-12),(cx-1,cy-9),(cx+3,cy-14),(cx+10,cy-8)],"#ae754e",2)
    glyphs={"R":(30,17,30,20,18),"I":(14,4,4,4,14),"D":(30,17,17,17,30),
            "G":(14,16,23,17,14),"E":(31,16,30,16,31),"A":(14,17,31,17,17),
            "M":(17,27,21,17,17),"S":(15,16,14,1,30)}
    for line,dy in (("RIDGE",-6),("ARMS",5)):
        for i,ch in enumerate(line):
            for j,mask in enumerate(glyphs[ch]):
                for k in range(5):
                    if mask&(16>>k):
                        u,v=cx-(11*len(line)-1)//2+i*11+k*2,cy+dy+j*2
                        p.rectangle((u,v,u+1,v+1),LETTER)
    for dx in (-29,28):
        p.point((cx+dx,cy+3),EDGE)


def display(f):
    f.rect(8,8,71,55,CREAM,EDGE)
    f.rect(11,12,68,52,"#8c9589",DARK)
    f.rect(12,37,67,39,GRAIN,EDGE)
    f.rect(12,24,67,26,MAPLE,EDGE)
    for x in (30,49):
        f.line(x,40,x,52,CREAM,2)
    f.line(15,42,23,49,"#b5bead",2)
    x,y=f.point(28,31)
    p=f.pen
    p.arc((x-7,y-9,x+7,y+6),180,360,"#535e5a",2)
    for dx in (-7,3):
        p.rounded_rectangle((x+dx,y-1,x+dx+4,y+5),2,"#c49a65",EDGE)
    x,y=f.point(54,34)
    p.rectangle((x-8,y-8,x+8,y+6),CREAM,EDGE)
    for rad in (5,2):
        p.ellipse((x-rad,y-1-rad,x+rad,y-1+rad),outline="#bc8363",width=1)
    f.rect(25,13,54,22,"#797964",EDGE)
    f.line(25,19,54,19,EDGE)
    for x in (29,49):
        f.line(x,17,x,20,"#d6b995",2)
    f.line(37,16,42,16,EDGE,2)


def leaf(s):
    s.panel(0,0,21,37,CREAM,EDGE)
    s.panel(3,3,18,22,"#a8b1a3","#837d6d")
    for x in range(5,18,3):
        s.line([(x,4),(x,21)],"#bfc5b4")
    s.panel(3,25,18,34,"#d8bb93","#b39b7e")
    s.line([(4,33),(17,33)],"#e8d0aa")
    s.line([(18,21),(18,24)],"#927250",3)


def build():
    b=Building("Front")
    b.ground((-66,-51,66,54))
    b.shadow(BODY)
    b.layer("TimberShop",BODY,solid=True)
    b.box(BODY,0,72,WOOD,WOOD)
    f=Facade(b,BODY)
    for u in range(5,122,9):
        f.line(u,0,u,72,GRAIN)
    f.rect(0,1,122,6,"#bbab92",EDGE)
    display(f)
    f.rect(83,0,112,52,CREAM,EDGE)
    f.rect(86,2,109,49,"#626757",EDGE)
    f.line(88,14,108,14,"#9e8970",2)
    f.line(83,1,112,1,MAPLE)
    f.rect(75,27,80,40,"#f0d6ab",EDGE)
    f.line(75,39,80,39,EDGE,2)
    for u,d in ((4,1),(118,-1)):
        f.line(u,57,u+d*9,70,EDGE,3)
        f.line(u,54,u,70,GRAIN,3)
    ridge_roof(b)
    insignia(f)
    b.instance("RidgeEntrance","res://buildings/ridge_arms/entrance/RidgeDoor.tscn",37,36)
    b.save(HERE,"RidgeArms","")
    swing_sheet((28,53),(2,11),leaf).save(HERE/"entrance/ridge_leaf.png")


if __name__=="__main__":
    build()
