"""Apex Customs and its two operable doors, at game resolution."""
from pathlib import Path
from math import cos,sin,tau
import sys
from PIL import Image,ImageDraw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"art_tools"))
from commercial_pixel import Building, Facade, INK, ORIGIN
from pixel_outline import ink_silhouette
from swing_door import swing_sheet
from urban_pixel import lettering

BODY=(-96,-60,96,46)
NAVY, STEEL, DARK="#6d8391","#aba9a2","#52616a"
MINT, LIGHT, BRICK="#94b2a0","#efdbaf","#b28b74"


def roof(b):
    b.face([(-100,-62,98),(100,-62,98),(100,49,76),(-100,49,76)],STEEL,DARK)
    for x in range(-92,99,16):
        b.line([(x,-62,98),(x,49,76)],"#8d9090",2)
        b.line([(x+1,-62,98),(x+1,49,76)],"#c7c1b3")
    b.box((-90,-58,89,-42),98,112,STEEL,DARK)
    f=Facade(b,(-90,-58,89,-42))
    f.rect(2,100,177,110,"#83a5a0",DARK)
    for x in range(12,173,32):
        f.line(x,101,x+5,108,"#b1c3ae")
        f.line(x+12,100,x+12,110,DARK,2)
    b.line([(-100,49,76),(100,49,76)],DARK,4)
    b.line([(-99,49,78),(99,49,78)],"#d2cabb",2)


def plate(f):
    cx,cy=f.point(144,65)
    p=f.pen
    for a in (-28,26):
        p.rectangle((cx+a,cy-17,cx+a+3,cy-8),STEEL,DARK)
    edges=[(-42,-7),(-37,-12),(37,-12),(42,-7),(42,7),(37,11),(-37,11),(-42,6)]
    p.polygon([(cx+x,cy+y) for x,y in edges],"#495565","#c1b49c")
    for dx,dy,col in ((0,-3,"#f6e0b7"),(2,1,"#c98369")):
        p.polygon([(cx-36+dx,cy+2+dy),(cx-22+dx,cy-5+dy),
                   (cx-27+dx,cy+2+dy),(cx-38+dx,cy+5+dy)],col)
    for i,rows in enumerate(((14,17,31,17,17),(30,17,30,16,16),(31,16,30,16,31),(17,10,4,10,17))):
        for j,mask in enumerate(rows):
            for k in range(5):
                if mask&(16>>k):
                    a,c=cx-17+i*13+k*2+(4-j)//2,cy-8+2*j
                    p.rectangle((a,c,a+1,c+1),"#f6e0b7")
    lettering(f,145,60,"CUSTOMS","#d6c19c")


def wheel_window(f):
    f.rect(104,6,156,49,STEEL,DARK)
    f.rect(107,9,153,46,"#899b94",DARK)
    cx,cy=f.point(120,27)
    p=f.pen
    p.rectangle((cx-11,cy+10,cx+11,cy+13),fill="#b39c81",outline=DARK)
    for radius,color in ((11,DARK),(9,"#d2c4af"),(7,"#5e6a69")):
        p.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),color)
    for i in range(5):
        theta=i*tau/5-tau/4
        p.line((cx,cy,cx+round(7*cos(theta)),cy+round(7*sin(theta))),"#d4c5aa",2)
    p.ellipse((cx-2,cy-2,cx+2,cy+2),"#a59681",DARK)
    f.rect(134,10,135,45,DARK)
    f.rect(136,18,151,20,STEEL,DARK)
    for a in (137,145):
        f.rect(a,22,a+4,34,"#7c7366",DARK)
        for h in (23,27,31):
            f.line(a-1,h,a+5,h+2,"#ce886d",2)


def glazed(s):
    s.panel(0,0,20,36,MINT,"#5c756d")
    s.panel(3,2,17,23,"#839e97",DARK)
    s.line([(4,12),(11,5)],"#bbc9b5",2)
    s.panel(3,26,17,33,"#8fa795","#698574")
    s.line([(4,20),(11,20)],LIGHT,2)


def bay_sheet():
    w,h=80,44
    panel=Image.new("RGBA",(w,h))
    p=ImageDraw.Draw(panel)
    p.rectangle((0,0,w-1,h-1),STEEL,DARK)
    for x in (6,31,56):
        p.rounded_rectangle((x,13,x+17,20),1,"#80a19b",DARK)
        p.line((x+3,18,x+7,14),"#b8cabb")
    for x in (23,39):
        p.polygon([(x,41),(x+26,24),(x+32,24),(x+7,41)],LIGHT)
    for y in range(4,h-1,8):
        p.line((1,y,w-2,y),"#878c8b")
    p.line((1,h-2,w-2,h-2),DARK)
    sheet=Image.new("RGBA",(w*7,h))
    for i in range(7):
        left=round(40*i/6)
        sheet.paste(panel.crop((0,left,w,h)),(w*i,0))
    sheet.save(HERE/"entrance/apex_bay.png")


def service_bay(b):
    # Coordinates are in the same ground plane as the original frontage.
    rear, front = -219, 48
    room = (-87, rear, 1, front)
    b.layer("ServiceFloor", room, -1)
    b.box(room, 0, 1, "#918d7f", "#77776e", "#535952")
    for y in range(rear + 34, front, 43):
        b.line([(-83,y,1),(-4,y,1)], "#807e72")
    for x in (-76,-12):
        b.line([(x,rear+16,1),(x,front-2,1)], "#c8b88d", 2)
    b.line([(-74,rear+22,1),(-13,rear+22,1)], "#d0bc89", 2)
    b.layer("BackWall", (-87,rear-6,1,rear))
    b.box((-87,rear-6,1,rear), 0, 26, STEEL, NAVY, DARK)
    b.line([(-85,rear,7),(-1,rear,7)], DARK)
    for x in (-88,-3):
        b.layer("WallWest" if x < -3 else "WallEast", (x,rear,x+4,front), -1)
        b.box((x,rear,x+4,front), 0, 4, STEEL, NAVY, DARK)
    b.layer("RearRoof", (-91,rear-5,5,-56))
    b.box((-91,rear-5,5,-56), 69, 74, STEEL, NAVY, DARK)
    for x in range(-85,4,16):
        b.line([(x,rear-4,74),(x,-57,74)], "#8d9090", 2)
    b.solids.extend([
        ("WestWall", (-96,rear-6,-83,46)),
        ("Office", (-3,-60,96,46)),
        ("EastWall", (-3,rear-6,1,-60)),
        ("BackWall", (-83,rear-6,-3,rear)),
    ])


def build(name="ApexCustoms", prefix="", wall=NAVY, seam="#617988", roof_art=roof,
          sign_art=plate, display=wheel_window, driveway=None):
    b=Building("Front")
    if driveway is not None:
        # Keep the flush apron in the same native atlas as the storefront.
        canvas = Image.new("RGBA", (640, ORIGIN[1]+driveway.height+44))
        canvas.paste(driveway, (ORIGIN[0]-97, ORIGIN[1]+41))
        b.layers.append(("Driveway", canvas, 0, -2))
    b.ground((-102,-66,102,70))
    b.shadow(BODY)
    service_bay(b)
    b.layer("Workshop",BODY)
    b.box(BODY,0,76,wall,wall)
    f=Facade(b,BODY)
    if seam:
        for x in range(4,192,7):
            f.line(x,3,x,75,seam)
    else:
        for h in range(16,74,12):
            f.line(1,h,191,h,"#af9887")
    f.rect(1,1,191,12,BRICK,"#8d7769")
    for x in range(7,191,15):
        f.line(x,2,x,9,"#c69f84")
    f.rect(10,0,95,60,STEEL,DARK)
    f.rect(12,2,93,57,"#555d59",DARK)
    f.rect(21,12,79,15,BRICK,"#736756")
    for x in (30,62):
        f.rect(x,16,x+10,22,"#8c9690",DARK)
    f.rect(23,3,26,12,"#8b8170")
    f.rect(76,3,79,12,"#8b8170")
    f.line(10,1,95,1,STEEL)
    display(f)
    f.rect(158,0,185,50,MINT,DARK)
    f.rect(161,2,182,47,"#565e55",DARK)
    f.line(163,11,180,11,"#a19077",2)
    f.line(158,1,185,1,LIGHT)
    roof_art(b)
    sign_art(f)
    # The existing fascia and showroom stay visible beside the open cutaway.
    exterior = b.layers[-1][1]
    # Ink the open shutter aperture and the full silhouette before slicing the lift-away roof.
    x,y = ORIGIN
    exterior.paste((0,0,0,0), (x-83,y-17,x-3,y+27))
    ink_silhouette(exterior, INK)
    split = ORIGIN[0] + 3
    b.layer("BayCover", BODY)
    cover = b.layers[-1][1]
    cover.paste(exterior.crop((0, 0, split, exterior.height)), (0, 0))
    exterior.paste((0, 0, 0, 0), (0, 0, split, exterior.height))
    b.instance("ApexEntrance","res://buildings/apex_customs/entrance/ApexDoor.tscn",76,48)
    bay = "ServiceShutter" if prefix else "BayDoor"
    b.instance("BayEntrance",f"res://buildings/apex_customs/entrance/{bay}.tscn",-43,48)
    b.save(HERE,name,prefix,inked_layers={"Workshop","BayCover","Driveway"})
    if prefix:
        return
    swing_sheet((28,51),(2,10),glazed).save(HERE/"entrance/apex_leaf.png")
    bay_sheet()


if __name__=="__main__":
    build()
