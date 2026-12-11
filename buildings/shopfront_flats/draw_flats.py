from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from commercial_pixel import draw_views, Facade, LIGHT, CREAM, SAND, GOLD, INK, TRIM, FRAME, CORAL
from urban_pixel import shrub

BODY=(-150,-76,150,60)
CLAY="#c18a77"
GREEN="#859881"
BLUE="#7c92a0"


def shop(f,x,i):
    f.window(x+2,x+47,7,48,2,"#909d92")
    f.door(x+50,22,h=48)
    for j in range(3):
        center=x+10+j*13
        if i==0:
            f.poly([(center-4,15),(center-4,18),(center-1,21),(center+3,20),(center+5,15)],GOLD,TRIM)
            f.line(center,19,center+2,17,LIGHT)
        elif i==1:
            f.rect(center-2,14,center+2,20,CLAY)
            f.line(center,20,center,28,GREEN,2)
            f.rect(center-2,25,center+2,30,(GOLD,CREAM,CORAL)[j])
        else:
            f.poly([(center-5,19),(center-2,21),(center+3,20),(center+5,22),
                    (center+5,16),(center+3,18),(center-2,17)],(BLUE,CORAL,SAND)[j],TRIM)
    tone=(GREEN,GOLD,BLUE)[i]
    f.poly([(x,50),(x+3,59),(x+68,59),(x+73,50),
            (x+72,46),(x+2,46)],tone,INK)
    if i==1:
        for k in range(4,68,12): f.line(x+k,48,x+k+1,57,LIGHT,4)
    if i==2:
        f.line(x+7,48,x+65,48,CREAM)


def balcony(b,f,z,floor):
    side=b.view=="Side"
    for i,x in enumerate(range(10,f.width-26,41 if side else 71)):
        f.window(x+4,x+(28 if side else 43),z+5,z+45,2,("#8c9a9f","#9da79e","#819893")[(floor+i)%3])
        if (i+floor)%3==0:
            f.rect(x+7,z+27,x+15,z+42,CREAM)
        f.rect(x,z+20,x+2,z+26,GOLD,TRIM)
    r={"Front":(-152,60,152,72), "Back":(-152,-86,152,-76),
       "Side":(150,-86,152,72)}[b.view]
    b.box(r,z-3,z+1,LIGHT,SAND)
    if side:
        f.rect(10,z+3,68,z+5,CREAM)
        return
    y=70 if b.view=="Front" else -84
    b.box((-152,y-1,152,y+1),z+1,z+12,CREAM,LIGHT)
    for j,x in enumerate((-120,-51,16,95)):
        if (floor+j)%3:
            b.box((x,y-5,x+14,y-2),z+11,z+16,GOLD,TRIM)
            shrub(b,x+7,y-3,z+19,5+(floor+j)%3)


def draw(b):
    b.ground((-156,-89,156,85))
    b.shadow(BODY)
    b.layer("ShopfrontFlats",BODY,solid=True)
    b.box(BODY,0,67,LIGHT,CLAY)
    f=Facade(b,BODY)
    if b.view=="Front":
        for i,x in enumerate((4,82,160)):shop(f,x,i)
        f.poly([(250,1),(250,44),(253,51),(260,56),(269,57),(277,52),(282,45),(282,1)],LIGHT,TRIM)
        f.door(254,24,h=48,glass=False)
        f.rect(284,20,293,32,SAND,TRIM)
    else:
        f.door(f.width//2-11,22,h=48,glass=False)
        for x in (8,f.width-32):
            f.rect(x,22,x+21,43,SAND,TRIM)
            for z in (26,30,34,38):f.line(x+3,z,x+18,z,INK)
    for floor in range(4):
        z=68+58*floor
        b.box(BODY,z,z+58,CREAM,CLAY)
        balcony(b,f,z,floor)
    b.box((-153,-79,153,64),295,303,GREEN,FRAME)
    b.roof(BODY,304)
    b.unit((-4,-44,28,-20),306)
    b.box((-124,-63,-94,-39),306,325,SAND,CREAM)
    b.box((-126,-65,-92,-37),324,327,LIGHT,TRIM)
    b.box((72,-18,104,-5),306,312,GOLD,TRIM)
    for x in (79,88,98):shrub(b,x,-12,315,5)


if __name__=="__main__":
    draw_views(__file__,"ShopfrontFlats",draw)
    from window_stock import install_windows
    from window_stock_art import windows
    scene = Path(__file__).resolve().with_name("ShopfrontFlatsFront.tscn")
    install_windows(scene, "ShopfrontFlats", (-141, -35), windows())
