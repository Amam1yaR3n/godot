"""Cove branches share a copper marquee and have street-specific teller wings."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from swing_door import swing_sheet
from shop_fittings import clerestory, till, vault
from urban_pixel import lettering

BODY=(-59,-166,59,37)

STONE, MORTAR, CREAM="#e0ceb1","#c4b49c","#f1e1be"
PATINA, GREEN, EDGE="#82a192","#496c65","#72695b"
BRONZE, OAK="#b09970","#a78263"


def counter_and_atm(f):
    f.rect(43,10,85,48,GREEN,EDGE)
    f.rect(45,12,83,46,"#9da79a","#64766b")
    f.rect(46,16,83,20,OAK,EDGE)
    f.rect(47,27,61,40,"#a18e74","#887a67")
    for x,c in ((49,"#819888"),(54,"#be9980"),(58,"#cdba95")):
        f.rect(x,29,x+2,37,c)
    f.line(52,21,52,27,BRONZE,2)
    f.poly([(46,27),(48,31),(51,33),(54,33),(58,28),(58,27)],"#e0b57a","#9b8663")
    f.line(50,21,55,21,BRONZE)
    f.line(62,12,62,47,GREEN,2)
    f.rect(71,20,77,25,"#cbbb9d",EDGE)
    for x,y,col in ((70,27,"#769079"),(76,29,"#809a76"),(73,32,"#97a47c")):
        f.poly([(x-3,y),(x-3,y+3),(x,y+5),(x+4,y+3),(x+3,y)],col,"#72856d")
    f.line(45,34,52,42,"#c8cec0")
    f.rect(90,7,111,47,MORTAR,EDGE)
    f.rect(92,9,109,44,"#878e89","#66736d")
    f.rect(94,29,104,39,"#8caeb1","#596e70")
    f.line(96,34,101,34,"#dbe0ba")
    f.line(106,33,107,33,CREAM)
    f.line(106,37,107,37,CREAM)
    f.rect(94,21,107,25,"#b8b8a9",EDGE)
    for x in (95,98,101): f.line(x,23,x+1,23,CREAM)
    f.line(96,14,105,14,EDGE,2)
    f.poly([(88,47),(91,54),(109,54),(113,47)],PATINA,GREEN)
    f.line(88,47,113,47,GREEN,2)


def marquee(b,f):
    # Copper panels project beyond the jamb. The shell plaque spans their seams.
    f.poly([(-1,51),(3,67),(115,67),(119,51)],PATINA,GREEN)
    for x in range(10,116,17):
        f.line(x,52,x+3,66,"#68867c")
    f.line(0,52,118,52,"#b3bea3",2)
    cx,cy=f.point(50,68)
    p=b.pen
    shape=[(-28,-8),(-13,-8),(-8,-15),(-4,-17),(4,-17),(10,-14),(14,-8),
           (27,-8),(29,-5),(29,12),(26,14),(-27,14),(-30,11),(-30,-5)]
    p.polygon([(cx+x,cy+y) for x,y in shape],GREEN,BRONZE)
    p.polygon([(cx-7,cy-10),(cx-6,cy-13),(cx-2,cy-15),(cx+3,cy-15),
               (cx+7,cy-12),(cx+6,cy-9),(cx+1,cy-6),(cx-2,cy-6)],"#d8ba89")
    for dx in (-4,0,4):p.line((cx+dx,cy-13,cx,cy-8),GREEN)
    for i,rows in enumerate(((15,16,16,16,15),(14,17,17,17,14),(17,17,17,10,4),(31,16,30,16,31))):
        for j,mask in enumerate(rows):
            for k in range(5):
                if mask&(16>>k):
                    a,c=cx-21+i*11+k*2,cy-5+j*2
                    p.rectangle((a,c,a+1,c+1),"#f7e4ba")
    lettering(f,37,60,"SAVINGS","#dfc89e")


def leaf(s):
    s.panel(0,0,20,35,OAK,"#735e50")
    s.panel(2,2,18,25,"#8d9e91","#726c5c")
    s.line([(3,12),(10,4)],"#c1c6af",2)
    s.panel(2,28,18,33,"#aa8969","#866d56")
    s.line([(16,15),(16,24)],"#e2c496",2)


def highway_window(b, wing, tellers):
    # Sliding deposit drawer, speaker grille and rain hood over the service window.
    wing.rect(5,12,40,19,"#b3aa95",EDGE)
    wing.rect(8,14,37,17,"#64746d",EDGE)
    wing.line(10,18,35,18,CREAM)
    wing.rect(34,27,39,37,BRONZE,EDGE)
    for h in (29,32,35):
        wing.line(35,h,38,h,GREEN)
    wing.poly([(0,43),(4,58),(82,58),(86,43)],"#7b8c83",GREEN)
    for x in range(8,80,14):
        wing.line(x,44,x+3,56,"#596e66")
    wing.line(1,44,85,44,"#d3c6a3",2)
    # Distinct barrel-shaped metal roof over the teller wing.
    l,t,r,front=tellers
    for inset,h in ((2,67),(6,70),(13,73),(23,75)):
        b.box((l+inset,t+4,r-inset,front-4),h-4,h,"#85958d","#687c73")
    for y in (-148,-117,-86,-55):
        for dx,h in ((2,67),(6,70),(13,73),(23,75)):
            b.line([(l+dx,y,h),(r-dx,y,h)],"#62776e")


def build(branch="meadow"):
    tellers=(-109 if branch=="bluff" else -145,-166,-59,-32)
    b=Building("Front")
    b.ground((-64,-171,64,53))
    b.shadow(BODY,tellers)
    b.layer("TellerHall",tellers,solid=True)
    b.box(tellers,0,62,STONE,STONE,EDGE)
    wing=Facade(b,tellers)
    bay_width=(wing.width-10)//2
    for x in (4, 5+bay_width):
        wing.window(x,x+bay_width-3,9,48,1,"#93aaa0")
        wing.rect(x+2,13,x+bay_width-5,19,OAK,EDGE)
        wing.line(x+3,20,x+bay_width-6,20,CREAM)
    till(wing,4+bay_width//2,18)
    vault(wing,5+3*bay_width//2,18)
    wing.rect(1,50,wing.width-2,54,PATINA,GREEN)
    b.roof(tellers,64)
    if branch=="highway":
        highway_window(b,wing,tellers)
    else:
        clerestory(b,(tellers[0]+5,-151,-66,-104),66,14)
    b.layer("Branch",BODY,solid=True)
    b.box(BODY,0,66,STONE,STONE)
    f=Facade(b,BODY)
    for i,h in enumerate(range(5,62,13)):
        f.line(1,h,117,h,MORTAR)
        for a in range(10+(i%2)*12,118,24):f.line(a,h,a,h+12,MORTAR)
    b.box((-61,-168,61,39),64,68,CREAM,BRONZE)
    b.roof(BODY,69)
    b.box((-59,-166,59,-162),69,76,CREAM,STONE)
    for x in (-59,56):
        b.box((x,-166,x+3,38),69,76,CREAM,STONE)
    b.unit((30,-141,48,-120),70)
    for x in ((-45,-12,21) if branch=="highway" else (-45,-12)):
        b.box((x,-100,x+22,-62),69,74,PATINA,GREEN)
        b.box((x+2,-98,x+20,-64),74,75,"#a7b9ac",GREEN)
        b.line([(x+2,-82,75),(x+20,-82,75)],GREEN)
    f.rect(11,0,38,53,BRONZE,EDGE)
    f.rect(14,2,35,50,"#666b5b",EDGE)
    f.line(15,11,34,11,OAK,2)
    f.rect(3,27,7,39,"#f5dfb0",EDGE)
    counter_and_atm(f)
    marquee(b,f)
    b.layer("Steps",(-52,37,-16,51),-1)
    b.steps((-52,37,-16,51),3,2)
    b.instance("CoveEntrance","res://buildings/cove_savings/entrance/CoveDoor.tscn",-34,39)
    b.instance("StreetATM","res://ui/banking/StreetATM.tscn",42,47)
    b.instance("TellerWindow","res://ui/banking/TellerWindow.tscn",tellers[0]+4+bay_width//2,-18)
    name,prefix={"meadow":("CoveSavings",""),"bluff":("BluffSavings","bluff_"),
                 "highway":("HighwaySavings","highway_")}[branch]
    b.save(HERE,name,prefix,f"res://buildings/cove_savings/interior/{branch}/{name}Interior.tscn")
    swing_sheet((28,51),(2,11),leaf).save(HERE/"entrance/cove_leaf.png")


if __name__=="__main__":
    build()
    build("bluff")
    build("highway")
