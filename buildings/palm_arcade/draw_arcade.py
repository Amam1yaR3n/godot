from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Building, Facade, draw_views, LIGHT, CREAM, TRIM, INK, SAND, CORAL, GOLD, FRAME, JADE

import seam

WEST=(-200,-89,-43,72)
EAST=(43,-89,196,72)
STAIR=(197,-60,219,78)


def wing(b,rect,east):
    l,t,r,front=rect
    b.layer('EastWing' if east else 'WestWing',rect,solid=True)
    b.box(rect,0,129,CREAM,CREAM)
    f=Facade(b,rect)
    f.rect(1,1,f.width-1,7,'#be9980')
    if b.view=='Front':
        for i in range(2):
            start=6+i*(f.width//2)
            clothing = not east and i==0
            if clothing:
                seam.display(f,start)
            else:
                f.window(start,start+42,8,45,3)
                f.door(start+43,23,h=47)
            f.window(start,start+65,74,111,4)
            for z in (52,113): f.awning(start-1,start+66,z,CORAL if i==0 else GOLD)
            # Display pedestals and jewellery/garments give each window a tenant.
            if clothing:
                continue
            for j in range(2):
                x=start+7+19*j
                f.rect(x,10,x+9,13,SAND)
                if (i+j+east)%2:
                    f.poly([(x+1,14),(x+3,20),(x+6,20),(x+9,14)],JADE,FRAME)
                else: f.rect(x+1,14,x+8,21,GOLD,TRIM)
        b.box((l-1,front,r+1,front+10),60,65)
        b.rail((l,front+10),(r,front+10),65)
        if not east:
            seam.fascia(b,f)
            b.instance("SeamEntrance","res://buildings/palm_arcade/entrance/SeamDoor.tscn",l+61,front+2)
    elif b.view=='Back':
        if east: f.door(12,21,h=46); f.window(50,128,18,40,4)
        else:
            f.shutter(16,86,43)
            f.door(112,19,glass=False)
        for x in (12,84): f.window(x,x+55,79,108,3)
        b.box((l,-94,r,-86),60,64)
        b.rail((l,-94),(r,-94),64)
    else:
        for x in (10,65,120): f.window(x,x+31,83,109,2)
        f.door(14,20,h=46)
    b.roof(rect,129)
    b.unit((l+22,t+17,l+46,t+33),131)
    for y in (-34,16):
        b.line([(l+4,y,131),(r-4,y,131)],'#b8ad9a')


def draw(b: Building):
    lane=(-36,-280,36,-108)
    b.layer('ServiceWalk',lane,-2)
    b.box(lane,0,1,SAND,SAND,TRIM)
    for y in range(-263,-106,25):
        b.line([(-35,y,1),(35,y,1)],'#b8ad9a')
    b.ground((-207,-109,226,101))
    b.shadow(WEST,EAST,STAIR)
    wing(b,WEST,False)
    wing(b,EAST,True)
    b.merge_disjoint_parts(("WestWing", "EastWing"))
    b.layer('EastStairs',STAIR,solid=True)
    b.steps(STAIR,64,16)
    b.line([(218,77,9),(218,-56,75)],FRAME,2)
    for i in range(7):
        y=76-i*22
        b.line([(218,y,2+i*10),(218,y,10+i*10)],FRAME,2)
    bridge=(-43,-12,43,14)
    b.layer('Footbridge',bridge)
    b.box(bridge,59,64,LIGHT,CREAM)
    for y in (-12,14): b.rail((-43,y),(43,y),64,12)
    b.instance('CourtPalm','res://vegetation/royal_palm/RoyalPalm.tscn',-28,-40)


if __name__=='__main__':
    seam.draw_leaf()
    draw_views(__file__,'PalmArcade',draw)
