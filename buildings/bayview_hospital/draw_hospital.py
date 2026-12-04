"""Bayview Hospital, including its two separate sliding public entrances."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building,Facade
from urban_pixel import lettering,shrub

IVORY,STONE,EDGE="#efe0c5","#d3c3ad","#7e8178"
SEA,GLASS,DEEP="#85a8a1","#90aba9","#5b7979"
CORAL,WINE="#ce8f7d","#a16e65"


def sliding_leaf(emergency):
    w,h=38,39
    sheet=Image.new("RGBA",(w*7,h))
    for i in range(7):
        frame=Image.new("RGBA",(w,h))
        for side in (-1,1):
            x=(0 if side==-1 else 19)+side*round(i*17/6)
            d=ImageDraw.Draw(frame)
            d.rectangle((x,0,x+18,h-2),"#b4bcb0",EDGE)
            d.rectangle((x+2,2,x+16,31),GLASS,DEEP)
            d.line((x+3,14,x+12,4),fill="#b9c9bf",width=2)
            d.rectangle((x+2,21,x+16,24),CORAL if emergency else IVORY)
            if emergency:
                d.line((x+7,18,x+11,18,x+10,15),fill=IVORY,width=2)
        sheet.paste(frame,(w*i,0))
    return sheet


def wards(b):
    block=(-101,-80,101,10)
    b.layer("Wards",block,solid=True)
    b.box(block,0,142,IVORY,"#dfccb1")
    f=Facade(b,block)
    for h in (63,99):
        for x in (5,64,98,132,166):
            f.window(x,x+29,h,h+23,2,"#8aa6a3")
            f.rect(x+2,h+3,x+6,h+17,"#c9c7aa")
            f.rect(x-2,h+23,x+31,h+27,SEA,DEEP)
        f.line(0,h-4,201,h-4,"#c4b59e")
    b.roof(block,143)
    b.unit((10,-67,35,-44),144);b.unit((67,-54,84,-37),144)
    tower=(-68,-51,-39,15)
    b.layer("StairTower",tower,solid=True)
    b.box(tower,0,159,"#d1d2bd",SEA)
    t=Facade(b,tower)
    for h in (65,98):
        t.window(1,28,h,h+30,2,"#7c9a97")
        for j in range(5):
            t.line(4+j*3,h+3+j*3,8+j*3,h+3+j*3,"#c1c2aa",2)
    t.rect(1,130,28,157,DEEP,EDGE)
    lettering(t,7,153,"H","#f5e5bd",4)
    b.box((-69,-52,-38,16),157,160,IVORY,SEA)


def doorway(f,center):
    f.rect(center-22,0,center+22,51,IVORY,EDGE)
    f.rect(center-19,1,center+19,48,"#556d67",DEEP)
    f.line(center-16,17,center+16,17,"#acaa90",2)
    f.rect(center-4,49,center+4,51,DEEP)
    f.line(center-22,1,center+22,1,IVORY)


def lobby(b):
    hall=(-99,5,24,50)
    b.layer("Reception",hall,solid=True)
    b.box(hall,0,66,IVORY,STONE)
    f=Facade(b,hall)
    f.window(4,17,7,44,1,GLASS)
    doorway(f,39)
    f.window(62,117,7,45,3,GLASS)
    for x in (67,78):
        f.rect(x,12,x+7,21,SEA,DEEP)
        f.line(x,12,x+7,12,DEEP,2)
    f.rect(87,10,114,19,"#bfab8c",EDGE)
    f.rect(98,20,107,27,DEEP,EDGE)
    b.box((-101,4,26,52),62,66,IVORY,STONE)
    f.rect(7,57,112,76,"#ecdbb8",EDGE)
    lettering(f,28,72,"HOSPITAL","#52797b",2)
    f.poly([(3,48),(7,55),(115,55),(120,48)],"#a6c0b3",DEEP)
    for x in (7,34,61,89,116):f.line(x,48,x+2,54,DEEP,2)
    b.instance("LobbyEntrance","res://buildings/bayview_hospital/entrance/LobbyDoor.tscn",-60,52)


def emergency(b):
    entry=(29,7,102,33)
    b.layer("UrgentReception",entry,solid=True)
    b.box(entry,0,58,IVORY,"#cbb7a4")
    f=Facade(b,entry)
    doorway(f,37)
    b.instance("EmergencyEntrance","res://buildings/bayview_hospital/entrance/EmergencyDoor.tscn",66,35)
    for i,x in enumerate((28,100),1):
        post=(x,57,x+4,64)
        b.layer("CanopyColumn"+str(i),post,solid=True)
        b.box(post,0,60,IVORY,STONE)
        b.box(post,1,11,"#dfb681","#c3a17c")
    roof=(25,14,107,66)
    b.layer("EmergencyCanopy",roof)
    b.box(roof,56,67,CORAL,WINE)
    for x in (32,98):b.line([(x,17,68),(x,62,68)],"#ab8072",2)
    f=Facade(b,roof)
    lettering(f,16,65,"EMERGENCY","#f6dbb1")
    f.poly([(5,62),(9,65),(9,63),(12,63),(12,61),(9,61),(9,59)],IVORY)


def build():
    b=Building("Front")
    b.ground((-108,-85,110,82))
    for x in (38,95): b.line([(x,38,2),(x,79,2)],"#e7d9b9",2)
    b.shadow((-100,-80,102,35))
    wards(b);lobby(b);emergency(b)
    planter=(-12,54,16,64)
    b.layer("Garden",planter,solid=True)
    b.box(planter,1,6,STONE,"#b9a68e")
    for x in (-7,2,11):shrub(b,x,59,6,5)
    b.save(HERE,"BayviewHospital","")
    sliding_leaf(False).save(HERE/"entrance/lobby_leaf.png")
    sliding_leaf(True).save(HERE/"entrance/emergency_leaf.png")


if __name__=="__main__":
    build()
