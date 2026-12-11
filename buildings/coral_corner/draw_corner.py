from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Building, Facade, draw_views, CREAM, LIGHT, SAND, TRIM, INK, GLASS, FRAME, CORAL, JADE, GOLD

import snap
from window_displays import display

WALL=(-77,-38,77,38)


def gallery(b,z,curve):
    # Quarter-circle at the southeast street corner, faceted on the native grid.
    if curve:
        pts=[(-46,35),(70,35),(70,7),(83,7),(83,37),(81,43),(77,47),(71,49),(-46,49)]
    else: pts=[(-46,35),(77,35),(77,49),(-46,49)]
    for a,c in zip(pts,pts[1:]+pts[:1]):
        if b.project(*a)[0]>b.project(*c)[0]:
            b.face([(*a,z),(*c,z),(*c,z+4),(*a,z+4)],CREAM,INK)
    b.face([(*p,z+4) for p in pts],LIGHT,TRIM)
    edge=pts[3:] if curve else pts[2:]
    for a,c in zip(edge,edge[1:]): b.rail(a,c,z+4,16)


def draw(b,curve):
    b.ground((-83,-82,87,62))
    for x in (-66,-29,8,45):
        b.line([(x,-79,1),(x,-48,1)],LIGHT,2)
    b.shadow(WALL)
    b.layer('Homes',WALL,solid=True)
    b.box(WALL,0,220,CREAM,CREAM)
    f=Facade(b,WALL)
    if b.view=='Front':
        for i,(l,color) in enumerate(((5,'#b58664'),(54,GOLD),(103,CORAL))):
            if i == 2 and curve:
                snap.storefront(f,l)
                b.instance("SnapEntrance","res://buildings/coral_corner/entrance/SnapDoor.tscn",36,40)
                continue
            f.door(l,21,h=47)
            display(f,l+22,i)
            f.rect(l,49,l+45,61,color,TRIM)
            # Cup, spectacles and phone are readable without a text label.
            x,y=f.point(l+22,55)
            if i==0:
                b.pen.rectangle((x-4,y-2,x+2,y+2),LIGHT)
                b.pen.arc((x+1,y-2,x+6,y+2),260,110,LIGHT)
                b.pen.line((x-6,y+3,x+4,y+3),LIGHT)
            elif i==1:
                for dx in (-5,2): b.pen.ellipse((x+dx-1,y-2,x+dx+3,y+2),outline=FRAME)
                b.pen.line((x-2,y,x+2,y),FRAME)
            else:
                b.pen.rectangle((x-2,y-4,x+2,y+4),LIGHT)
                b.pen.rectangle((x-1,y-3,x+1,y+1),FRAME)
    elif b.view=='Side':
        f.window(3,25,9,33)
        f.door(37,25,h=47)
        f.rect(35,48,64,52,CORAL,TRIM)
    else:
        f.door(11); f.window(40,70,19,35); f.shutter(84,125,30)
    for i in range(3):
        z=66+i*51
        for x in range(7,f.width-20,36):
            f.window(x,min(x+26,f.width-3),z+9,z+32,2)
        if b.view=='Front' and i==1: f.awning(47,79,z+33,CORAL)
        if b.view=='Back':
            f.rect(0,z-3,f.width,z+1,LIGHT,TRIM)
            f.poly([(83,z+1),(105,z+29),(128,z+29),(128,z+34),(102,z+34),(79,z+5)],SAND,INK)
            f.line(81,z+11,103,z+40,FRAME,2)
        else: gallery(b,z-4,curve)
    if curve and b.view == "Front":
        snap.plate(f,103)
    b.roof(WALL,220)
    b.unit((-63,-25,-47,-11),222)
    for x in (-22,-8,6):
        b.box((x,-18,x+12,-3),222,225,'#788991',FRAME)
    b.box((30,-28,60,-8),221,244,CREAM,SAND)


if __name__=='__main__':
    snap.draw_leaf()
    draw_views(__file__,'CoralCorner',lambda b:draw(b,True))
    draw_views(__file__,'CoralRow',lambda b:draw(b,False),'row_')
