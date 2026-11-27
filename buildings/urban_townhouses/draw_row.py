from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from commercial_pixel import draw_views, Facade, LIGHT, CREAM, SAND, GOLD, INK, TRIM, FRAME
from urban_pixel import roof_shell, shrub

WALLS=("#e0c7a3","#ce9b8e","#aab39b","#ca9c7e")
ROOFS=(("#809084","#6e8278"),("#bc8878","#a77465"),
       ("#89998b","#75897e"),("#bd8c73","#ad7d65"))
PROFILES=([(0,0),(.25,18),(.70,18),(1,0)],[(0,0),(.5,26),(1,0)],
          [(0,0),(.35,22),(.65,22),(1,0)],[(0,0),(.55,20),(1,0)])


def sash(f,x,z,shutters):
    if shutters:
        f.rect(x-4,z+1,x+24,z+28,"#8a987e",TRIM)
    f.window(x,x+20,z,z+30,2,"#849da0")
    f.line(x+3,z+15,x+17,z+15,CREAM)
    f.rect(x-2,z-2,x+22,z+1,LIGHT,TRIM)


def house(b,i):
    left=-164+82*i
    rect=(left,-66,left+82,52)
    b.layer("Residence"+str(i+1),rect,solid=True)
    floors=(3,2,3,2)[i]
    top=58*floors
    b.box(rect,0,top,LIGHT,WALLS[i])
    f=Facade(b,rect)
    for floor in range(1,floors):
        z=58*floor
        f.rect(0,z,f.width,z+3,LIGHT,TRIM)
        positions=(11,48) if i>=2 else (f.width//2-10,)
        for x in positions:sash(f,x,z+12,i in (0,3))
    if b.view in ("Front","Back"):
        f.rect(47,2,77,52,LIGHT,TRIM)
        f.door(49,25,h=47,glass=False)
        f.rect(54,27,68,39,"#819492",FRAME)
        f.line(61,27,61,39,CREAM)
        sash(f,13,18,False)
        if i==1:
            f.awning(6,40,50,"#c69380")
        if i==3:
            f.rect(44,49,78,53,ROOFS[i][0],TRIM)
        f.rect(39,33,43,40,GOLD,INK)
    else:
        sash(f,f.width//2-10,18,False)
    palette=ROOFS[i]
    profile=PROFILES[i]
    roof_shell(b,rect,top,profile,[palette[min(k,1)] for k in range(len(profile)-1)],
               along_x=(i==3),seam_step=15)
    if i in (0,3):
        x=left+(14 if i==0 else 63)
        b.box((x,-39,x+9,-29),top+6,top+31,CREAM,SAND)
        b.box((x-1,-40,x+10,-28),top+30,top+33,LIGHT,TRIM)
    if i==2:
        dormer=(left+28,19,left+54,43)
        b.box(dormer,top+8,top+24,LIGHT,CREAM)
        Facade(b,dormer).window(6,20,top+10,top+22,2)
        roof_shell(b,dormer,top+24,[(0,0),(.5,9),(1,0)],palette)


def porch(b,i):
    left=-164+82*i
    patio=(left,53,left+82,80)
    b.layer("Porch"+str(i+1),patio,-1)
    b.box(patio,0,5,CREAM,SAND)
    b.steps((left+42,76,left+80,91),6,3)
    wall=(left+1,75,left+39,79)
    b.layer("PorchRail"+str(i+1),wall)
    b.box(wall,4,11,LIGHT,WALLS[i])
    b.rail((left+3,77),(left+36,77),11,8)
    for x in (left+2,left+37):
        b.box((x-1,73,x+2,80),4,22,LIGHT,CREAM)
    for x in (left+13,left+24):shrub(b,x,69,14,5)
    b.solids.append(("Garden"+str(i+1),(left,62,left+39,80)))


def draw(b):
    b.ground((-168,-71,168,98))
    b.shadow((-164,-66,164,52))
    for i in range(4):
        house(b,i)
        porch(b,i)


if __name__=="__main__":
    draw_views(__file__,"UrbanTownhouses",draw)
