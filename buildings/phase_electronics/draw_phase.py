"""PHASE neighborhood electronics showroom. Pixel coordinates are at game scale."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from swing_door import swing_sheet

BODY=(-84,-53,84,41)
BLUE, DEEP, ALLOY="#566e88","#49545e","#c6bfb1"
BRICK, GROUT, TIMBER="#a5adb0","#90999d","#b28b6d"
INK, CREAM, AMBER="#655d56","#efdab5","#dda05e"


def showroom(f):
    p=f.pen
    for l,r in ((6,61),(62,109),(146,162)):
        f.rect(l,6,r,52,ALLOY,DEEP)
        f.rect(l+2,9,r-2,49,"#ae9276",INK)
        f.rect(l+3,9,r-3,12,"#c69b70",INK)
    # A coastal broadcast and a receiver with a warm dial below the screen.
    f.rect(12,20,56,45,DEEP,INK)
    f.rect(14,23,54,43,"#93b4b6")
    f.rect(14,23,54,29,"#7e9c9f")
    f.poly([(29,29),(41,37),(47,35),(52,39),(54,37),(54,29)],"#7f9688")
    f.poly([(37,27),(43,30),(49,29),(54,31),(54,27)],"#d6b697")
    f.line(17,36,23,36,"#e0d2ae",2)
    f.line(19,38,21,38,"#e0d2ae")
    f.line(32,17,38,17,DEEP,2)
    f.line(35,17,35,20,DEEP,2)
    f.rect(15,11,53,16,"#8f8b80",INK)
    f.rect(18,13,31,14,"#cfaa79")
    for x in (39,44,49):
        f.line(x,12,x,14,INK,2)
    # Matched hi-fi cabinets with cloth tweeter grilles and concentric woofers.
    for x in (67,88):
        f.rect(x,13,x+16,43,TIMBER,INK)
        f.rect(x+2,31,x+14,40,"#685e56","#816a59")
        for j in range(4):
            f.line(x+3+j*3,33,x+3+j*3,38,"#807164")
        cx,cy=f.point(x+8,22)
        for rad,color in ((6,"#d6b087"),(5,"#635c56"),(3,"#80756a"),(1,"#4e5050")):
            p.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),color)
    f.rect(114,0,142,53,BLUE,DEEP)
    f.rect(117,3,139,49,"#685e51",INK)
    f.rect(118,14,138,17,"#b08e69")
    f.line(114,1,142,1,ALLOY)
    cx,cy=f.point(154,34)
    p.arc((cx-5,cy-6,cx+5,cy+5),180,360,CREAM,2)
    for dx in (-5,3):p.rectangle((cx+dx,cy-1,cx+dx+2,cy+5),CREAM)


def marquee(f):
    p=f.pen
    x,y=f.point(83,71)
    p.rounded_rectangle((x-72,y-11,x+72,y+11),2,"#535871",DEEP)
    p.rectangle((x-69,y-9,x+69,y+8),"#4e526c")
    p.line([(x-64,y),(x-57,y),(x-53,y-5),(x-50,y+5),(x-46,y-3),
            (x-43,y+2),(x-40,y),(x-33,y)],AMBER,2)
    letters=((30,17,30,16,16),(17,17,31,17,17),(14,17,31,17,17),
             (15,16,14,1,30),(31,16,30,16,31))
    for i,rows in enumerate(letters):
        for j,row in enumerate(rows):
            for k in range(5):
                if row&(16>>k):
                    u,v=x-25+i*17+k*3,y-6+2*j
                    p.rectangle((u,v,u+2,v+1),"#f4e1c1")
    for u in (21,99):
        f.line(u,56,u,61,DEEP,2)
        f.poly([(u-5,53),(u-2,59),(u+2,59),(u+5,53)],BLUE,DEEP)
        f.line(u-3,53,u+3,53,CREAM)


def door(s):
    s.panel(0,0,21,36,BLUE,DEEP)
    s.panel(3,3,18,31,"#93a39a","#596d71")
    s.line([(4,13),(11,5)],"#bac5ae",2)
    s.panel(3,32,18,34,"#879598",DEEP)
    s.line([(17,16),(14,16),(14,24),(17,24)],"#e3d4b7",2)


def build():
    b=Building("Front")
    b.ground((-90,-58,90,63))
    b.shadow(BODY)
    b.layer("Showroom",BODY,solid=True)
    b.box(BODY,0,83,BRICK,BRICK)
    f=Facade(b,BODY)
    for i,h in enumerate(range(3,83,7)):
        f.line(1,h,167,h,GROUT)
        for x in range(7+9*(i%2),167,20):
            f.line(x,h,x,h+6,GROUT)
    b.box((-86,-55,86,43),80,85,ALLOY,"#a7a59e")
    b.roof(BODY,86)
    b.unit((-26,-36,-1,-17),88)
    b.unit((42,-35,55,-21),87)
    showroom(f)
    marquee(f)
    b.instance("PhaseEntrance","res://buildings/phase_electronics/entrance/PhaseDoor.tscn",44,43)
    b.save(HERE,"PhaseElectronics","")
    swing_sheet((28,52),(2,10),door).save(HERE/"entrance/phase_leaf.png")


if __name__=="__main__":
    build()
