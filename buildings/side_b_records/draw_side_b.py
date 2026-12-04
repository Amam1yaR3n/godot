"""Side B Records, a College Drive meeting place with its original record sleeve sign."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building,Facade
from swing_door import swing_sheet

BLUE, DEEP, TAN="#8199a2","#596c73","#c7ab89"
INK, PLUM, CREAM="#59555b","#996d7a","#efdbb3"


def record_bin(f):
    f.rect(6,8,65,49,TAN,DEEP)
    f.rect(8,11,63,47,"#98948b",INK)
    for x in range(10,61,4):f.line(x,36,x,43,"#827a73")
    p=f.pen
    cx,cy=f.point(48,25)
    p.ellipse((cx-9,cy-9,cx+9,cy+9),INK,"#505457")
    p.arc((cx-7,cy-7,cx+7,cy+7),215,320,"#78737a")
    p.ellipse((cx-2,cy-2,cx+2,cy+2),CREAM)
    for i,(x,tone) in enumerate(((10,"#89a9b4"),(24,"#c58b77"),(38,"#94859c"))):
        f.rect(x,19,x+13,35,tone,INK)
        if i==0:
            f.rect(x+5,21,x+7,31,CREAM)
            f.line(x+4,29,x+8,29,PLUM,2)
            f.line(x+2,21,x+11,21,DEEP)
        elif i==1:
            f.poly([(x+2,29),(x+6,27),(x+11,32),(x+8,26),(x+5,24)],CREAM)
        else:
            f.poly([(x+1,21),(x+4,27),(x+7,24),(x+9,28),(x+12,21)],DEEP)
            f.line(x+4,30,x+6,32,CREAM)
    f.rect(9,12,55,19,"#ae8968","#7d6d5c")
    for x in (23,38):f.line(x,13,x,18,"#8f735a")
    f.line(10,18,54,18,TAN)
    f.rect(50,33,62,37,PLUM,INK)
    cx,cy=f.point(56,38)
    p.ellipse((cx-5,cy-2,cx+5,cy+1),INK)
    p.point((cx,cy),CREAM)
    f.line(53,43,62,43,TAN,2)
    f.line(61,38,62,42,TAN)
    f.line(9,38,14,44,"#c6c2ae")


def sign(f):
    cx,cy=f.point(70,69)
    p=f.pen
    p.ellipse((cx-39,cy-17,cx-7,cy+13),INK,"#615761")
    p.arc((cx-36,cy-14,cx-10,cy+10),188,288,"#88818a",2)
    p.ellipse((cx-28,cy-6,cx-18,cy+4),TAN)
    p.point((cx-23,cy-1),INK)
    p.rounded_rectangle((cx-17,cy-11,cx+40,cy+11),3,PLUM,"#785766")
    letters=((15,16,14,1,30),(14,4,4,4,14),(30,17,17,17,30),(31,16,30,16,31),(30,17,30,17,30))
    for i,rows in enumerate(letters):
        for j,row in enumerate(rows):
            for k in range(5):
                if row&(16>>k):
                    x,y=cx-14+i*10+(3 if i==4 else 0)+k,cy-5+2*j
                    p.line((x,y,x,y+1),"#f2dfba")
    p.line((cx-12,cy+7,cx+32,cy+7),"#c59499")


def leaf(s):
    s.panel(0,0,19,35,"#aa8173","#776a61")
    s.panel(2,2,17,22,"#a0aaa0","#776f67")
    s.line([(3,11),(9,4)],"#c6c8b2",2)
    for x in (3,8,13): s.panel(x,25,x+3,32,"#b28b78","#937363")
    s.line([(16,20),(16,25)],TAN,2)


def build():
    b=Building("Front")
    b.ground((-61,-48,61,53))
    b.shadow((-56,-43,56,36))
    body=(-56,-43,56,36)
    b.layer("RecordShop",body,solid=True)
    b.box(body,0,69,BLUE,BLUE)
    f=Facade(b,body)
    for h in range(6,70,8): f.line(1,h,111,h,DEEP)
    b.box((-58,-45,58,38),66,70,TAN,DEEP)
    b.roof(body,71)
    b.box((-56,-44,56,-40),71,77,TAN,"#a79d8c")
    record_bin(f)
    f.rect(69,0,95,50,TAN,INK)
    f.rect(72,2,92,47,"#555e55","#686e61")
    f.line(74,15,90,15,"#aa8f75",2)
    f.line(70,1,95,1,CREAM)
    f.rect(99,18,109,36,CREAM,INK)
    f.poly([(100,23),(103,26),(104,32),(106,32),(105,26),(107,24),(104,20)],PLUM)
    f.line(100,33,108,33,PLUM)
    f.poly([(67,49),(70,59),(94,59),(98,49)],"#7c9c97",DEEP)
    for x in (72,87):f.line(x,50,x+2,58,CREAM,2)
    sign(f)
    b.instance("SideBEntrance","res://buildings/side_b_records/entrance/SideBDoor.tscn",26,38)
    b.save(HERE,"SideBRecords","")
    swing_sheet((27,50),(2,10),leaf).save(HERE/"entrance/side_b_leaf.png")


if __name__=="__main__":
    build()
