from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from commercial_pixel import Facade, draw_views, corners, INK, TRIM, GOLD, LIGHT, CREAM, SAND, FRAME

HALL = (-100,-66,42,48)
TOWER = (42,-66,75,48)
STAIR = (75,-60,101,80)
MOSS = "#71887d"
BRICK = "#ba8b78"


def parapet(b, r, z):
    l,t,right,s = r
    b.box((l-2,t-2,right+2,s+2),z-4,z+1,"#a9b4a0",MOSS)
    b.face([(*p,z+1) for p in corners((l+2,t+2,right-2,s-2))], "#899e8e", FRAME)


def hall(b):
    b.layer("TrainingHall",HALL,solid=True)
    b.box(HALL,0,130,LIGHT,CREAM)
    f=Facade(b,HALL)
    f.window(6,f.width-6,73,120,4,"#91a297")
    for x in range(12,f.width-27,32):
        f.line(x,79,x+22,79,FRAME,3)
        f.line(x+14,80,x+20,98,FRAME,2)
        f.line(x+15,98,x+24,98,FRAME,3)
        f.line(x+4,114,x+15,114,LIGHT)
    if b.view=="Front":
        for x in (7,101):
            f.window(x,x+32,7,47,1)
            for dx in (4,13,22):
                f.rect(x+dx,12,x+dx+4,20,FRAME,INK)
            f.line(x+3,13,x+28,13,FRAME,2)
        f.door(48,23,h=48)
        f.door(71,22,h=48)
        f.rect(42,50,99,62,MOSS,FRAME)
        f.line(61,56,80,56,LIGHT,2)
        for x in (60,64,77,81):
            f.line(x,52,x,60,LIGHT,2)
    else:
        for x in range(8,f.width-26,37):
            f.window(x,x+26,24,47,2)
    f.rect(0,64,f.width,68,LIGHT,TRIM)
    parapet(b,HALL,130)
    b.unit((-86,-48,-58,-22),132)


def tower(b):
    b.layer("BrickStairwell",TOWER,solid=True)
    b.box(TOWER,0,143,CREAM,BRICK)
    f=Facade(b,TOWER)
    for row,z in enumerate(range(8,142,10)):
        f.line(1,z,f.width-1,z,"#ae806e")
        for x in range(5+row%2*9,f.width-1,21):
            f.line(x,z-7,x,z,"#ad8071")
    if b.view=="Side":
        f.door(72,23,b=65,h=48)
        f.window(8,39,80,128,2)
    else:
        f.window(6,27,66,126,1)
        for z in (71,98):
            f.line(9,z,24,z+15,SAND,3)
        f.door(6,21,h=47,glass=False)
    parapet(b,TOWER,143)


def stairs(b):
    sort = (75,-160,101,-151) if b.view=="Front" else STAIR
    b.layer("EastStair",sort)
    b.box((75,-60,101,0),60,65,LIGHT,SAND)
    for y in (-57,-3):
        b.box((96,y,100,y+3),0,61,CREAM,TRIM)
    for i in range(14):
        near=80-round(80*i/14)
        far=80-round(80*(i+1)/14)
        h=65*(i+1)/14
        b.box((75,far,101,near),h-5,h,LIGHT,SAND)
    b.rail((101,-60),(101,0),65)
    for x in (76,101):
        b.line([(x,0,76),(x,80,11)],FRAME,2)
        for i in range(5):
            b.line([(x,20*i,65-65*i/4),(x,20*i,76-65*i/4)],FRAME)
    if b.view == "Front":
        b.solids.extend([("EastRail",(99,-150,102,80)),("WestRail",(73,-150,76,80)),
                         ("LandingBack",(76,-151,99,-146))])
    else:
        b.solids.append(("Stair",STAIR))


def draw(b):
    b.ground((-105,-74,106,86))
    b.shadow(HALL,TOWER)
    if b.view=="Back":
        stairs(b)
    hall(b)
    tower(b)
    if b.view!="Back":
        stairs(b)


if __name__=="__main__":
    draw_views(__file__,"UpstairsGym",draw)
