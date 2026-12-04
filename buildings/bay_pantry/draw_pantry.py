"""Native front elevation of the Bay Gardens grocery, including its glazed timber door."""
from math import radians, sin, cos
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'art_tools'))
from commercial_pixel import Building, Facade

WALL = (-69,-49,69,40)
INK, WOOD, TEAL = '#574c44','#9b7355','#506e68'
IVORY, EAVE, MINT = '#f0dcc0','#c2ae93','#97b6a9'


def sign(b):
    x,y = b.project(0,40,79)
    outline = [(-48,-6),(-45,-9),(-15,-9),(-10,-13),(10,-13),(15,-9),
               (45,-9),(48,-6),(48,6),(44,9),(-44,9),(-48,6)]
    b.pen.polygon([(x+dx,y+dy) for dx,dy in outline],fill='#d5b687',outline=INK)
    b.pen.polygon([(x+round(dx*.96),y+round(dy*.8)) for dx,dy in outline],
                  fill='#436958',outline='#6f735b')
    b.pen.ellipse((x-3,y-11,x+2,y-6),fill='#dd9d50',outline='#977648')
    b.pen.line((x+1,y-11,x+4,y-12),fill=MINT,width=2)
    # Cast cream letters. Draw each glyph on its own 3x5 grid, at two native pixels per cell.
    glyph = {'B':(6,5,6,5,6),'A':(2,5,7,5,5),'Y':(5,5,2,2,2),
             'P':(6,5,6,4,4),'N':(9,13,11,9,9),'T':(7,2,2,2,2),'R':(6,5,6,5,5)}
    cx = x-36
    for letter in 'BAY PANTRY':
        if letter==' ':
            cx += 4
            continue
        width = 4 if letter=='N' else 3
        for row,bits in enumerate(glyph[letter]):
            for col in range(width):
                if bits & (1 << (width-1-col)):
                    px,py = cx+col*2,y-4+row*2
                    b.pen.rectangle((px,py,px+1,py+1),'#ffe8b7')
        cx += 2*width+2


def crate(b, x, color, shadow):
    foot=(x-13,45,x+13,56)
    b.layer('CitrusCrate' if x>-40 else 'AppleCrate',foot,solid=True)
    b.box(foot,0,10,'#c5a277','#a67a53',INK)
    for k in range(7):
        cx,cy=b.project(x-9+(k%4)*6,47+(k//4)*4,12+k%2)
        b.pen.ellipse((cx-3,cy-3,cx+3,cy+2),fill=color,outline=shadow)
        b.pen.point((cx-1,cy-2),'#f3ca76')
        b.pen.point((cx+1,cy-3),'#788451')
    f=Facade(b,foot)
    f.rect(0,1,26,5,'#b78a60',WOOD)
    for k in (2,23): f.line(k,1,k,8,'#89654e')


def elevation():
    b=Building('Front')
    b.ground((-76,-53,76,70))
    b.shadow(WALL)
    b.layer('Pantry',WALL,solid=True)
    b.box(WALL,0,65,IVORY,'#e3cdad',INK)
    f=Facade(b,WALL)
    for z in range(6,61,8):
        f.line(1,z,137,z,'#c9b495')
        f.line(1,z+1,137,z+1,'#ebd8b9')
    f.rect(7,10,86,49,'#aa8967',INK)
    f.rect(10,13,83,46,'#78978c',TEAL)
    for left,h,tone in ((13,26,'#bea36e'),(27,22,'#bb7860'),(42,28,'#d1b27e'),
                                         (56,23,'#91a6a2'),(69,26,'#b88e61')):
        f.rect(left,15,left+9,h,tone,WOOD)
        f.line(left+2,18,left+7,18,IVORY)
        f.line(left+2,h-2,left+6,h-2,'#dfc397')
    f.rect(10,12,83,15,'#a38360',WOOD)
    f.rect(18,32,34,38,'#c2a982',WOOD)
    f.rect(40,32,53,41,'#ceb787',WOOD)
    f.line(10,31,82,31,WOOD,2)
    f.line(16,40,22,47,'#aec6b4')
    f.rect(47,13,49,46,TEAL)
    f.rect(93,0,123,53,WOOD,INK)
    f.rect(97,2,119,49,'#485a4c','#715742')
    f.rect(98,15,118,19,'#9b8b66','#716749')
    f.line(96,1,120,1,IVORY)
    # Raked standing-seam roof; the near fascia shadows the timber siding.
    b.face([(-73,-52,93),(73,-52,93),(73,43,67),(-73,43,67)],MINT,TEAL)
    for x in range(-68,72,15):
        b.line([(x,-51,93),(x,41,68)],'#638881',2)
        b.line([(x+2,-51,93),(x+2,41,68)],'#aac3b3')
    b.face([(-73,43,67),(73,43,67),(73,43,61),(-73,43,61)],'#7c9890',TEAL)
    b.box((-43,-24,-19,-7),89,98,'#c8c8ae','#9caa97',WOOD)
    b.box((-45,-26,-17,-5),97,100,'#e4d8ba','#b9b99f',WOOD)
    for x in (-39,-34,-29,-24):
        b.line([(x,-7,90),(x,-7,95)],TEAL)
    b.box((43,-32,48,-25),90,105,'#c2bba3','#aaa38c',WOOD)
    b.box((41,-34,50,-23),104,107,IVORY,'#aea38e',WOOD)
    for x in (-47,18):
        b.line([(x,42,39),(x,52,48)],WOOD,2)
    for i in range(8):
        x=-65+i*10
        tone=('#e0b76b','#f2d69c')[i%2]
        b.face([(x,40,53),(x+10,40,53),(x+10,55,47),(x,55,47)],tone)
        b.face([(x,55,47),(x+10,55,47),(x+9,55,43),(x+2,55,43)],tone,WOOD)
    b.line([(-65,40,53),(15,40,53)],WOOD)
    sign(b)
    crate(b,-49,'#ba7760','#98634d')
    crate(b,-20,'#dfa45d','#a47a49')
    b.instance('Entrance','res://buildings/bay_pantry/entrance/PantryDoor.tscn',39,42)
    b.save(HERE,'BayPantry','')


def door():
    sheet=Image.new('RGBA',(26*7,44))
    for i in range(7):
        art=Image.new('RGBA',(26,44))
        pen=ImageDraw.Draw(art)
        angle=radians(i*13)
        def p(x,y):
            return 2+round(x*cos(angle)),4+y-round(x*.42*sin(angle))
        def rect(l,t,r,b,tone,edge):
            pen.polygon([p(l,t),p(r,t),p(r,b),p(l,b)],tone,edge)
        rect(0,0,21,38,'#ae805e','#67523f')
        rect(3,3,18,28,'#85998b','#70573e')
        pen.line([p(4,11),p(9,5)],'#bdcbbb')
        rect(6,15,16,21,'#eed5a8','#a98f6f')
        pen.line([p(10,17),p(12,17)],'#cf9557',2)
        rect(3,31,18,36,'#ad7955','#96674c')
        pen.line([p(17,23),p(17,28)],'#e6cfa6',2)
        sheet.paste(art,(i*26,0))
    sheet.save(HERE/'entrance/timber_leaf.png')


if __name__=='__main__':
    elevation()
    door()
