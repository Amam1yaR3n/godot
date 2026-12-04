"""Headland's sports club reception and trophy window."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from commercial_pixel import Building, Facade
from urban_pixel import lettering, roof_shell
from swing_door import swing_sheet

MOSS, EDGE, LIGHT = "#84906d", "#545f51", "#efddbb"
BRICK, CLAY, CEDAR = "#ad7965", "#c59173", "#976c60"


def trophy_window(f):
    f.window(5,73,8,49,1,"#868f88")
    f.line(9,43,68,43,EDGE)
    for x,c in ((9,"#8199a2"),(23,"#d1ad78"),(37,"#b58370")):
        f.poly([(x,42),(x+11,42),(x+5,31)],c,EDGE)
        f.line(x+4,39,x+7,39,LIGHT)
    for x,h,metal in ((15,26,"#d3ad70"),(32,23,"#bfc2b2")):
        f.poly([(x-4,h),(x+4,h),(x+3,h-7),(x,h-10),(x-3,h-7)],metal,EDGE)
        for side in (-1,1):
            f.line(x+4*side,h-1,x+6*side,h-1,metal)
            f.line(x+6*side,h-2,x+3*side,h-6,metal)
        f.line(x,h-8,x,h-12,metal)
        f.rect(x-4,12,x+4,14,metal,EDGE)
    f.line(54,15,54,42,EDGE)
    cx,cy=f.point(62,30)
    f.pen.arc((cx-5,cy-9,cx+5,cy+3),177,358,EDGE,2)
    for x in (56,65): f.rect(x,23,x+3,30,CLAY,EDGE)


def leaf(s):
    s.panel(0,0,20,35,CEDAR,"#65574e")
    s.panel(11,3,17,24,"#92a4a5","#65574e")
    s.line([(12,14),(16,9)],"#c2c7b3")
    s.panel(3,26,17,32,"#a67866","#805e53")
    s.line([(3,18),(3,22),(6,22)],"#e4c88e",2)


def build():
    b=Building("Front")
    body=(-67,-48,67,38)
    b.ground((-71,-54,71,48))
    b.shadow(body)
    b.layer("Clubhouse",body,solid=True)
    b.box(body,0,61,LIGHT,"#d8c1a1")
    f=Facade(b,body)
    for h in range(19,60,7): f.line(1,h,133,h,"#bfab91")
    f.rect(0,0,134,16,BRICK,"#836d5b")
    for x in range(6,132,13): f.line(x,1,x,7,CLAY)
    for x in range(1,132,13): f.line(x,9,x,14,CLAY)
    f.line(1,8,133,8,"#956e5c")
    roof_shell(b,(-69,-51,69,39),60,[(0,1),(.42,17),(1,0)],[MOSS,"#919c79"],along_x=True,seam_step=14)
    f.poly([(69,59),(102,85),(134,59)],LIGHT,EDGE)
    f.line(68,59,102,86,MOSS,3)
    f.line(102,86,134,59,MOSS,3)
    trophy_window(f)
    f.rect(82,0,111,50,"#ceb699",EDGE)
    f.rect(85,1,108,47,"#555b51","#665b50")
    f.line(87,17,106,17,"#a59373",2)
    f.line(82,1,111,1,LIGHT)
    f.rect(57,50,115,70,"#5f7462",EDGE)
    lettering(f,68,66,"RANGE","#f3dfb1",2)
    cx,cy=f.point(54,63)
    for r,c in ((13,EDGE),(11,"#e5ce9e"),(8,"#79876a"),(6,"#e5ce9e")):
        f.pen.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c)
    f.poly([(50,63),(53,64),(54,69),(57,65),(59,66),(57,60),(52,58)],"#ba8562")
    b.instance("ClubEntrance","res://buildings/headland_range/entrance/ClubDoor.tscn",29,40)
    b.save(HERE,"HeadlandRange","")
    swing_sheet((27,50),(2,10),leaf).save(HERE/"entrance/club_leaf.png")


if __name__=="__main__":
    build()
