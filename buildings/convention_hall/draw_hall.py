from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade, VIEWS, LIGHT, CREAM, SAND, INK, TRIM, FRAME, GOLD, corners
from urban_pixel import curtain, shrub

HALL=(-270,-84,222,69)
SERVICE=(214,-80,276,42)
COPING="#e5ccaa"
METAL="#849aa5"
STEEL="#697f8b"


def folds(b):
    faces=[]
    for x in range(-270,222,164):
        faces.extend([(x,x+101,104,160),(x+101,x+164,160,104)])
    faces.sort(key=lambda s:b.project((s[0]+s[1])/2,0)[1])
    for l,r,h,k in faces:
        y=-84 if b.view=='Back' else 69
        b.face([(l,y,100),(r,y,100),(r,y,k),(l,y,h)],"#82979b",FRAME)
        for i in range(1,6):
            u=i/6
            xx=l+(r-l)*u
            b.line([(xx,y,101),(xx,y,h+(k-h)*u-1)],FRAME,2)
        b.face([(l,-88,h),(r,-88,k),(r,74,k),(l,74,h)],METAL if k>h else STEEL,INK)
        for yy in (-64,-34,-4,26,56):
            b.line([(l+1,yy,h),(r-1,yy,k)],"#728997")
        if k>h:
            p=l+62
            def z(xx): return h+(k-h)*(xx-l)/(r-l)+1
            b.face([(p,-53,z(p)),(p+23,-53,z(p+23)),(p+23,20,z(p+23)),(p,20,z(p))],
                   "#b3cccf",FRAME)
            for yy in (-50,-16,18):
                b.line([(p,yy,z(p)),(p+23,yy,z(p+23))],LIGHT,2)
        if b.view in ('Front','Back'):
            near=74 if b.view=='Front' else -88
            b.face([(l,near,h),(r,near,k),(r,near,k-6),(l,near,h-6)],COPING,INK)


def main(b):
    b.layer("ExhibitionHall",HALL,solid=True)
    b.box(HALL,0,101,LIGHT,CREAM)
    f=Facade(b,HALL)
    if b.view=="Front":
        curtain(b,corners(HALL),3,102,27)
        for x in (14,76,334,405):
            f.rect(x,12,x+23,35,CREAM,TRIM)
            f.rect(x+3,18,x+20,28,"#91a699")
            f.line(x+3,15,x+15,15,TRIM)
        for x in (173,196,249,272): f.door(x,23,h=50)
        for x in (115,348):
            f.rect(x,0,x+8,100,"#ae8e6a",TRIM)
        for x in (92,365):
            f.poly([(x,96),(x+19,96),(x+19,50),(x+10,56),(x,50)],LIGHT,TRIM)
            f.poly([(x+3,71),(x+10,84),(x+10,71)],STEEL)
            f.line(x+4,67,x+16,67,STEEL,2)
        f.rect(158,58,314,65,"#bc966f",TRIM)
        f.rect(196,63,274,77,LIGHT,TRIM)
        f.poly([(223,67),(228,67),(231,73),(235,73),(237,67),(248,67),
                (245,65),(223,65)],STEEL)
    elif b.view=="Back":
        for x in (39,175,311):
            f.shutter(x,x+81,69)
            f.rect(x-2,70,x+83,75,SAND,TRIM)
            f.window(x,x+81,82,95,5)
        f.door(441,23,h=49,glass=False)
    else:
        for x in (13,71): f.window(x,x+42,66,91,3)
        f.door(12,22,h=48,glass=False)
    folds(b)


def annex(b):
    b.layer("LoadingOffice",SERVICE,solid=True)
    b.box(SERVICE,0,88,CREAM,SAND)
    f=Facade(b,SERVICE)
    f.door(8,20,h=48,glass=False)
    f.window(7,f.width-7,62,80,3)
    b.roof(SERVICE,88)
    b.unit((231,-60,259,-34),89)


def draw(b):
    b.ground((-279,-90,283,108))
    b.shadow(HALL,SERVICE)
    main(b)
    annex(b)
    if b.view=='Front':
        for i,x in enumerate((-254,110)):
            r=(x,71,x+87,87)
            b.layer("EntryGarden"+str(i),r,solid=True)
            b.box(r,0,10,LIGHT,SAND)
            for dx in range(7,85,10): shrub(b,x+dx,78,14+(dx%3),8)


if __name__=="__main__":
    for view in VIEWS:
        b=Building(view)
        draw(b)
        b.save(HERE,"ConventionHall","")
