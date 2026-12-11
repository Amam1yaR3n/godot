from pathlib import Path
from math import cos, radians, sin
from PIL import Image, ImageDraw
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from commercial_pixel import Building, Facade, draw_views, LIGHT, CREAM, SAND, INK, TRIM, FRAME, GOLD

from urban_pixel import lettering
from commercial_pixel import ORIGIN
from surface_wear import coffee_wall, worn_step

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


def service_hatch(f):
    # Compact street version of the copper urn and cup dispenser in the bar.
    f.rect(63,16,119,53,WOOD,DARK)
    f.rect(66,19,116,50,"#66736a",DARK)
    f.rect(67,20,115,25,"#b39472")
    f.rect(70,24,84,28,"#537062",DARK)
    f.rect(72,28,82,43,"#b98660",DARK)
    f.line(74,31,74,41,"#e5b786",2)
    f.rect(72,35,82,37,"#d9b57c")
    f.poly([(71,43),(74,47),(80,47),(84,43)],"#c6956a",DARK)
    f.line(76,48,78,48,DARK,2)
    f.line(78,31,84,31,GOLD,2)
    f.line(83,31,83,29,DARK)
    for x,z in ((92,35),(102,31)):
        f.poly([(x-1,z),(x+7,z),(x+5,24),(x+1,24)],"#e6c99b",DARK)
        for h in range(27,z+1,4):
            f.line(x+1,h,x+5,h,LIGHT)
    f.rect(64,17,118,21,"#c69c75",DARK)
    f.line(65,21,117,21,LIGHT)


def stool(b, x):
    y = 64
    rect = (x-5, y-4, x+5, y+4)
    b.layer("Stool" + str(x+60), rect, solid=True)
    for dx in (-4,4):
        b.line([(x+dx,y+2,1),(x+dx*.7,y+2,14)], FRAME,2)
    b.line([(x-3,y+2,6),(x+3,y+2,6)],FRAME)
    cx,cy = b.project(x,y,15)
    b.pen.ellipse((cx-6,cy-3,cx+6,cy+3), GOLD, DARK)


def copper_sign(b, f):
    # Curved copper cap, ivory-fired letters and a shaded cup over a shallow saucer.
    cx,cy=f.point(f.width/2,87)
    for dx in (-34,30):
        b.pen.rectangle((cx+dx,cy+7,cx+dx+3,cy+18),"#977855",DARK)
    shape=[(-55,-5),(-52,-10),(-40,-10),(-36,-13),(38,-13),(42,-10),
           (52,-10),(55,-5),(55,5),(50,9),(-50,9),(-55,5)]
    b.pen.polygon([(cx+dx,cy+dy) for dx,dy in shape],"#b88663","#795d47")
    b.pen.polygon([(cx+round(dx*.95),cy+round(dy*.73)) for dx,dy in shape],"#5c705d","#786c51")
    b.pen.arc((cx-41,cy-5,cx-35,cy+2),255,115,fill="#f4d6a4",width=2)
    b.pen.polygon([(cx-49,cy-5),(cx-40,cy-5),(cx-41,cy+2),(cx-46,cy+3),(cx-48,cy+1)],
                  "#f4d6a4","#aa8964")
    b.pen.line((cx-50,cy+4,cx-38,cy+4),"#ddbc8e")
    lettering(f,f.width/2-32,94,"COPPER CUP","#f7e3b7",scale=2)


def threshold(f, left):
    f.rect(left,0,left+25,50,WOOD,DARK)
    f.rect(left+2,2,left+23,47,"#4b584c","#5e6050")
    f.rect(left+3,14,left+22,17,"#a08a67")
    f.rect(left+5,18,left+9,23,"#cbb794")
    f.line(left+1,1,left+24,1,LIGHT)


def green_leaf():
    atlas=Image.new("RGBA",(28*7,50))
    for frame in range(7):
        image=Image.new("RGBA",(28,50))
        pen=ImageDraw.Draw(image)
        theta=radians(frame*13)
        def pt(x,y):
            return 2+round(x*cos(theta)),10+y-round(.40*x*sin(theta))
        def panel(l,t,r,b,fill,edge):
            pen.polygon([pt(l,t),pt(r,t),pt(r,b),pt(l,b)],fill,edge)
        panel(0,0,21,36,"#8b9c80","#526b58")
        for x in (3,11):
            for y in (3,11):
                panel(x,y,x+6,y+6,"#769087","#586e62")
        pen.line([pt(4,8),pt(7,4)],"#abc4af")
        for x in (3,10,16):
            pen.line([pt(x,22),pt(x,33)],"#6b856e")
        panel(16,19,19,22,"#e9bf77","#947b53")
        atlas.paste(image,(28*frame,0))
    atlas.save(HERE/"entrance"/"green_leaf.png")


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
        threshold(f,91)
    else:
        f.window(35,60,24,48,2)
        if b.view == "Back":
            threshold(f,9)
            service_hatch(f)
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
    if b.view in ("Front","Back"):
        copper_sign(b,f)
        mount=(40,42) if b.view=="Front" else (42,-46)
        door = "CafeDoor" if b.view == "Front" else "CafeServiceDoor"
        b.instance("Entrance",f"res://buildings/walkup_coffee/entrance/{door}.tscn",*mount)
    if b.view == "Front":
        coffee_wall(b.layers[-1][1], ORIGIN)
        worn_step(b.layers[0][1], ORIGIN, 32, 28)
    if b.view == "Back":
        # The rear window keeps its left pane. A plywood offcut fills the right sash.
        f.rect(48,25,58,47,"#b79774","#907e64")
        f.line(49,42,55,42,"#c5aa85")
        f.line(53,31,57,31,"#aa8e6f")
        for xx,zz in ((49,26),(57,26),(49,45),(57,45)):
            f.line(xx,zz,xx+1,zz,"#796f5e")
    for x in (-36,-15,6):
        stool(b,x)
    b.merge_disjoint_parts(("Stool24", "Stool45", "Stool66"))


if __name__ == "__main__":
    green_leaf()
    draw_views(__file__, "WalkupCoffee", draw)
