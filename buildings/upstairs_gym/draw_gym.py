from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from commercial_pixel import Facade, draw_views, corners, INK, TRIM, GOLD, LIGHT, CREAM, SAND, FRAME

from swing_door import swing_sheet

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
        f.rect(47,0,94,49,"#a69e84",FRAME)
        f.rect(49,1,92,47,"#505d56","#495a51")
        f.rect(54,14,85,21,"#95856d",FRAME)
        f.line(48,1,93,1,LIGHT)
        f.rect(27,51,112,67,"#52675d",FRAME)
        f.line(29,65,110,65,"#a7b297")
        for x in (32,35,47,50):
            f.line(x,55,x,62,"#e5c88d",2)
        f.line(36,59,47,59,"#e5c88d",2)
        letters=((31,16,30,16,16),(14,17,17,17,14),(30,17,30,20,18),(15,16,23,17,15),(31,16,30,16,31))
        for i,rows in enumerate(letters):
            for j,row in enumerate(rows):
                for k in range(5):
                    if row & (16>>k):
                        px,py=f.point(54+i*11+k*2,62)
                        f.pen.rectangle((px,py+j*2,px+1,py+j*2+1),"#f6e7c1")
        b.instance("ForgeEntrance","res://buildings/upstairs_gym/entrance/ForgeDoor.tscn",-30,50)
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
    def leaf(s):
        s.panel(0,0,20,36,"#728c78",FRAME)
        s.panel(2,2,18,25,"#93a69a","#566e61")
        s.line([(3,12),(10,4)],"#bfc4a8",2)
        s.line([(2,19),(18,19)],"#e1c698",2)
        s.panel(3,28,17,33,"#829282","#657b6c")
        s.line([(16,17),(16,23)],LIGHT)
    sheet=swing_sheet((50,50),(3,10),leaf)
    sheet.alpha_composite(swing_sheet((50,50),(45,10),leaf,True))
    sheet.save(Path(__file__).parent/"entrance/forge_leaf.png")
    draw_views(__file__,"UpstairsGym",draw)
