from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from commercial_pixel import draw_views, Facade, LIGHT, CREAM, SAND, GOLD, INK, TRIM, FRAME
from urban_pixel import roof_shell, shrub

WEST=(-153,-132,-83,85)
EAST=(83,-132,153,85)
GALLERY=(-83,-131,83,-61)
TOWER=(-23,-95,23,-47)
TILES=("#c49179","#b17b6a")
GREEN="#8da397"
WOOD="#a17d61"


def wing(b,rect):
    b.layer("WestRooms" if rect==WEST else "EastRooms",rect,solid=True)
    b.box(rect,0,228,LIGHT,CREAM)
    f=Facade(b,rect)
    for floor in range(4):
        z=57*floor
        for i,x in enumerate(range(19,f.width-23,48)):
            f.rect(x-5,z+19,x+29,z+43,GREEN,FRAME)
            f.window(x,x+23,z+16,z+46,2)
            f.line(x+2,z+30,x+21,z+30,CREAM)
            f.rect(x+2,z+12,x+21,z+17,WOOD,TRIM)
            f.rect(x+3,z+17,x+19,z+20,"#89976e")
            for k in range(6,20,5):f.line(x+k,z+20,x+k+1,z+21,LIGHT)
        f.rect(0,z+2,f.width,z+5,LIGHT,TRIM)
    l,t,r,s=rect
    roof_shell(b,(l-2,t-2,r+2,s+2),228,[(0,0),(.5,23),(1,0)],TILES,seam_step=15)
    b.box((l+19,-104,l+27,-95),239,256,LIGHT,CREAM)


def gallery(b):
    b.layer("AccessGalleries",GALLERY,solid=True)
    b.box(GALLERY,0,228,CREAM,"#887a70" if b.view=="Front" else CREAM)
    f=Facade(b,GALLERY)
    for i in range(4):
        z=i*57
        if b.view=="Front":
            for x in (15,53,100,139):
                f.door(x,19,b=z+1,h=45,glass=False)
                f.rect(x-5,z+30,x-2,z+35,GOLD,TRIM)
            if i:
                b.rail((-82,-59),(82,-59),z,12)
        else:
            for x in range(9,f.width-17,35):
                f.window(x,x+18,z+20,z+43,2)
        f.rect(0,z,f.width,z+4,LIGHT,TRIM)
    roof_shell(b,GALLERY,228,[(0,0),(.55,19),(1,0)],TILES,along_x=True,seam_step=20)


def tower(b):
    b.layer("CourtyardStair",TOWER,solid=True)
    b.box(TOWER,0,247,GREEN,"#8fa69c")
    f=Facade(b,TOWER)
    f.door(11,24,h=49,glass=False)
    for i in range(1,4):
        z=57*i
        f.poly([(6,z),(6,z+33),(10,z+40),(18,z+44),(35,z+44),
                (41,z+36),(41,z)],"#706c62",FRAME)
        for k in range(9):
            f.rect(7+k*3,z+2,10+k*3,z+4+k*2,SAND)
            if k%2==0:f.line(9+k*3,z+4+k*2,9+k*3,z+14+k*2,FRAME)
        f.line(8,z+14,36,z+32,LIGHT,2)
    f.window(16,31,219,237,2)
    roof_shell(b,(-25,-97,25,-45),247,[(0,0),(.5,18),(1,0)],("#8aa49a","#718c84"),seam_step=11)


def draw(b):
    b.ground((-159,-139,159,98))
    b.box((-83,-60,83,97),1,2,"#caa38b",TRIM)
    for row,y in enumerate(range(-57,97,16)):
        b.line([(-82,y,2),(82,y,2)],"#bb9481")
        for x in range(-76+row%2*12,82,24):
            b.line([(x,y+1,2),(x,min(y+15,96),2)],"#bc9883")
    b.shadow(WEST,EAST,GALLERY)
    gallery(b)
    wing(b,WEST)
    wing(b,EAST)
    b.merge_disjoint_parts(("WestRooms", "EastRooms"))
    tower(b)
    for x in (-82,31):
        rect=(x,80,x+51,89)
        b.layer("GardenWall"+str(x+100),rect,solid=True)
        b.box(rect,0,15,CREAM,SAND)
        for dx in (7,19,31,43):shrub(b,x+dx,84,16,6)
        b.box((x+1,79,x+6,90),0,22,LIGHT,CREAM)
    for x in (-60,55):
        b.instance("CourtBench"+str(x+80),"res://street_props/StreetBench.tscn",x,-20)


if __name__=="__main__":
    draw_views(__file__,"CourtyardRentals",draw)
