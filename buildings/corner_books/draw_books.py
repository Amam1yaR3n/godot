from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade, VIEWS, LIGHT, CREAM, SAND, INK, TRIM, FRAME, GOLD, corners
from urban_pixel import shrub

BASE=(-86,-120,61,58)
UPPER=(-86,-120,61,-16)
BAY=(-86,-16,-9,58)
STAIR=(62,-9,95,85)
INDIGO="#535d74"
WOOD="#886d5c"
TILE="#b47c64"


def shelves(f,x,w,bottom,h):
    f.rect(x,bottom,x+w,bottom+h,INDIGO,INK)
    f.rect(x+3,bottom+4,x+w-3,bottom+h-4,"#776f69",INDIGO)
    tones=("#bd977c","#b7a883","#8e9e94","#bf8875","#b1a299")
    for row in range(3):
        z=bottom+7+row*15
        for j,xx in enumerate(range(x+5,x+w-6,5)):
            height=6+(j*3+row)%5
            f.rect(xx,z,xx+2,z+height,tones[(j+2*row)%5])
            if j%4==2: f.line(xx,z+3,xx+2,z+3,GOLD)
        f.line(x+3,z-1,x+w-3,z-1,WOOD,2)
    for xx in (x+w//3,x+2*w//3): f.line(xx,bottom+2,xx,bottom+h-2,INDIGO,3)


def clay_roof(b,r,z):
    l,t,right,s=r
    ridge_y=t+(s-t)//3
    for far,near,ha,hb in ((t,ridge_y,z,z+13),(ridge_y,s,z+13,z)):
        b.face([(l-2,far,ha),(right+2,far,ha),(right+2,near,hb),(l-2,near,hb)],TILE,INK)
        for y in range(far+5,near,11):
            h=ha+(hb-ha)*(y-far)/(near-far)
            b.line([(l-1,y,h),(right+1,y,h)],"#a36e5b")
            for x in range(l+6,right,15):
                end=min(near,y+10)
                b.line([(x,y,h),(x,end,ha+(hb-ha)*(end-far)/(near-far))],"#c28c70")


def rail(b,l,r,y,z):
    b.rail((l,y),(r,y),z,17)
    for x in range(l,r-12,17):
        b.line([(x+1,y,z+1),(x+15,y,z+9)],INDIGO,2)
        b.line([(x+1,y,z+9),(x+15,y,z+1)],INDIGO,2)


def stair(b):
    for i in (reversed(range(15)) if b.view=="Back" else range(15)):
        y=85-94*i/15
        end=85-94*(i+1)/15
        h,k=i*65/15,(i+1)*65/15
        b.face([(62,y,h),(95,y,h),(95,y,k),(62,y,k)],"#996a58",INK)
        b.face([(62,y,k),(95,y,k),(95,end,k),(62,end,k)],"#c99172",TRIM)
        if b.view=="Side":
            b.face([(95,y,0),(95,y,k),(95,end,k),(95,end,0)],TILE,TRIM)
    b.line([(62,85,7),(62,4,63)],INDIGO,2)
    b.line([(96,85,9),(96,-9,74)],LIGHT,3)
    for i in range(5):
        y=85-i*23.5
        b.line([(96,y,65*i/4),(96,y,65*i/4+10)],INDIGO,2)


def main(b):
    b.ground((-91,-125,100,91))
    b.shadow(BASE)
    sort=BASE if b.view!="Front" else (-86,-121,61,-103)
    b.layer("ReadingRooms",sort)
    b.box(BASE,0,65,LIGHT,CREAM)
    f=Facade(b,BASE)
    if b.view=="Front":
        shelves(f,5,66,3,59)
        f.door(92,23,h=49)
        f.awning(82,132,51,INDIGO)
        f.rect(117,28,135,43,INDIGO,TRIM)
        f.poly([(120,40),(126,38),(132,40),(132,32),(126,31),(120,33)],LIGHT)
    elif b.view=="Back":
        f.door(17,21,h=49,glass=False)
        f.window(69,121,28,56,3)
    else:
        shelves(f,34,72,4,58)
        f.door(130,21,h=47,glass=False)
    b.box(BASE,61,65,LIGHT,SAND)
    for x in range(-3,61,12):
        b.line([(x,-15,65),(x,57,65)],"#c6b29b")

    b.box((61,-19,95,-7),61,65,LIGHT,SAND)
    for r in (UPPER,BAY) if b.view=="Front" else (BAY,UPPER):
        b.box(r,65,127,LIGHT,CREAM)
        f=Facade(b,r)
        if r==BAY and b.view=="Front":
            shelves(f,5,66,67,57)
        elif f.width>30:
            for x in range(7,f.width-26,37):
                f.window(x,x+26,81,115,2,"#737f91")
        clay_roof(b,r,127)
    b.unit((-69,-93,-50,-68),135)
    if b.view=="Front":
        b.solids.extend([("Rear",(-86,-120,61,-103)),("BookWindow",(-86,-103,-9,58)),
                         ("FrontWall",(-9,-25,61,58)),("OutsideRail",(94,-103,98,85)),
                         ("InnerRail",(59,-71,63,85)),("StairBack",(61,-111,97,-104))])
        b.layer("TerraceRail",(-9,-26,61,-23))
        rail(b,-8,59,58,65)
        b.layer("TerraceTable",(7,-69,30,-67))
        b.box((11,12,27,27),77,81,GOLD,WOOD)
        b.line([(19,20,65),(19,20,78)],WOOD,3)
        b.solids.append(("Table",(11,-73,27,-60)))
        b.layer("OutsideStair",(62,-120,95,-103))
        stair(b)
    else:
        b.solids.extend([("Shop",BASE),("Stair",STAIR)])
        b.layer("OutsideStair",STAIR)
        stair(b)


if __name__=="__main__":
    for view in VIEWS:
        b=Building(view)
        main(b)
        b.save(HERE,"CornerBooks","")
