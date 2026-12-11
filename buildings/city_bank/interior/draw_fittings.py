"""Draw individual City Bank fixtures from integer-coordinate native pixel shapes."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
INK="#403d39"
WOOD="#926447"
DARK="#654a3a"
GRAIN="#ac7c54"
GOLD="#bb995d"
GLINT="#e5cf97"
STONE="#ded1b1"
TEAL="#668579"
GREEN="#415d55"


def canvas(w,h):
    im=Image.new("RGBA",(w,h))
    return im,ImageDraw.Draw(im)


def inset(d,box,face,lip,edge=DARK):
    x,y,r,b=box
    d.rectangle(box,face,edge)
    d.line((x+1,b-1,r-1,b-1),lip)
    d.line((r-1,y+1,r-1,b-1),lip)


def counter():
    im,d=canvas(128,34)
    d.rectangle((1,7,126,32),WOOD,DARK)
    for x in (5,47,89):
        inset(d,(x,11,x+34,27),WOOD,GRAIN)
        d.rectangle((x+3,14,x+31,24),"#856045","#77543e")
    d.rectangle((1,29,126,33),DARK,INK)
    d.line((3,30,124,30),GRAIN)
    d.polygon([(2,0),(125,0),(127,3),(127,9),(0,9),(0,3)],STONE,DARK)
    d.line((2,2,125,2),"#f2e5c9")
    d.line((1,7,126,7),"#af9c7e")
    d.rounded_rectangle((53,15,75,23),radius=3,fill=GOLD,outline=DARK)
    # Engraved crest: pediment, columns, and a stepped base.
    d.polygon([(60,18),(64,16),(68,18)],DARK)
    for x in (61,64,67):d.line((x,19,x,21),DARK)
    d.line((59,22,69,22),DARK)
    im.save(HERE/"counter.png")
    glass,p=canvas(128,34)
    p.rectangle((5,6,122,29),(141,186,185,74))
    for x in (12,72,104):
        p.polygon([(x,18),(x+8,8),(x+11,8),(x+3,18)],(223,239,224,104))
    p.ellipse((54,22,74,40),fill=(0,0,0,0))
    p.arc((54,22,74,40),180,360,fill=DARK,width=3)
    p.arc((55,23,73,39),180,360,fill=GOLD,width=1)
    p.rectangle((3,4,124,6),GOLD,DARK)
    for x in (4,43,84,123):
        p.rectangle((x-1,4,x+1,30),GOLD,DARK)
        p.ellipse((x-2,1,x+2,5),GOLD,DARK)
        p.rectangle((x-3,29,x+3,32),GOLD,DARK)
        p.point((x-1,2),GLINT)
    glass.save(HERE/"counter_glass.png")
    # Repeating joiner panels fill the space between six glazed bays.
    im,d=canvas(32,34)
    d.rectangle((0,0,31,9),STONE)
    d.line((0,1,31,1),"#f2e5c9");d.line((0,8,31,8),"#af9c7e");d.line((0,9,31,9),DARK)
    d.rectangle((0,10,31,32),WOOD)
    inset(d,(3,12,28,27),WOOD,GRAIN)
    d.rectangle((0,29,31,33),DARK);d.line((0,30,31,30),GRAIN)
    im.save(HERE/"counter_join.png")
    im,d=canvas(8,35)
    d.rectangle((1,5,6,33),DARK,INK)
    d.rectangle((0,1,7,8),STONE,DARK);d.rectangle((0,30,7,34),GRAIN,DARK)
    im.save(HERE/"counter_end.png")


def terminal():
    im,d=canvas(31,29)
    d.rounded_rectangle((8,23,23,28),2,fill="#5d7470",outline=INK)
    d.rectangle((13,18,18,25),GREEN,INK)
    d.polygon([(1,6),(4,1),(25,1),(29,6)],"#bba989",INK)
    for x in range(5,24,4):d.line((x,3,x+2,3),"#f1dec0")
    d.rounded_rectangle((0,6,30,21),2,fill="#3e5f60",outline="#323f40")
    d.line((3,8,27,8),"#76918a")
    for x in range(9,24,3):d.line((x,11,x,15),"#293e40")
    d.rectangle((12,17,19,22),"#577773","#334849")
    im.save(HERE/"terminal.png")


def atm():
    im,d=canvas(50,74)
    d.polygon([(4,6),(9,1),(40,1),(46,6),(46,70),(3,70)],"#505866","#343b47")
    d.polygon([(8,4),(11,2),(39,2),(42,4)],"#80828a")
    d.polygon([(5,13),(9,7),(40,7),(46,14),(45,20),(3,20)],GOLD,"#574a40")
    d.line((7,14,43,14),"#e9c383")
    d.rectangle((6,19,43,66),"#63717a","#39434d")
    d.rounded_rectangle((10,21,39,38),2,"#313f47","#87918b")
    d.rectangle((13,24,36,35),"#70a693","#3e655e")
    d.polygon([(14,25),(21,25),(15,31),(14,31)],"#9bbda3")
    d.line((24,31,31,31),"#a8ccb0")
    d.polygon([(9,40),(40,40),(43,51),(6,51)],"#aaa699","#414a50")
    for y in (42,45,48):
        for x in (12,17,22): d.rectangle((x,y,x+3,y+1),"#e1d4bc")
    d.rectangle((30,43,37,45),"#465355");d.rectangle((30,47,37,48),"#98b68a")
    d.rectangle((11,55,39,63),"#9b9c92","#46505b");d.rectangle((15,57,35,60),"#343b40")
    d.rectangle((2,67,47,72),"#777b81","#3d414a");d.line((4,68,44,68),"#aaaba0")
    im.save(HERE/"atm.png")


def forms():
    im,d=canvas(31,16)
    d.polygon([(1,4),(16,4),(19,9),(18,14),(1,14),(0,11)],WOOD,DARK)
    d.rectangle((3,7,16,12),"#b2a787",DARK)
    d.polygon([(3,4),(14,3),(16,8),(4,9)],"#f0e5c8","#a49c80")
    d.line((5,6,12,5),"#b8bba4")
    d.line([(19,10),(21,12),(25,12),(27,10)],"#72634c")
    d.ellipse((23,7,30,11),GOLD,DARK)
    d.line((26,8,29,1),"#404f54",2);d.point((29,1),GLINT)
    im.save(HERE/"forms.png")


def desk():
    im,d=canvas(108,51)
    # With the camera facing north, depth projects straight down the sprite.
    # The front leg hides its rear partner on the same vertical sightline.
    d.rectangle((5,15,61,27),"#74553f",DARK)
    d.line((10,26,54,26),"#855e43")
    d.rectangle((4,17,9,49),WOOD,DARK)
    d.line((5,24,5,47),GRAIN)
    d.rectangle((56,17,103,49),WOOD,DARK)
    for y in (23,31,39):
        inset(d,(59,y,100,y+7),WOOD,GRAIN)
        d.line([(74,y+2),(74,y+4),(84,y+4),(84,y+2)],DARK,width=2)
        d.line((75,y+3,83,y+3),GOLD)
    d.rectangle((56,47,103,50),DARK,INK)
    # Both long edges span the same 108 pixels. The front lip covers the
    # upper joints of the leg, apron and pedestal.
    d.rectangle((0,0,107,22),WOOD,DARK)
    d.rectangle((1,1,106,17),GRAIN)
    d.line((2,1,105,1),"#c39364")
    d.rectangle((12,3,95,15),GREEN,DARK)
    d.line((13,4,94,4),"#51695c")
    d.line((1,18,106,18),DARK)
    d.line((2,19,105,19),"#c39364")
    im.save(HERE/"desk.png")


def meeting():
    im,d=canvas(149,60)
    for x in (26,107):
        d.rectangle((x+4,22,x+10,51),WOOD,DARK)
        d.rectangle((x-5,52,x+20,57),GRAIN,DARK)
        d.polygon([(x+4,39),(x+11,39),(x+15,53),(x,53)],WOOD,DARK)
    d.rectangle((33,36,115,40),WOOD,DARK)
    corners=[(0,16),(4,10),(12,5),(24,2),(124,2),(137,5),(145,10),
             (148,16),(146,22),(137,28),(127,31),(23,31),(11,28),(2,22)]
    d.polygon([(x,y+5) for x,y in corners],DARK,INK)
    d.polygon(corners,GRAIN,DARK)
    d.rounded_rectangle((14,6,135,26),radius=10,fill=WOOD,outline=DARK)
    d.rounded_rectangle((18,8,131,24),radius=8,fill=GREEN,outline=GOLD)
    for x in range(27,124,6):
        d.line((x,10,x+1,10),"#929a78")
    im.save(HERE/"meeting.png")


def chair_back():
    im,d=canvas(26,33)
    wood,edge="#dfb991","#886b56"
    for x in (3,20):
        d.rectangle((x,12,x+3,32),wood,edge)
    d.rectangle((3,18,22,26),"#74958a","#486763")
    d.line((5,24,20,24),"#66887b")
    d.rounded_rectangle((2,0,23,17),radius=3,fill="#74958a",outline="#486763")
    d.line((5,2,20,2),"#abc1b3")
    for y in (5,9,12):d.line((4,y,21,y),"#66887b")
    d.rectangle((2,16,23,19),wood,edge)
    d.rectangle((3,25,22,28),"#c39975",edge)
    for x in (1,21):
        d.rectangle((x,12,x+3,31),wood,edge)
    im.save(HERE/"chair_back.png")


if __name__=="__main__":
    counter()
    terminal()
    atm()
    forms()
    desk()
    meeting()
    chair_back()
