"""Native pixel storefront, enamel billfish and amber-glass door of Marlin Liquors."""
from math import cos, radians, sin
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade

WALL=(-86,-49,86,42)
BRICK, MORTAR, CLARET="#8d9da2","#73858b","#85555e"
CREAM, GOLD, COPPER="#eddbb5","#d8af6a","#a1815e"
WINDOW, SASH="#647c79","#756657"


def bottle(f,x,z,width,height,tone):
    shoulder=z+height-5
    f.poly([(x,z),(x+width,z),(x+width,shoulder),(x+width-2,shoulder+2),
            (x+width-2,z+height),(x+2,z+height),(x+2,shoulder+2),(x,shoulder)],tone,"#53635a")
    f.rect(x+1,z+3,x+width-1,z+7,"#dec59a")
    f.line(x+2,z+height,x+width-2,z+height,GOLD)
    f.line(x+1,shoulder-1,x+1,shoulder-3,"#9daa87")


def displays(f):
    for left,right in ((8,87),(131,163)):
        f.rect(left,11,right,56,CREAM,SASH)
        f.rect(left+3,14,right-3,53,WINDOW,"#4a5d5c")
        f.rect(left-1,9,right+1,12,CREAM,COPPER)
    for i,(x,tone) in enumerate(((13,"#779074"),(23,"#ad8159"),(34,"#996968"),
                                 (44,"#7b8d66"),(55,"#bf9763"),(65,"#749379"),(76,"#916c62"))):
        bottle(f,x,32,6+(i%2),14+(i%3)*2,tone)
    f.rect(12,29,83,31,"#a58363","#786a57")
    for x,tone in ((31,"#869578"),(40,"#ad8c5b"),(49,"#986c66")):
        bottle(f,x,16,6,12,tone)
    for x,w in ((13,14),(62,19)):
        f.rect(x,16,x+w,24,"#bb956c","#8f7459")
        f.line(x+2,17,x+w-2,23,"#d0af82")
    f.rect(137,16,156,44,"#975e60","#6a5454")
    bottle(f,143,18,7,19,"#936862")
    f.line(12,40,19,49,"#b0c1b2",2)
    f.line(135,44,142,51,"#aabbaf")


def marquee(b,f):
    cx,cy=f.point(86,79)
    pen=b.pen
    for dx in (-21,15):
        pen.rectangle((cx+dx,cy-23,cx+dx+3,cy-7),"#ae9977","#71685d")
    # Tall sail, narrow tail fork and long bill distinguish the fish at street scale.
    outline=[(-31,-36),(-23,-31),(-18,-27),(-10,-30),(-3,-33),(-6,-44),
             (1,-43),(7,-40),(13,-35),(16,-31),(23,-28),(40,-31),
             (25,-24),(16,-22),(9,-15),(8,-20),(-3,-18),(-9,-14),
             (-8,-20),(-20,-23),(-31,-17),(-25,-26)]
    pen.polygon([(cx+x,cy+y) for x,y in outline],"#62908c","#455e65")
    pen.polygon([(cx-20,cy-24),(cx-5,cy-25),(cx+12,cy-28),(cx+20,cy-26),
                 (cx+11,cy-23),(cx-5,cy-21)],CREAM)
    pen.line([(cx-3,cy-42),(cx+3,cy-40),(cx+10,cy-35)],"#88aba3",2)
    for dx in (-11,-5,1,7):
        pen.line((cx+dx,cy-27,cx+dx+1,cy-30),"#507575")
    pen.point((cx+18,cy-28),"#ede1b9")
    pen.rounded_rectangle((cx-76,cy-11,cx+76,cy+10),4,"#af876d","#69545a")
    pen.rounded_rectangle((cx-74,cy-10,cx+74,cy+7),3,"#f0ddb6","#c4a574")
    glyphs={"M":(17,27,21,17,17),"A":(6,9,15,9,9),"R":(14,9,14,10,9),"L":(8,8,8,8,15),
            "I":(7,2,2,2,7),"N":(9,13,11,9,9),"Q":(6,9,9,11,7),"U":(9,9,9,9,6),
            "O":(6,9,9,9,6),"S":(7,8,6,1,14)}
    x=cx-65
    for ch in "MARLIN LIQUORS":
        if ch==" ":
            x+=5
            continue
        width={"I":3,"M":5}.get(ch,4)
        for j,row in enumerate(glyphs[ch]):
            for i in range(width):
                if row & (1<<(width-i-1)):
                    left,top=x+2*i,cy-5+2*j
                    pen.rectangle((left,top,left+1,top+1),"#784b4d")
        x+=2*width+2
    for dx in (-70,70):
        pen.point((cx+dx,cy-5),COPPER)


def elevation():
    b=Building("Front")
    b.ground((-92,-56,93,69))
    b.shadow(WALL)
    b.layer("Shop",WALL,solid=True)
    b.box(WALL,0,71,"#beaea0",BRICK,"#645d59")
    f=Facade(b,WALL)
    for row,z in enumerate(range(3,69,8)):
        f.line(1,z,171,z,MORTAR)
        for x in range(5+row%2*9,169,19):
            f.line(x,z,x,z+6,MORTAR)
    displays(f)
    f.rect(94,0,123,55,CREAM,SASH)
    f.rect(97,3,120,51,"#565a50","#735f50")
    f.rect(98,18,119,21,"#a08a6c")
    f.line(95,1,122,1,"#f2dcbb")
    b.roof(WALL,72)
    b.box((-88,40,88,45),61,72,"#b17d79",CLARET,"#71535a")
    b.unit((44,-33,66,-17),73)
    b.box((-55,-29,-43,-17),73,79,"#c8c1af","#a29b91",SASH)
    x,y=b.project(-49,-23,83)
    b.pen.ellipse((x-7,y-6,x+7,y+4),"#b8b8ae","#796f66")
    for dx in (-3,0,3):
        b.pen.line((x+dx,y-4,x+dx-1,y+1),"#8f8e84")
    marquee(b,f)
    rect=(-78,45,-54,59)
    b.layer("DeliveryCase",rect,solid=True)
    b.box(rect,0,14,"#d0aa7d","#b48a66","#8c6d55")
    face=Facade(b,rect)
    face.rect(3,2,21,11,"#c29973","#9b765b")
    face.line(4,3,19,10,"#dfb789",2)
    b.instance("Entrance","res://buildings/marlin_liquors/entrance/BottleShopDoor.tscn",23,44)
    b.save(HERE,"MarlinLiquors","")


def amber_door():
    atlas=Image.new("RGBA",(32*7,55))
    for frame in range(7):
        im=Image.new("RGBA",(32,55))
        pen=ImageDraw.Draw(im)
        theta=radians(frame*12.8)
        def pt(x,y):
            return 2+round(x*cos(theta)),12+y-round(.44*x*sin(theta))
        def panel(l,t,r,b,tone,edge):
            pen.polygon([pt(l,t),pt(r,t),pt(r,b),pt(l,b)],tone,edge)
        panel(0,0,22,38,"#a17b5a","#725448")
        panel(3,3,19,33,"#b99a72","#826749")
        for x in (6,16):
            pen.line([pt(x,4),pt(x,32)],"#926e49")
        pen.line([pt(4,17),pt(18,17)],"#926e49")
        pen.polygon([pt(11,12),pt(15,18),pt(11,24),pt(7,18)],"#d3ae73","#8a694c")
        pen.line([pt(19,17),pt(19,28)],"#e5c485",2)
        atlas.paste(im,(frame*32,0))
    atlas.save(HERE/"entrance"/"amber_leaf.png")


if __name__=="__main__":
    elevation()
    amber_door()
