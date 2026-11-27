from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from commercial_pixel import Building, Facade, draw_views, LIGHT, CREAM, SAND, INK, TRIM, FRAME, GOLD

BODY = (-63, -44, 63, 40)
WOOD = "#a77a58"
DARK = "#72594a"


def awning(b):
    for i, x in enumerate(range(-62, 61, 9)):
        right = min(62, x + 9)
        cloth = ("#cea063", "#e4c38d")[i % 2]
        b.face([(x,40,68),(right,40,68),(right,60,60),(x,60,60)], cloth, WOOD)
        b.face([(x,60,60),(right,60,60),(right-1,60,56),(x+1,60,56)], cloth, WOOD)


def counter(b):
    f = Facade(b, BODY)
    f.rect(12,19,82,52,WOOD,DARK)
    f.rect(23,22,72,50,"#715f51",DARK)
    for x in (13,73):
        for z in range(23,50,5):
            f.line(x+1,z,x+7,z, "#c69970")
    f.line(27,39,66,39,WOOD,2)
    for x in (29,38,47):
        f.rect(x,40,x+4,45,CREAM)
        f.line(x+4,44,x+6,43,GOLD)
    f.rect(29,21,44,34,"#8c9286",INK)
    f.rect(33,23,40,29,DARK)
    f.rect(34,23,38,26,LIGHT)
    b.box((-43,40,12,53),19,23,"#c79b70",WOOD)


def stool(b, x):
    y = 64
    rect = (x-5, y-4, x+5, y+4)
    b.layer("Stool" + str(x+60), rect, solid=True)
    for dx in (-4,4):
        b.line([(x+dx,y+2,1),(x+dx*.7,y+2,14)], FRAME,2)
    b.line([(x-3,y+2,6),(x+3,y+2,6)],FRAME)
    cx,cy = b.project(x,y,15)
    b.pen.ellipse((cx-6,cy-3,cx+6,cy+3), GOLD, DARK)


def draw(b):
    b.ground((-69,-49,74,78))
    b.shadow(BODY)
    b.layer("CoffeeBar", BODY, solid=True)
    if b.view == "Back":
        awning(b)
    b.box(BODY,0,68,LIGHT,CREAM)
    f = Facade(b,BODY)
    f.rect(1,1,f.width-1,5,SAND)
    if b.view == "Front":
        counter(b)
        f.door(91,24,h=48)
        f.rect(93,4,112,21,"#879a82",FRAME)
    else:
        f.window(35,60,24,48,2)
        if b.view == "Back":
            f.door(9,22,h=47,glass=False)
            f.rect(87,34,102,48,SAND,TRIM)
            for z in (37,40,43):
                f.line(90,z,99,z,INK)
        else:
            f.line(13,28,13,44,FRAME,2)
            f.poly([(7,33),(13,27),(19,33),(17,29),(13,24),(9,28)],FRAME)
    # Standing-seam roof with a hipped end at either side.
    ridge = [(-53,-4,84),(53,-4,84)]
    front = [(-66,43,68),(66,43,68)]
    rear = [(-66,-47,68),(66,-47,68)]
    faces = [(rear, "#ae7566"), (front, "#c28672")]
    for i in (0, 1):
        b.face([front[i], rear[i], ridge[i]], "#b77d69", DARK)
    for edge,tone in (reversed(faces) if b.view=="Back" else faces):
        b.face([*edge,ridge[1],ridge[0]],tone,DARK)
        for x in range(-52,59,14):
            b.line([(x,edge[0][1],68),(x*.81,-4,84)],"#a87563")
    for i in (0,1):
        if b.view == "Side" and i == 1:
            b.face([front[i],rear[i],ridge[i]],"#af7967",DARK)
    b.box((-45,-19,-36,-9),78,92,CREAM,WOOD)
    b.box((-46,-20,-35,-8),91,94,INK,TRIM)
    if b.view != "Back":
        awning(b)
    # The cup blade projects from the east corner of the shop.
    b.line([(61,35,55),(74,35,55)],DARK,2)
    b.line([(71,35,55),(71,35,51)],DARK)
    if b.view != "Side":
        b.face([(65,35,51),(76,35,51),(76,35,37),(65,35,37)],WOOD,DARK)
        cx,cy=b.project(71,35,45)
        b.pen.rectangle((cx-3,cy-1,cx+1,cy+1),LIGHT)
        b.pen.point((cx+2,cy-1),LIGHT)
    for x in (-36,-15,6):
        stool(b,x)


if __name__ == "__main__":
    draw_views(__file__, "WalkupCoffee", draw)
