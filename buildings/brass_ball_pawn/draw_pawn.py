"""Brass Ball Pawn: enamel nameboard, brass trade sign, instrument and camera display."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building,Facade
from swing_door import swing_sheet
from urban_pixel import lettering

BODY=(-57,-46,57,35)
BRICK, MORTAR, SILL="#d2b490","#b79d80","#e0ceb0"
OLIVE, EDGE, GLASS="#818773","#606658","#85938b"
BRASS, CREAM, CLARET="#c49e65","#f1dbb6","#905c5a"


def wares(f):
    f.rect(6,5,67,50,OLIVE,EDGE)
    f.rect(9,11,64,47,"#93958a",EDGE)
    f.rect(9,6,64,10,"#b19b79",EDGE)
    p=f.pen
    x,y=f.point(24,23)
    # Two lobes at the waist leave the guitar recognisable in a narrow window.
    p.polygon([(x-3,y-4),(x-5,y-4),(x-7,y-2),(x-6,y+1),(x-8,y+4),(x-8,y+7),
               (x-5,y+9),(x+1,y+9),(x+5,y+6),(x+5,y+3),(x+2,y),
               (x+4,y-3),(x+3,y-5),(x+1,y-5)],"#bd926b","#856f56")
    p.line((x-1,y-2,x+3,y-18),"#816b57",3)
    p.line((x+2,y-16,x+4,y-21),"#927a61",4)
    p.ellipse((x-3,y-1,x,y+2),"#726858")
    p.line((x-3,y+5,x+1,y+5),EDGE)
    f.rect(39,27,63,30,"#ad8a68",EDGE)
    f.rect(42,31,59,39,"#646f6d",EDGE)
    f.rect(45,39,50,41,SILL,EDGE)
    x,y=f.point(53,35)
    p.ellipse((x-3,y-3,x+3,y+3),SILL,EDGE)
    p.ellipse((x-1,y-1,x+1,y+1),"#718487")
    x,y=f.point(51,18)
    p.rounded_rectangle((x-7,y-5,x+6,y+5),2,"#a38168","#7c6856")
    p.ellipse((x-4,y-4,x+4,y+4),CREAM,EDGE)
    p.line((x-2,y-2,x,y,x+2,y-2),EDGE)
    f.line(11,34,16,41,"#b5c0ae")


def fascia(f):
    cx,cy=f.point(72,65)
    p=f.pen
    p.rounded_rectangle((cx-34,cy-13,cx+33,cy+9),3,CLARET,"#77574d")
    lettering(f,52,78,"BRASS BALL","#e4c399")
    letters=((30,17,30,16,16),(14,17,31,17,17),(17,17,21,21,10),(17,25,21,19,17))
    for i,rows in enumerate(letters):
        for j,mask in enumerate(rows):
            for k in range(5):
                if mask&(16>>k):
                    a,c=cx-26+i*14+k*2,cy-3+j*2
                    p.rectangle((a,c,a+1,c+1),"#f5e0b9")
    x,y=f.point(20,80)
    p.line((x+13,y+1,x+13,y-9,x-13,y-3),EDGE,3)
    p.line((x-12,y-3,x+11,y-8),BRASS)
    for dx,dy in ((-11,3),(0,11),(11,3)):
        p.line((x+dx,y-3,x+dx,y+dy+2),EDGE)
        p.ellipse((x+dx-4,y+dy+1,x+dx+4,y+dy+9),BRASS,"#806e4f")
        p.line((x+dx-2,y+dy+4,x+dx,y+dy+3),"#efd09a",2)


def leaf(s):
    s.panel(0,0,20,36,OLIVE,EDGE)
    s.panel(3,3,17,21,GLASS,"#626b60")
    s.line([(4,11),(10,4)],"#bec4aa")
    s.line([(6,13),(10,10),(14,13)],"#8e795b")
    s.panel(5,13,15,17,"#e5c89a","#8e795b")
    for x in (3,11):
        s.panel(x,25,x+6,33,"#78806b","#666e5e")
    s.line([(16,20),(16,24)],BRASS,2)


def build():
    b=Building("Front")
    b.ground((-61,-50,61,51))
    b.shadow(BODY)
    b.layer("Pawnshop",BODY,solid=True)
    b.box(BODY,0,76,BRICK,BRICK)
    f=Facade(b,BODY)
    for i,h in enumerate(range(4,75,8)):
        f.line(1,h,113,h,MORTAR)
        for u in range(9+(i%2)*9,114,18):f.line(u,h,u,h+7,MORTAR)
    b.roof(BODY,75)
    for x in (-58,54):
        b.box((x,-47,x+4,36),76,84,SILL,BRICK)
    b.box((-57,-46,57,-43),76,82,SILL,BRICK)
    b.box((-58,32,58,36),75,79,SILL,BRICK)
    wares(f)
    f.rect(73,0,102,53,OLIVE,EDGE)
    f.rect(76,2,99,49,"#586255",EDGE)
    f.line(77,13,98,13,"#a08b6c",2)
    f.line(73,1,102,1,SILL)
    for x in (2,108):
        f.rect(x,1,x+4,53,OLIVE,EDGE)
        f.rect(x-1,0,x+5,6,"#9a9b83",EDGE)
    f.rect(0,52,114,55,"#9b9983",EDGE)
    fascia(f)
    b.instance("PawnEntrance","res://buildings/brass_ball_pawn/entrance/PawnDoor.tscn",31,37)
    b.save(HERE,"BrassBallPawn","")
    swing_sheet((28,51),(2,10),leaf).save(HERE/"entrance/pawn_leaf.png")


if __name__=="__main__":
    build()
