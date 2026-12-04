"""Three short greens around a lagoon clubhouse, plotted in island coordinates."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building,Facade,corners
from urban_pixel import lettering,shrub
from swing_door import swing_sheet

TURF,DARK,STONE="#90a66e","#60765e","#d6c39c"
CREAM,ROSE,TEAL="#efddbc","#cc9386","#799e90"


def green(b,polygon):
    pts=[b.project(x,y,1) for x,y in polygon]
    b.pen.polygon(pts,TURF)
    ring=pts+[pts[0]]
    b.pen.line(ring,"#8d856f",5)
    b.pen.line(ring,STONE,3)


def course(b):
    lot=(-99,-87,99,89)
    b.layer("Course",lot,-2)
    b.box(lot,0,1,"#b2bb8b","#a1ad82")
    green(b,[(1,-68),(9,-76),(73,-76),(88,-65),(90,-49),(80,-39),(52,-37),(45,-24),(34,-19),(9,-20),(0,-29),(-3,-46)])
    green(b,[(-40,11),(-29,2),(75,2),(87,11),(89,22),(80,34),(-8,34),(-18,41),(-34,39),(-44,29)])
    green(b,[(49,44),(78,73),(77,77),(12,77),(14,70),(39,45)])
    for x,y in ((-66,68),(-67,49),(-64,30),(-66,12),(-48,63),(-30,62),(-12,62),(-2,45),(2,-3)):
        b.face([(x-7,y-5,1),(x+5,y-6,1),(x+8,y,1),(x+5,y+6,1),(x-6,y+5,1)],"#d5c9b2","#b1aa93")
    b.face([(16,-7,1),(25,-5,1),(30,4,1),(29,33,1),(35,42,1),(25,45,1),(19,36,1),(19,6,1)],"#8bafb2","#73979a")
    for x,y in ((91,-78),(91,-10),(-86,62),(89,57)):
        shrub(b,x,y,1,5)


def bridge(b):
    b.layer("ArchBridge",(13,6,34,30))
    for x,z in ((12,2),(16,4),(20,6),(24,7),(28,6),(32,4)):
        b.box((x,8,x+4,28),1,z+2,"#c2a17e","#9b826a")
    for y in (8,28):
        b.line([(12,y,10),(21,y,15),(26,y,15),(36,y,10)],"#8f735e",2)
        for x in (12,36):b.box((x-1,y-1,x+1,y+1),2,12,STONE,"#a08068")


def flag(b,n,x,y,color):
    b.layer("Flag"+str(n),(x-2,y-2,x+3,y+2))
    cx,cy=b.project(x,y,2)
    b.pen.ellipse((cx-3,cy-1,cx+3,cy+1),DARK)
    b.line([(x,y,2),(x,y,23)],"#786957",2)
    b.face([(x+1,y,23),(x+13,y,18),(x+1,y,13)],color,"#746f60")


def leaf(s):
    s.panel(0,0,19,33,CREAM,"#887f6d")
    s.panel(3,3,16,17,"#9cb5aa","#7f9084")
    s.line([(9,3),(9,17)],CREAM)
    s.line([(3,10),(16,10)],CREAM)
    s.panel(3,22,16,29,"#d7c6a8","#b7aa90")
    s.line([(15,19),(17,19)],"#ac915f",2)


def build():
    b=Building("Front")
    course(b)
    hut=(-94,-82,-16,-12)
    b.shadow(hut)
    b.layer("TicketHut",hut,solid=True)
    b.box(hut,0,54,CREAM,TEAL)
    f=Facade(b,hut)
    for x in range(4,77,7):f.line(x,1,x,52,"#6b9183")
    b.box((-96,-84,-14,-10),52,57,CREAM,"#c9baa0")
    for x in range(-88,-17,13):b.line([(x,-82,58),(x,-13,58)],"#d9c8aa")
    f.rect(10,0,35,46,CREAM,"#8a8975")
    f.rect(12,1,33,43,"#53655a")
    f.line(13,13,32,13,"#aa9b7e",2)
    f.rect(39,13,72,43,CREAM,"#8d8873")
    f.rect(42,16,69,40,"#7d9181")
    for x,y,c in ((49,25,ROSE),(52,26,CREAM),(55,24,"#9fb2ba"),(57,27,"#dab779")):
        cx,cy=f.point(x,y);f.pen.ellipse((cx-2,cy-2,cx+2,cy+2),c)
    f.poly([(44,22),(60,22),(58,16),(47,16)],"#c2a177","#8e7962")
    f.rect(37,11,73,15,"#c4a27e","#8d7762")
    f.rect(10,47,68,68,CREAM,"#9e9277")
    lettering(f,34,63,"PUTT","#a76762",2)
    f.poly([(11,53),(17,61),(23,63),(23,68),(20,70),(23,74),(28,74),(33,71),(27,71),(26,66),(28,64),(27,60),(20,55)],ROSE,"#977b71")
    f.line(21,55,21,50,"#987869")
    f.line(20,50,24,50,"#987869")
    b.instance("TicketEntrance","res://buildings/heron_putt/entrance/TicketDoor.tscn",-71,-10)
    bridge(b)
    for n,(x,y,c) in enumerate(((70,-53,ROSE),(-26,20,"#81a1bc"),(47,61,"#d6b274")),1):flag(b,n,x,y,c)
    b.save(HERE,"HeronPutt","")
    swing_sheet((26,50),(2,12),leaf).save(HERE/"entrance/ticket_leaf.png")


if __name__=="__main__":
    build()
