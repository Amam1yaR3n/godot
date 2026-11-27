from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Facade, draw_views, LIGHT, CREAM, SAND, TRIM, INK, FRAME, GLASS, GLINT, CORAL

HALL=(-76,-38,65,52)
IVORY='#eee0c7'
TERRA='#bd846a'


def draw(b):
    b.ground((-82,-127,83,73))
    b.shadow(HALL)
    b.layer('Gallery',HALL,solid=True)
    b.box(HALL,0,119,IVORY,'#e6d5bb')
    f=Facade(b,HALL)
    if b.view=='Front':
        f.window(6,66,5,109,1,'#87a29a')
        f.rect(16,8,56,15,CREAM,TRIM)
        f.poly([(29,16),(24,23),(25,36),(34,49),(23,58),(19,69),(22,80),
                (35,90),(48,93),(56,86),(57,75),(52,64),(40,51),(39,44),
                (47,27),(47,18),(42,16)],TERRA,INK)
        f.poly([(32,51),(26,61),(25,70),(29,77),(45,85),(52,84),(49,76),(41,66)],'#87a29a',TRIM)
        f.poly([(28,17),(28,29),(34,42),(46,58),(56,75),(54,65),(41,47),(40,42),(47,23),(45,17)],CORAL)
        f.door(77,24,h=49); f.window(106,135,12,50,1)
        f.window(75,135,69,104,3)
        f.rect(70,55,138,62,LIGHT,TRIM)
    elif b.view=='Back':
        f.door(24,22,glass=False); f.window(65,126,61,95,3)
        f.rect(61,55,130,62,IVORY,TRIM)
    else:
        f.window(16,63,73,101,2); f.window(21,49,13,44,1)
    b.roof(HALL,119)
    b.box((-76,24,-9,52),120,127,IVORY,CREAM)
    b.unit((34,-23,54,-6),120)
    for i,r in enumerate(((-76,-123,-72,-38),(-75,-124,-26,-120),(14,-124,74,-120))):
        b.layer('CourtWall'+str(i),r,solid=True); b.box(r,0,19,IVORY,SAND)
    r=(68,-120,73,27)
    b.layer('TerracottaScreen',r,solid=True)
    if b.view=='Side':
        f=Facade(b,r)
        for y in range(0,46,11):
            for x in range(0,143,13):
                # Four terracotta webs leave two unpainted triangular apertures per block.
                f.rect(x,y,x+13,y+2,TERRA,TRIM)
                f.rect(x,y+9,x+13,y+11,TERRA,TRIM)
                f.rect(x,y+1,x+2,y+10,TERRA)
                f.poly([(x+1,y+2),(x+5,y+2),(x+12,y+9),(x+8,y+9)],CORAL)
        f.rect(0,44,f.width,47,CREAM,TRIM)
    else: b.box(r,0,47,CREAM,TERRA)
    r=(-65,-112,-39,-105)
    b.layer('StoneBench',r,solid=True)
    for x in (-63,-45): b.box((x,-111,x+3,-106),0,9,CREAM,SAND)
    b.box(r,9,12,IVORY,CREAM)
    for i,x in enumerate((-48,46)):
        r=(x-6,-65,x+6,-53)
        b.layer('CourtyardPlanter'+str(i),r,solid=True)
        b.box(r,0,11,CREAM,SAND)
        px,py=b.project(x,-59,17)
        for dx,dy,k in ((-4,1,6),(4,-1,7),(0,-5,6)):
            b.pen.ellipse((px+dx-k,py+dy-k,px+dx+k,py+dy+k),'#8c9e72',FRAME)


if __name__=='__main__': draw_views(__file__,'ShellGallery',draw)
