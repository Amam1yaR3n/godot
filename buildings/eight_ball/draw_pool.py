"""Eight Ball billiard room, its hanging lamps and glazed cue rack."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from urban_pixel import lettering
from swing_door import swing_sheet

PORT, BRICK, HONEY = "#986766", "#b48373", "#dbbb81"
FELT, EDGE, LINEN = "#769687", "#655d57", "#f1ddbb"


def display(f):
    f.rect(6,9,71,51,PORT,EDGE)
    f.rect(9,12,68,47,"#929185",EDGE)
    f.line(22,44,52,44,HONEY)
    for x in (22,37,52):
        f.line(x,38,x,47,EDGE)
        f.poly([(x-5,34),(x-3,39),(x+2,39),(x+5,34)],"#dec18b",EDGE)
        f.line(x-3,34,x+3,34,"#f6dda9")
    f.poly([(12,16),(16,27),(60,27),(65,16)],FELT,EDGE)
    f.line(13,16,64,16,HONEY,2)
    f.poly([(27,23),(32,18),(23,18)],"#c5a578",EDGE)
    for x,y,c in ((27,21,HONEY),(26,19,PORT),(30,19,"#8c9dbe"),(50,21,LINEN)):
        f.line(x,y,x+1,y,c,2)
    f.line(12,38,18,44,"#c5c5ac")
    f.line(57,11,57,47,PORT,2)


def leaf(s):
    s.panel(0,0,20,35,PORT,EDGE)
    s.panel(2,3,18,21,"#8c9a96","#775d5b")
    s.line([(10,3),(10,21)],PORT)
    s.line([(2,12),(18,12)],PORT)
    s.line([(11,10),(16,5)],"#b9c5af")
    s.panel(3,25,17,32,"#a4776e","#7e5f5a")
    s.line([(17,21),(17,25)],HONEY,2)


def build():
    b=Building("Front")
    body=(-61,-46,61,38)
    b.ground((-64,-50,64,48))
    b.shadow(body)
    b.layer("BilliardRoom",body,solid=True)
    b.box(body,0,69,"#b7aea1",BRICK)
    f=Facade(b,body)
    for i,h in enumerate(range(4,70,7)):
        f.line(1,h,121,h,"#9d776b")
        for x in range(3+7*(i%2),121,16): f.line(x,h+1,x,h+6,"#9d776b")
    b.box((-62,-48,62,40),66,70,"#c6bdb0","#a89e94")
    for x in range(-51,60,16): b.line([(x,-45,71),(x,37,71)],"#aaa49a")
    f.rect(1,0,121,8,"#c4a078",EDGE)
    for x in range(8,120,8): f.line(x,1,x,7,"#af8e71")
    display(f)
    f.rect(75,0,101,50,PORT,EDGE)
    f.rect(78,1,98,47,"#5c5b54",EDGE)
    f.line(79,13,96,13,"#a59377",2)
    f.rect(105,9,118,48,"#a3896e",EDGE)
    f.rect(107,12,116,45,"#706a5f")
    for x in (108,111,114):
        f.line(x,14,x,41,HONEY)
        f.line(x,14,x,22,PORT)
    for x in (39,77): f.rect(x,62,x+3,75,EDGE)
    f.poly([(25,56),(31,51),(84,51),(91,57),(91,68),(85,75),(31,75),(25,68)],"#648671",EDGE)
    f.line(32,72,83,72,HONEY)
    cx,cy=f.point(39,63)
    f.pen.ellipse((cx-7,cy-7,cx+7,cy+7),"#545854",EDGE)
    f.pen.ellipse((cx-4,cy-4,cx+4,cy+4),LINEN)
    f.pen.line([(cx-1,cy-2),(cx+1,cy-2),(cx+1,cy+2),(cx-1,cy+2),(cx-1,cy-2)],EDGE)
    f.pen.point((cx,cy),EDGE)
    lettering(f,51,68,"POOL","#f5e4bd",2)
    b.instance("BilliardEntrance","res://buildings/eight_ball/entrance/BilliardDoor.tscn",27,40)
    b.save(HERE,"EightBall","")
    swing_sheet((27,50),(2,10),leaf).save(HERE/"entrance/billiard_leaf.png")


if __name__=="__main__":
    build()
