"""Pixel Pier and three individually built window cabinets."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building,Facade
from urban_pixel import lettering
from swing_door import swing_sheet

INDIGO,PLUM,AQUA="#606579","#a18699","#86aaa6"
CREAM,CORAL,GOLD="#f0dcbd","#d8907c","#dfbc83"


def cabinets(f):
    f.rect(37,6,120,51,PLUM,INDIGO)
    f.rect(40,9,117,48,"#777885",INDIGO)
    f.poly([(43,10),(43,23),(46,26),(45,41),(62,41),(63,26),(66,23),(66,10)],CORAL,INDIGO)
    f.rect(47,26,61,37,"#90b7b4",INDIGO)
    f.poly([(48,27),(53,33),(55,33),(60,27)],INDIGO)
    f.line(54,28,54,30,CREAM)
    cx,cy=f.point(54,23)
    f.pen.ellipse((cx-4,cy-3,cx+4,cy+3),INDIGO)
    f.pen.ellipse((cx-2,cy-1,cx+2,cy+1),PLUM)
    f.rect(67,9,89,44,GOLD,INDIGO)
    f.rect(69,37,87,42,PLUM,INDIGO)
    f.rect(70,22,86,35,INDIGO)
    f.poly([(74,26),(77,29),(78,32),(80,29),(82,27),(79,28),(78,25)],"#f3d7a3")
    f.line(72,17,72,22,CORAL,2)
    f.line(82,18,85,18,CREAM,2)
    f.rect(79,10,83,14,PLUM,INDIGO)
    f.poly([(92,10),(91,23),(94,31),(94,42),(112,42),(112,30),(116,21),(115,10)],"#8393a5",INDIGO)
    f.rect(96,33,110,40,CORAL,INDIGO)
    f.line(97,35,109,35,CREAM)
    for x,y,c in ((96,24,GOLD),(101,27,CORAL),(106,23,GOLD),(110,25,AQUA)):
        f.rect(x,y,x+2,y+2,c)
    f.line(94,18,99,15,CORAL,2)
    f.line(107,15,112,18,CORAL,2)
    for x in (40,66,90,117):f.line(x,7,x,48,INDIGO)
    f.rect(36,2,121,7,"#cd9b88",INDIGO)
    for x in range(40,119,9): f.line(x,3,x,6,CORAL)


def leaf(s):
    s.panel(0,0,19,35,"#7788a1",INDIGO)
    s.panel(2,3,17,29,"#8c9eaa",INDIGO)
    s.line([(4,15),(12,5)],"#b8c1b5",2)
    s.line([(3,18),(17,18)],CORAL,2)
    s.line([(15,18),(15,25)],CREAM,2)


def build():
    b=Building("Front")
    body=(-64,-47,64,37)
    b.ground((-67,-51,67,46));b.shadow(body)
    b.layer("GameHall",body,solid=True)
    b.box(body,0,66,"#a9acb4",AQUA)
    f=Facade(b,body)
    for x in range(2,128,10):f.line(x,1,x,66,"#789899")
    for h in range(4,66,9):f.line(1,h,127,h,"#a4b9ae")
    b.box((-66,-49,66,39),63,68,PLUM,"#aa8e9f")
    b.box((-42,-36,-23,-19),68,76,"#b6b5ae","#90929b")
    b.box((21,-31,43,-14),68,71,"#9fb3b6",INDIGO)
    f.rect(6,0,32,50,INDIGO,PLUM);f.rect(9,2,29,46,"#565b69")
    f.line(10,15,28,15,"#b49988",2)
    cabinets(f)
    f.poly([(3,48),(8,57),(122,57),(126,48)],"#82a8a6",INDIGO)
    for x in range(9,116,15):f.line(x,49,x+3,56,"#aec3b8",3)
    f.poly([(21,55),(21,69),(31,69),(31,76),(43,76),(43,83),(83,83),(83,76),(96,76),(96,69),(107,69),(107,55)],INDIGO,PLUM)
    f.line(24,57,104,57,PLUM)
    lettering(f,41,71,"ARCADE","#eaa28d",2)
    f.poly([(28,64),(31,67),(32,72),(34,67),(38,64),(34,63),(32,59),(31,62)],"#f4dfb0")
    b.instance("ArcadeEntrance","res://buildings/pixel_pier/entrance/ArcadeDoor.tscn",-45,39)
    b.save(HERE,"PixelPier","")
    swing_sheet((26,50),(2,10),leaf).save(HERE/"entrance/arcade_leaf.png")


if __name__=="__main__":
    build()
