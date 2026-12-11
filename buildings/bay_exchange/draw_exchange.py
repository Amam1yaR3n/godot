from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Facade, draw_views, CREAM,LIGHT,SAND,TRIM,INK,FRAME,GLASS,GLINT,CORAL,GOLD

from shop_fittings import till, vault
import bay_lobby

BLOCK=(-139,-167,139,63)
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
    b.ground((-145,-172,146,104))
    for x in (-90,-47,-4): b.line([(x,-100,1),(x,-65,1)],LIGHT,2)
    b.shadow(BLOCK)
    b.layer('Tower',BLOCK)
    # The eastern ATM alcove is six pixels behind its flanking piers.
    b.solids.extend([('Office',(-139,-167,131,63)),('NorthPier',(131,-167,139,-36)),('SouthPier',(131,38,139,63))])
    b.box(BLOCK,0,HEIGHT,CREAM,'#ded2bc')
    f=Facade(b,BLOCK)
    for i in range(4):
        z=102+i*51
        curtain(f,3,f.width-3,z+3,z+47,25)
        f.rect(0,z-2,f.width,z+3,LIGHT,TRIM)
    if b.view=='Front':
        curtain(f,6,242,4,97,28)
        f.line(7,61,242,61,FRAME,2)
        for x in (10,56,168,212):
            f.rect(x,11,x+29,21,'#bba88c',TRIM)
            f.line(x,21,x+29,21,LIGHT)
            if x<200:
                till(f,x+14,22)
            else:
                vault(f,x+16,22)
            f.line(x+32,6,x+32,59,FRAME,2)
        b.instance("StreetATM","res://ui/banking/StreetATM.tscn",141,0)
        lobby=Facade(b,BLOCK)
        lobby.x+=35
        bay_lobby.entry(lobby)
        b.instance("LobbyEntrance","res://buildings/bay_exchange/entrance/LobbyDoor.tscn",-7,65)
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
    b.box((-113,-146,76,-97),HEIGHT+1,HEIGHT+14,'#c4c2b0','#9da79a')
    for vent in range(-106,69,19):
        b.box((vent,-137,vent+13,-115),HEIGHT+14,HEIGHT+16,'#899c95',FRAME)
    b.unit((-95,-46,-64,-31),HEIGHT+2)
    b.unit((62,-43,88,-28),HEIGHT+2)
    for x in (-27,-9,9):
        b.box((x,-15,x+16,13),HEIGHT+1,HEIGHT+5,'#8ea9a1',FRAME)
        b.line([(x+2,-12,HEIGHT+5),(x+12,1,HEIGHT+5)],GLINT)
    awning=(-40,62,37,85)
    b.layer('BankCanopy',awning)
    b.box(awning,49,53,LIGHT,CREAM)


    if b.view=='Front':
        bay_lobby.canopy_sign(b)


if __name__=='__main__':
    bay_lobby.draw_leaf()
    draw_views(__file__,'BayExchange',draw)
