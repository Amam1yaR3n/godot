from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Facade, draw_views, corners, LIGHT, CREAM, SAND, TRIM, INK, GLASS, FRAME, CORAL, GOLD

BASE=(-106,-65,106,64)
SLAB=56
LOBBY=65
ELEVATOR=(-23,-76,16,-53)


def balcony(f,l,r,z,seed):
    f.rect(l,z-1,r,z+5,LIGHT,TRIM)
    f.rect(l+1,z+5,r-1,z+21,'#8fada1',FRAME)
    for x in range(l+3,r-2,17): f.line(x,z+5,x,z+21,CREAM)
    f.line(l,z+22,r,z+22,LIGHT)
    x=l+12 if seed%2 else r-17
    if seed%3:
        f.rect(x,z+18,x+8,z+24,'#b48768',TRIM)
        for dx,h in ((-2,27),(1,32),(4,30),(8,28)):
            f.rect(x+dx,z+24,x+dx+3,z+h,'#819071')
    else:
        f.line(x,z+21,x+10,z+21,INK,2)
        f.line(x+2,z+21,x+2,z+28,TRIM,2)


def draw(b):
    b.ground((-117,-103,117,100))
    b.shadow(BASE,ELEVATOR)
    b.layer('Apartments',BASE,solid=True)
    b.solids.append(('LiftCore',ELEVATOR))
    b.box(BASE,0,LOBBY,LIGHT,'#e4cab0')
    f=Facade(b,BASE)
    if b.view=='Front':
        f.door(83,22,h=49); f.door(105,22,h=49)
        f.window(7,71,17,44,2); f.rect(7,14,71,18,CREAM,TRIM)
        f.awning(4,73,48,CORAL)
        f.window(138,205,8,45,3); f.awning(135,208,48,'#8b9c83')
        for i,x in enumerate(range(144,197,10)):
            f.rect(x,10,x+7,16,[GOLD,CORAL,CREAM][i%3],TRIM)
        f.rect(25,21,39,29,LIGHT,TRIM); f.rect(39,23,42,27,CREAM,TRIM)
        f.rect(78,50,133,56,CREAM,TRIM)
    elif b.view=='Back':
        f.shutter(21,93,53); f.door(155,23,glass=False)
    else:
        f.window(12,82,14,47,3); f.door(93,22,glass=False)
    b.roof(BASE,LOBBY)
    for n in range(6):
        z=LOBBY+n*SLAB
        inset=(2,2,6,10,15,32)[n]
        r=(-106+inset,-61+inset//2,106-inset,62-inset//2)
        b.box(r,z+1,z+SLAB,LIGHT,'#e5d5bb')
        f=Facade(b,r)
        for x in range(8,f.width-16,34):
            f.window(x,min(x+25,f.width-5),z+7,z+46,2)
        if b.view!='Back':
            split=f.width//2
            balcony(f,-5 if n%2 else 6,split-8,z+2,n)
            balcony(f,split+3,f.width+5 if n%2==0 else f.width-5,z+2,n+3)
        b.roof(r,z+SLAB)
        if n==5 and b.view=='Front': f.awning(17,f.width-18,z+47,CORAL)
    top=LOBBY+6*SLAB
    b.unit((10,-25,35,-8),top+2)
    if b.view=='Back':
        b.box(ELEVATOR,0,top-22,CREAM,'#c2b49d')
        f=Facade(b,ELEVATOR)
        for k in range(6):
            f.window(10,28,LOBBY+k*SLAB-15,LOBBY+k*SLAB+2,1)
        f.door(9,20,glass=False)
    for i,x in enumerate((-66,66)):
        r=(x-6,71,x+6,84)
        b.layer('LobbyPlanter'+str(i),r,solid=True)
        b.box(r,0,14,CREAM,SAND)
        u,v=b.project(x,77,22)
        for dx,dy in ((-3,1),(3,-1),(0,-5)):
            b.pen.ellipse((u+dx-5,v+dy-6,u+dx+5,v+dy+5),'#7e9575',FRAME)


if __name__=='__main__': draw_views(__file__,'BayResidences',draw)
