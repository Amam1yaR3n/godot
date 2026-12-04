from math import cos, radians, sin
from pathlib import Path
from PIL import Image, ImageDraw
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Building, Facade, draw_views, corners, CREAM, LIGHT, SAND, TRIM, INK, FRAME, CORAL

from urban_pixel import lettering

HOUSE=(-115,-52,115,58)
DECK=(-119,-162,119,-52)
WOOD='#af8065'
TIMBER='#865f4d'


def table(b,x,y,z):
    for dx in (-12,12):
        b.box((x+dx-3,y-4,x+dx+3,y+4),z,z+8,WOOD,TIMBER)
    b.box((x-2,y-2,x+2,y+2),z,z+14,TIMBER,TIMBER)
    pts=[(x-8,y-4),(x-3,y-9),(x+4,y-9),(x+9,y-4),(x+9,y+4),(x+4,y+9),(x-3,y+9),(x-8,y+4)]
    b.face([(*p,z+14) for p in pts],LIGHT,TRIM)
    b.box((x-2,y-2,x+1,y+1),z+14,z+18,CORAL,TIMBER)


def shell_sign(b, f):
    x,y=f.point(115,68)
    outline=[(-64,-6),(-59,-10),(-12,-10),(-8,-13),(8,-13),(12,-10),(59,-10),
             (64,-6),(64,6),(59,10),(-59,10),(-64,6)]
    b.pen.polygon([(x+dx,y+dy) for dx,dy in outline],"#ad8b64","#735f51")
    b.pen.polygon([(x+round(dx*.96),y+round(dy*.77)) for dx,dy in outline],"#456d70","#587d7b")
    lettering(f,78,74,"TIDE TERRACE","#f5e3bb",scale=2)
    shell=[(-55,-1),(-55,-3),(-52,-5),(-50,-6),(-47,-5),(-44,-6),(-40,-3),
           (-39,-1),(-44,4),(-44,6),(-50,6),(-50,4)]
    b.pen.polygon([(x+a,y+c) for a,c in shell],"#e5bd91","#968268")
    for dx in (-53,-50,-46,-42):
        b.pen.line([(x-47,y+3),(x+dx,y-3)],"#b49571")


def street_dining(f):
    for left in (10,48,162,199):
        right=min(left+27,225)
        f.rect(left,14,right,26,"#a47560","#7f6558")
        f.rect(left+3,15,right-3,23,"#cb9982")
        f.rect(left+5,23,right-4,27,"#e4c8a3","#a8886e")
        f.rect(left+9,28,left+11,34,"#738576")
        f.line(left+1,37,left+8,44,"#acbdb0")
    for x in (88,145):
        f.rect(x-1,37,x+1,47,"#836d56")
        f.rect(x-3,33,x+3,40,"#eac499","#8f775d")
    f.rect(93,0,140,51,WOOD,TIMBER)
    f.rect(96,2,137,49,"#4b5955","#675e50")
    f.rect(98,10,135,13,"#b29571")
    for x in (100,111,127):
        f.rect(x,14,x+4,19,"#b09d82")
    f.line(94,1,139,1,"#f0dab6")


def french_doors():
    sheet=Image.new("RGBA",(46*7,52))
    for frame in range(7):
        im=Image.new("RGBA",(46,52))
        pen=ImageDraw.Draw(im)
        angle=radians(frame*12.6)
        for hinge,side in ((2,1),(42,-1)):
            def pt(x,y):
                return hinge+side*round(x*cos(angle)),10+y-round(.38*x*sin(angle))
            def panel(l,t,r,b,color,edge):
                pen.polygon([pt(l,t),pt(r,t),pt(r,b),pt(l,b)],color,edge)
            panel(0,0,20,38,"#b58a6b","#715d50")
            panel(2,2,18,29,"#779994","#526f69")
            pen.line([pt(3,12),pt(9,5)],"#b3c9ba",2)
            pen.line([pt(2,16),pt(18,16)],"#b6a484")
            panel(3,32,17,36,"#ae7d61","#88684f")
            pen.line([pt(16,20),pt(16,26)],"#ecd1a1",2)
        sheet.paste(im,(frame*46,0))
    sheet.save(Path(__file__).parent/"entrance"/"french_leaves.png")


def draw(b):
    b.ground((-123,-162,143,93))
    b.layer('Boardwalk',DECK,-1)
    b.box(DECK,0,2,'#c8a082',WOOD)
    for y in range(-158,-51,7): b.line([(-118,y,2),(118,y,2)],WOOD)
    b.shadow(HOUSE)
    b.layer('DiningRooms',HOUSE,solid=True)
    b.box(HOUSE,0,131,LIGHT,'#e7c7a5')
    f=Facade(b,HOUSE)
    for z in (1,67):
        for l in range(8,f.width-23,38):
            f.window(l,min(l+32,f.width-6),z+9,z+52)
        f.rect(0,z+56,f.width,z+61,'#bd9279',TRIM)
        if b.view!='Side':
            for l in range(2,f.width-30,57):
                f.awning(l,min(l+53,f.width-2),z+51,CORAL)
        if b.view=='Side' and z==1: f.door(18,20,glass=False)
    if b.view=='Front':
        street_dining(f)
        shell_sign(b,f)
    elif b.view=='Back':
        f.door(95,22); f.door(117,22)
    b.roof(HOUSE,131)
    roof=134
    for x in (-78,-32): table(b,x,17,roof)
    perg=(33,-39,101,35)
    for x,y in corners(perg):
        b.box((x-2,y-2,x+2,y+2),roof,roof+42,WOOD,TIMBER)
    b.box((41,-27,92,-12),roof,roof+22,'#c5aa87',TIMBER)
    for x in (49,66,83):
        b.box((x-2,0,x+2,4),roof,roof+12,TIMBER,TIMBER)
        b.box((x-4,-2,x+4,6),roof+12,roof+14,CORAL,WOOD)
    b.box((30,-41,104,-37),roof+39,roof+43,WOOD,TIMBER)
    b.box((30,32,104,36),roof+39,roof+43,WOOD,TIMBER)
    for x in range(29,106,8): b.box((x,-44,x+4,39),roof+43,roof+46,'#c59070',TIMBER)
    for a,c in zip(corners(HOUSE),corners(HOUSE)[1:]+corners(HOUSE)[:1]): b.rail(a,c,roof)
    for n,x in enumerate((-79,0,79)):
        y=-118
        r=(x-16,y-9,x+16,y+9)
        b.layer('DeckTable'+str(n),r,solid=True)
        table(b,x,y,2)
    stair=(116,-45,140,55)
    b.layer('ExteriorStair',stair,solid=True)
    b.steps(stair,67,16)
    b.line([(139,55,10),(139,-45,76)],FRAME,2)
    # Return flight rests on the outer run, and lands against the roof.
    for i in range(16):
        y=-45+i*6
        b.box((116,y,127,y+6),66+i*4,70+i*4,LIGHT,SAND)
    b.line([(116,-45,76),(116,51,139)],FRAME,2)
    r=(-34,58,34,86)
    b.layer('ArrivalCanopy',r)
    b.box(r,47,52,CREAM,CORAL)
    for x in range(-31,33,12): b.face([(*p,52) for p in corners((x,58,x+5,85))],CORAL)
    if b.view=='Front':
        b.instance('Entrance','res://buildings/tide_terrace/entrance/DoubleDoor.tscn',2,60)
    b.instance('DeckLighting','res://buildings/tide_terrace/DeckLighting.tscn',0,-95)


if __name__=='__main__':
    french_doors()
    draw_views(__file__,'TideTerrace',draw)
