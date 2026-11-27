from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Facade, draw_views, CREAM,LIGHT,SAND,TRIM,INK,FRAME,GLASS,GLINT,CORAL,GOLD

BLOCK=(-104,-62,104,63)
HEIGHT=309


def curtain(f,l,r,b,t,step):
    f.rect(l,b,r,t,'#5e807b',FRAME)
    for i,x in enumerate(range(l+1,r-2,step)):
        end=min(r-1,x+step-1)
        f.rect(x,b+1,end,t-1,['#5f817d','#70928a','#587974'][i%3])
        width=min(end-x-1,14)
        if width>4:
            f.poly([(x+1,b+3),(x+width,b+width+3),(x+width,b+width+9),(x+1,b+9)],'#789991')
        f.line(x,b,x,t,FRAME)


def draw(b):
    b.ground((-111,-103,112,104))
    for x in (-90,-47,-4): b.line([(x,-100,1),(x,-65,1)],LIGHT,2)
    b.shadow(BLOCK)
    b.layer('Tower',BLOCK)
    # The eastern ATM alcove is six pixels behind its flanking piers.
    b.solids.extend([('Office',(-104,-62,96,63)),('NorthPier',(96,-62,104,-36)),('SouthPier',(96,38,104,63))])
    b.box(BLOCK,0,HEIGHT,CREAM,'#ded2bc')
    f=Facade(b,BLOCK)
    for i in range(4):
        z=102+i*51
        curtain(f,3,f.width-3,z+3,z+47,25)
        f.rect(0,z-2,f.width,z+3,LIGHT,TRIM)
    if b.view=='Front':
        curtain(f,7,172,3,97,29)
        f.line(7,56,172,56,FRAME,2)
        for l in (26,132):
            f.rect(l,10,l+20,21,'#bba88c',TRIM)
            f.rect(l+3,21,l+17,28,SAND)
        f.door(73,24,h=49); f.door(97,24,h=49)
        f.rect(72,55,122,72,CORAL,TRIM)
        f.poly([(88,64),(97,70),(106,64)],LIGHT)
        for x in (90,96,102): f.line(x,59,x,64,LIGHT,2)
        f.line(87,58,107,58,LIGHT,2)
    elif b.view=='Back':
        f.door(14,24,h=48,glass=False)
        f.shutter(119,188,54)
        for l in (57,80):
            f.rect(l,20,l+17,42,SAND,TRIM)
            for z in range(24,40,4): f.line(l+2,z,l+15,z,INK)
        f.window(8,f.width-8,70,96,7)
    else:
        f.rect(22,0,f.width-24,58,'#9e907c',TRIM)
        for x in (41,73):
            f.rect(x,2,x+17,32,CREAM,INK)
            f.rect(x+2,16,x+15,27,FRAME,TRIM)
            f.rect(x+4,19,x+13,25,'#93b4a5')
            f.line(x+4,11,x+12,11,INK,2)
        curtain(f,4,f.width-3,63,97,22)
    fins=range(6,f.width,13) if b.view=='Side' else range(f.width-36,f.width,9) if b.view=='Front' else range(2,35,9)
    for x in fins:
        f.poly([(x,59),(x+4,56),(x+4,HEIGHT-2),(x,HEIGHT-4)],'#d69e78',TRIM)
    b.roof(BLOCK,HEIGHT)
    b.unit((-89,-46,-64,-31),HEIGHT+2)
    b.unit((62,-43,88,-28),HEIGHT+2)
    for x in (-27,-9,9):
        b.box((x,-15,x+16,13),HEIGHT+1,HEIGHT+5,'#8ea9a1',FRAME)
        b.line([(x+2,-12,HEIGHT+5),(x+12,1,HEIGHT+5)],GLINT)
    awning=(-40,62,37,85)
    b.layer('BankCanopy',awning)
    b.box(awning,49,53,LIGHT,CREAM)


if __name__=='__main__': draw_views(__file__,'BayExchange',draw)
