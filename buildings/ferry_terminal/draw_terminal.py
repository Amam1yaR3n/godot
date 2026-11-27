from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"art_tools"))
sys.path.insert(0,str(ROOT/"world/main_island"))
from commercial_pixel import draw_views, Facade, LIGHT, CREAM, SAND, GOLD, INK, TRIM, FRAME
from urban_pixel import roof_shell, lettering
from harbor_layout import GANGWAY, PONTOON

HALL=(-75,-68,201,44)
JADE="#8aa99a"
COPPER="#73988c"
TIMBER="#ba9b75"


def station(b):
    b.layer("WaitingHall",HALL,solid=True)
    b.box(HALL,0,78,LIGHT,CREAM)
    f=Facade(b,HALL)
    f.rect(1,1,f.width-1,7,"#b59a85",TRIM)
    if b.view=="Front":
        for x in (6,188):
            f.window(x,x+82,11,71,3,"#98a8a3")
            for j in (8,35,60):
                f.rect(x+j,18,x+j+14,28,"#b99f7e",TRIM)
                f.rect(x+j+1,23,x+j+13,25,"#d1b595")
                f.line(x+j,20,x+j+14,20,INK)
                f.line(x+j+2,14,x+j+2,17,FRAME)
        f.door(114,24,h=49)
        f.door(138,24,h=49)
        f.rect(107,53,168,69,COPPER,FRAME)
        lettering(f,118,65,"BAY FERRY",LIGHT)
    elif b.view=="Back":
        f.door(127,22,h=48,glass=False)
        for x in (10,72,173,226):f.window(x,x+37,40,61,3)
        f.rect(93,7,110,24,SAND,TRIM)
    else:
        f.window(8,103,19,63,4)
        f.rect(21,23,38,33,TIMBER,TRIM)
        f.rect(68,23,85,33,TIMBER,TRIM)
    for i in range(3):
        x=-78+i*94
        rect=(x,-72,x+94,50)
        # Glazed gables continue up between the folds above the lower transom.
        for y in (-68,44):
            if (b.view=="Front" and y==44) or (b.view=="Back" and y==-68):
                b.face([(x+2,y,77),(x+59,y,110),(x+92,y,77)],"#8aa0a5",FRAME)
                b.line([(x+59,y,79),(x+59,y,107)],CREAM,2)
        roof_shell(b,rect,80,[(0,0),(.63,34),(1,0)],(JADE,COPPER),seam_step=36,fascia_only=True)


def guard(b,name,a,c):
    rect=(min(a[0],c[0])-1,min(a[1],c[1])-1,max(a[0],c[0])+1,max(a[1],c[1])+1)
    b.layer(name,rect,solid=True)
    b.rail(a,c,8,16)
    b.line([(*a,20),(*c,20)],"#8b8170",2)


def berth(b):
    b.layer("LandingBoards",PONTOON,-1)
    for rect in (PONTOON,GANGWAY):
        l,t,r,s=rect
        b.box(rect,0,4,TIMBER,TRIM)
        for x in range(l+4,r,8):b.line([(x,t+1,4),(x,s-1,4)],"#a58a6e")
    for x in (-268,-228):
        for y in (-52,50):
            b.box((x-2,y-2,x+2,y+2),0,11,"#978a73",INK)
    guard(b,"BridgeNorth",(-222,-30),(-76,-30))
    guard(b,"BridgeSouth",(-222,23),(-108,23))
    guard(b,"FloatNorth",(-271,-57),(-223,-57))
    guard(b,"FloatSouth",(-271,55),(-223,55))
    guard(b,"FloatEnd",(-271,-57),(-271,55))
    roof=(-222,-29,-77,-9)
    # The canopy covers the north row of the gangway; the outer aisle stays visible.
    b.layer("BoardingCanopy",roof)
    for x in range(-219,-76,28):
        b.box((x,-30,x+2,-27),4,44,LIGHT,TRIM)
        b.line([(x,-26,30),(min(x+24,-77),-26,30)],FRAME)
    b.box(roof,42,47,JADE,COPPER)
    for x in range(-201,-77,25):
        b.line([(x,-28,47),(x,-10,47)],"#77968c")


def draw(b):
    b.ground((-78,-73,204,60))
    b.shadow(HALL)
    berth(b)
    station(b)


if __name__=="__main__":
    draw_views(__file__,"FerryTerminal",draw)
