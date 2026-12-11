from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade, VIEWS, LIGHT, CREAM, SAND, INK, TRIM, FRAME, GOLD
from urban_pixel import shrub
from shop_fittings import clerestory, till, vault
import civic_bronze

WALL=(-170,-215,170,75)
STONE="#dfc9a9"
BRONZE="#83735b"
NAVY="#5a687b"
BLUE="#8398a7"


def crest(f,x,h):
    f.poly([(x-13,h+11),(x,h+20),(x+13,h+11)],GOLD,TRIM)
    for dx in (-9,-2,5):
        f.rect(x+dx,h+1,x+dx+3,h+10,GOLD)
    f.line(x-13,h,x+13,h,GOLD,2)


def doors(f,x):
    f.rect(x,1,x+44,61,BRONZE,INK)
    f.rect(x+2,49,x+42,58,BLUE,FRAME)
    for dx in (4,13,31,40):
        f.line(x+22,49,x+dx,58,BRONZE,2)
    f.rect(x+2,2,x+42,47,"#515e57","#666957")
    f.rect(x+4,13,x+40,17,"#9d8971")
    f.line(x+3,2,x+41,2,"#d7c6a3")


def atm(f,x):
    f.rect(x,1,x+16,34,"#918c86",INK)
    f.rect(x+2,14,x+14,30,BRONZE,TRIM)
    f.rect(x+4,21,x+12,27,"#92acaf",FRAME)
    f.line(x+5,17,x+11,17,LIGHT)
    f.line(x+5,8,x+11,8,FRAME,2)


def pilaster(f,x,h):
    f.rect(x,0,x+13,h,STONE,TRIM)
    f.rect(x-2,0,x+15,10,SAND,INK)
    f.rect(x-2,10,x+15,13,CREAM,TRIM)
    f.rect(x-2,h-7,x+15,h,LIGHT,TRIM)


def draw(b):
    b.ground((-175,-221,175,107))
    b.shadow(WALL)
    b.layer("BankingHall",WALL,solid=True)
    b.box(WALL,0,125,LIGHT,STONE)
    f=Facade(b,WALL)
    for i,h in enumerate(range(12,123,15)):
        f.line(1,h,f.width-1,h,"#c3ae95")
        for x in range(13+(i%2)*17,f.width,37):
            f.line(x,h,x,h+12,"#c3ae95")
    f.rect(0,0,f.width,7,"#a79e93",TRIM)
    for j,x in enumerate(range(20,f.width-42,55)):
        f.window(x,x+42,80,113,3,BLUE)
        f.line(x+2,99,x+40,99,BRONZE,2)
        if j%2==0 and b.view=="Front":
            f.rect(x+3,77,x+39,83,"#9b846e",TRIM)
            for dx in range(6,38,6):
                f.rect(x+dx,83,x+dx+4,87,"#8f9c72")
                f.line(x+dx+1,87,x+dx+3,87,"#cb917d")
    f.rect(0,66,f.width,73,LIGHT,TRIM)
    for x in (2,f.width-16):pilaster(f,x,124)
    if b.view=="Front":
        # The bronze doors keep their surveyed thresholds. The extended hall
        # adds a cashier on the west side and private counters on the east.
        f=Facade(b,(-155,WALL[1],185,WALL[3]))
        f.window(3,55,8,53,2,BLUE)
        f.rect(6,11,52,17,"#a48b71",TRIM)
        till(f,21,18)
        vault(f,42,18)
        for x,entry in ((65,"WestEntrance"),(137,"EastEntrance")):
            doors(f,x)
            b.instance(entry,"res://buildings/city_bank/entrance/BronzeDoor.tscn",-155+x+22,77)
        pilaster(f,119,66)
        f.rect(99,66,185,79,NAVY,TRIM)
        f.poly([(116,79),(116,86),(124,94),(142,101),(160,94),(168,86),(168,79)],NAVY,TRIM)
        crest(f,142,80)
        civic_bronze.inscription(f)
        f.window(192,254,9,57,2,BLUE)
        f.rect(194,12,252,18,"#ad9276",TRIM)
        till(f,209,19)
        till(f,238,19)
        for index,x in enumerate((260,280,300),1):
            atm(f,x)
            b.instance(f"StreetATM{index}","res://ui/banking/StreetATM.tscn",-155+x+8,87)
        f.poly([(256,38),(260,49),(316,49),(320,38)],NAVY,INK)
        f.line(257,38,318,38,GOLD,2)
        for x in (5,293):
            f.poly([(x,67),(x+12,67),(x+12,34),(x+6,30),(x,34)],NAVY,TRIM)
            f.line(x+2,61,x+10,61,GOLD,2)
        for x in (57,130,190):
            f.rect(x-2,37,x+2,46,GOLD,INK)
            f.line(x-3,47,x+3,47,INK)
    elif b.view=="Back":
        f.shutter(46,110,45)
        f.door(184,22,h=49,glass=False)
        for x in (132,231,257):
            f.rect(x,8,x+17,38,SAND,TRIM)
            for h in range(13,37,4): f.line(x+3,h,x+14,h,INK)
    else:
        for x in (24,66): f.window(x,x+32,15,55,2,BLUE)
        f.door(112,21,h=48,glass=False)
    b.box((-174,-219,174,79),123,130,LIGHT,CREAM)
    b.face([(x,y,130) for x,y in [(-169,-214),(169,-214),(169,74),(-169,74)]],"#b4a89f",TRIM)
    for x in range(-158,169,44): b.line([(x,-213,130),(x,73,130)],"#a59b92")
    for y in range(-195,74,31): b.line([(-168,y,130),(168,y,130)],"#a59b92")
    # A raised lantern follows the long public banking hall. Its stepped stone
    # ends and copper glazing break up the roof at street scale.
    clerestory(b,(-134,-197,74,-120),131,29,"#82969a")
    b.box((-139,-201,79,-116),160,164,LIGHT,STONE,TRIM)
    for x in range(-130,65,21):
        b.box((x,-195,x+17,-123),164,167,"#8fa6a0",FRAME)
    b.unit((103,-182,143,-143),131)
    b.unit((-126,-56,-88,-25),131)
    b.box((52,-48,111,-8),130,136,CREAM,SAND)
    b.box((56,-44,107,-12),136,140,BLUE,FRAME)
    b.line([(82,-43,140),(82,-13,140)],CREAM,2)
    if b.view=="Front":
        for i,x in enumerate((-122,34)):
            r=(x,76,x+24,89)
            b.layer("FlowerBox"+str(i),r,solid=True)
            b.box(r,0,9,LIGHT,STONE)
            for dx in (5,13,21):shrub(b,x+dx,82,12,6)


if __name__=="__main__":
    civic_bronze.draw_leaf()
    for view in VIEWS:
        b=Building(view)
        draw(b)
        b.save(HERE,"CityBank","")
