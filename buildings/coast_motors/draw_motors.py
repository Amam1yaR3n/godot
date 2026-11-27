from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Facade, draw_views, corners, LIGHT, CREAM, TRIM, INK, FRAME, GLINT

HALL=(-132,-68,115,70)
PORT=(115,-65,211,69)
METAL='#819297'
DARK='#55686e'
CORAL_PAINT={'#8b9ea7':'#cb8b72','#acbabe':'#e0ad8f','#677e89':'#b67868','#52636d':'#956f63'}


def draw(b):
    b.ground((-140,-101,220,100))
    b.shadow(HALL,PORT)
    for x in (143,189): b.line([(x,-75,1),(x,78,1)],CREAM,2)
    b.layer('Showroom',HALL)
    b.solids.extend([('SalesFloor',(-132,-22,115,70)),('WestWall',(-132,-68,-126,-22)),
                     ('ServicePier',(-40,-68,-20,-22)),('Workshop',(66,-68,115,-22))])
    b.box(HALL,0,81,LIGHT,METAL)
    f=Facade(b,HALL)
    if b.view=='Front':
        f.rect(6,4,173,69,'#637c7c',DARK)
        f.rect(8,6,171,19,'#b5b8a4')
        for x,heading,paint in ((-84,0,CORAL_PAINT),(-7,7,None)):
            b.box((x-32,42,x+32,68),4,6,'#cabea5',TRIM)
            b.parked_car(x,54,27,heading,paint)
        f.line(88,5,88,69,DARK,2)
        for x in (14,101,151): f.line(x,52,x+10,64,GLINT,2)
        f.door(181,27,h=55); f.door(208,27,h=55)
        for x in (28,110): f.line(x,63,x+24,63,LIGHT,2)
    elif b.view=='Back':
        for l,r in ((50,134),(156,240)):
            f.rect(l,0,r,56,DARK,INK)
            f.rect(l+4,1,r-4,44,'#5e706c')
            f.shutter(l,r,14,b=45)
            for x in (l+2,r-3): f.rect(x,2,x+2,19,'#caab7b')
        f.door(10,23,glass=False)
    else:
        f.window(8,73,11,59,3); f.door(88,24,glass=False)
    b.roof(HALL,81)
    for x in (-97,-62): b.unit((x,-49,x+25,-27),83)
    if b.view=='Front':
        f.rect(172,71,236,85,DARK,TRIM)
        f.poly([(191,76),(194,81),(208,81),(212,77),(216,75),(216,73),(188,73),(188,75)],CREAM)
        for x in (194,211): f.rect(x,72,x+2,74,DARK)
    # Separate pillars and roof let the playable car pass along the entire bay.
    for i,(x,y) in enumerate(corners((119,-61,205,65))):
        r=(x-2,y-2,x+2,y+2)
        b.layer('CanopyPost'+str(i),r,solid=True)
        b.box(r,0,69,METAL,DARK)
        b.box((x-3,y-3,x+3,y+3),0,8,LIGHT,TRIM)
    b.layer('HandoverRoof',PORT)
    b.box(PORT,69,75,LIGHT,CREAM)
    b.face([(*p,75) for p in corners((118,-61,207,66))],'#d7cbb8',TRIM)


if __name__=='__main__': draw_views(__file__,'CoastMotors',draw)
