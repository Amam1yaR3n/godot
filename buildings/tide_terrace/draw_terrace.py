from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Building, Facade, draw_views, corners, CREAM, LIGHT, SAND, TRIM, INK, FRAME, CORAL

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
    if b.view!='Side':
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
    b.instance('DeckLighting','res://buildings/tide_terrace/DeckLighting.tscn',0,-95)


if __name__=='__main__': draw_views(__file__,'TideTerrace',draw)
