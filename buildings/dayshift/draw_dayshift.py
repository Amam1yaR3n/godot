"""Native-scale workwear frontage and oak entrance for Dayshift."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade
from swing_door import swing_sheet
from urban_pixel import lettering

BODY = (-73,-47,73,42)
STEEL, RIM, ZINC = "#7f959a","#586d72","#b5b5ac"
NAVY, BRICK, MORTAR = "#465768","#ad7662","#c89d7f"
CHAMOIS, OAK = "#ecd09b","#a7835f"


def shirts(f):
    f.rect(48,11,138,54,ZINC,RIM)
    f.rect(51,14,135,51,"#7b8a7f","#545e58")
    f.line(52,47,134,47,OAK,2)
    for i,x in enumerate((65,93,122)):
        f.line(x,45,x,49,CHAMOIS)
        f.poly([(x-6,41),(x,45),(x+6,41)],OAK,"#7c6551")
        if i<2:
            tone=("#b98c59","#af7e72")[i]
            edge=("#88694d","#86645c")[i]
            f.poly([(x-4,41),(x-9,38),(x-11,22),(x-7,21),(x-6,28),
                    (x-6,19),(x+6,19),(x+6,28),(x+8,21),(x+11,22),(x+9,38),(x+4,41)],
                   tone,edge)
            f.line(x-3,40,x,37,edge)
            f.line(x,37,x+3,40,edge)
            f.line(x,36,x,20,edge)
            if i:
                for z in (24,31,36):
                    f.line(x-5,z,x+5,z,"#c6a384",2)
                for dx in (-3,3):
                    f.line(x+dx,21,x+dx,38,"#8c7068")
            else:
                f.rect(x+2,30,x+5,32,CHAMOIS,edge)
                f.line(x-5,25,x-2,25,edge)
        else:
            f.poly([(x-5,40),(x-3,40),(x-2,35),(x+3,35),(x+4,40),(x+6,40),
                    (x+5,31),(x+7,17),(x+2,17),(x,25),(x-2,17),(x-7,17),(x-5,31)],
                   "#687c8e",NAVY)
            f.rect(x-2,30,x+3,33,NAVY)
            f.line(x-4,29,x+4,29,CHAMOIS)
    for x in (78,107):
        f.rect(x,13,x+2,53,ZINC,RIM)
    f.line(51,41,57,48,"#bac5b5",2)


def label(b,f):
    x,y=f.point(73,79)
    p=b.pen
    outline=[(-49,-3),(-41,-11),(47,-11),(51,-7),(51,7),(47,11),(-41,11),(-49,4)]
    p.polygon([(x+a,y+c) for a,c in outline],"#dcb36d","#826c50")
    p.line((x-39,y-9,x+45,y-9),"#f2d192",2)
    lettering(f,39,85,"DAYSHIFT",NAVY,scale=2)
    p.polygon([(x+34,y-6),(x+45,y-6),(x+45,y+3),(x+40,y+7),(x+34,y+3)],"#b68d57",NAVY)
    p.line((x+36,y-2,x+43,y-2),NAVY)
    p.ellipse((x-45,y-2,x-41,y+2),fill="#63716b",outline=CHAMOIS)
    for dx in (-27,23):
        p.rectangle((x+dx,y-18,x+dx+2,y-8),ZINC,RIM)


def door(face):
    face.panel(0,0,23,37,OAK,"#685849")
    for x in (2,12):
        for y in (3,15):
            face.panel(x,y,x+8,y+10,"#8d9b87","#716f5a")
    face.line([(3,11),(8,5)],"#bfcab4")
    face.panel(3,28,20,34,"#b18b64","#8f6e51")
    face.line([(21,20),(21,29)],CHAMOIS,2)


def elevation():
    b=Building("Front")
    b.ground((-79,-52,80,70))
    b.shadow(BODY)
    b.layer("Outfitter",BODY,solid=True)
    b.box(BODY,0,70,ZINC,STEEL,RIM)
    f=Facade(b,BODY)
    for z in range(20,70,5):
        f.line(2,z,144,z,"#71888c")
        f.line(2,z+1,144,z+1,"#9aa9a5")
    f.rect(1,1,145,17,BRICK,"#866b5c")
    for row,z in enumerate((5,11,16)):
        f.line(2,z,144,z,MORTAR)
        for x in range(6+row%2*7,144,14):
            f.line(x,z-4,x,z,MORTAR)
    f.rect(7,0,43,53,BRICK,"#816354")
    for z in (9,19,29,39,49):
        f.line(8,z,42,z,MORTAR)
    f.rect(11,0,39,51,OAK,"#78624e")
    f.rect(13,2,37,48,"#526056","#716956")
    f.rect(14,15,36,19,"#b39c78")
    f.rect(16,20,23,23,"#85918c")
    f.line(11,1,39,1,CHAMOIS)
    shirts(f)
    b.face([(-76,-50,91),(76,-50,91),(76,44,71),(-76,44,71)],ZINC,RIM)
    for x in range(-68,74,13):
        b.line([(x,-48,91),(x,43,71)],"#929b99",2)
        b.line([(x+2,-48,91),(x+2,43,71)],"#c7c7b9")
    b.box((-76,41,76,44),66,71,"#c7c6b7","#929c99",RIM)
    b.box((-67,42,-29,53),49,53,"#b1b3a8","#909d9a",RIM)
    label(b,f)
    rack=(31,44,66,60)
    b.layer("BootRack",rack,solid=True)
    b.box(rack,3,6,OAK,"#957252",RIM)
    for dx in (32,63):
        b.box((dx,46,dx+2,59),0,14,OAK,"#98775c",RIM)
    for dx,tone in ((38,"#ac835d"),(48,"#986f55"),(58,"#737775")):
        b.box((dx-3,46,dx+2,56),6,12,tone,"#715f52",RIM)
        b.box((dx-3,46,dx+2,50),11,16,tone,"#856b56",RIM)
    b.instance("Entrance","res://buildings/dayshift/entrance/WorkwearDoor.tscn",-48,44)
    b.save(HERE,"Dayshift","")


if __name__=="__main__":
    elevation()
    swing_sheet((32,54),(3,12),door).save(HERE/"entrance/oak_leaf.png")
