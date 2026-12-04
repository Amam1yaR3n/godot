"""Taven's south-facing watchmaker frontage, drawn at native resolution."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from commercial_pixel import Building, Facade
from swing_door import swing_sheet
from shop_fittings import showcase, till, clerestory

WALNUT, CUT, VENEER = "#715346", "#493e39", "#a17c5f"
BRASS, LIGHT, IVORY = "#c39b60", "#eed09a", "#eaddbd"
VELVET, WINE = "#925b62", "#64454d"
GREEN, GLASS = "#435a51", "#565b58"


def dial(pen, x, y, radius):
    pen.ellipse((x-radius, y-radius, x+radius, y+radius), BRASS, CUT)
    r = radius - 2
    pen.ellipse((x-r, y-r, x+r, y+r), IVORY, "#957e63")
    if radius >= 6:
        for dx, dy in ((0, 1-r), (0, r-1), (1-r, 0), (r-1, 0)):
            pen.point((x+dx, y+dy), WALNUT)
    pen.line([(x-r//2, y-1), (x, y+1), (x+max(1,r//2), y-2)], CUT)


def nameplate(f):
    x, y = f.point(17, 67)
    p = f.pen
    p.rounded_rectangle((x-8,y-9,x+89,y+9), 3, BRASS, CUT)
    p.rounded_rectangle((x-6,y-7,x+87,y+7), 2, GREEN, "#766a50")
    # The crown and bail connect the oversized watch to its case.
    p.ellipse((x+3,y-18,x+12,y-11), outline=BRASS, width=2)
    p.rectangle((x+5,y-12,x+10,y-9), fill=BRASS, outline=CUT)
    dial(p, x+7, y, 11)
    glyphs = ((31,4,4,4,4,4,4), (14,17,17,31,17,17,17),
              (17,17,17,17,10,10,4), (31,16,16,30,16,16,31),
              (17,25,25,21,19,19,17))
    for i, rows in enumerate(glyphs):
        for j, bits in enumerate(rows):
            for k in range(5):
                if bits & (16 >> k):
                    u = x + 22 + 12*i + 2*k
                    p.rectangle((u,y-6+2*j,u+1,y-5+2*j), fill=LIGHT)
    for pin in (x+20, x+83):
        p.point((pin,y), BRASS)


def leaf(s):
    s.panel(0,0,20,36,WALNUT,CUT)
    s.panel(2,2,18,24,BRASS,CUT)
    s.panel(3,3,17,23,"#82968a",GREEN)
    s.line([(4,12),(11,5)],"#a8b6a4",2)
    s.panel(3,27,17,33,VENEER,CUT)
    s.line([(17,20),(17,26)],LIGHT,2)


def build():
    b = Building("Front")
    body = (-140,-174,140,36)
    b.ground((-145,-178,145,56))
    b.shadow(body)
    b.layer("Watchmaker",body,solid=True)
    b.box(body,0,93,"#c4ae91","#decaab",WALNUT)
    f=Facade(b,body)
    for row,h in enumerate(range(6,93,8)):
        f.line(1,h,279,h,"#cbbb9f")
        for x in range(7+9*(row%2),279,20):
            f.line(x,h+1,x,h+7,"#d0bda1")
    f.rect(6,1,274,55,WALNUT,CUT)
    bays=[(10,64,("pocket","watch","watch")), (69,120,("clock","pocket")),
          (160,211,("brooch","chain","rings")), (216,269,("pearl","clock"))]
    for left,right,items in bays:
        showcase(f,left,right,10,50,items,glass=GLASS,trim=VENEER)
        f.rect(left,2,right,8,VENEER,CUT)
        f.line(left+3,6,right-3,6,"#b08a68")
    f.rect(125,0,155,54,VENEER,CUT)
    f.rect(129,2,151,49,"#625a50",CUT)
    till(f,140,7)
    f.line(126,1,153,1,IVORY)
    for x in (5,65,121,155,212,270):
        f.rect(x,1,x+4,52,VENEER,CUT)
        f.rect(x-1,2,x+5,7,WALNUT,CUT)
    f.rect(0,52,280,57,VENEER,CUT)
    sign=Facade(b,body)
    sign.x+=83
    nameplate(sign)
    b.box((-143,-177,143,39),90,95,BRASS,WALNUT,CUT)
    b.face([(-143,39,95),(143,39,95),(132,-111,115),(-132,-111,115)],"#788375","#526157")
    for x in range(-128,141,23):
        b.line([(x,-109,115),(x,36,95)],"#627367")
        b.line([(x-1,-109,115),(x-1,36,95)],"#99a18b")
    for x in (-84,-12,58):
        b.box((x,-61,x+25,-34),111,115,"#a7b9ad",BRASS)
        b.face([(x+2,-59,115),(x+23,-59,115),(x+23,-36,115),(x+2,-36,115)],"#89a8a5",GREEN)
        b.line([(x+12,-58,115),(x+12,-37,115)],BRASS,2)
    clerestory(b,(-102,-173,94,-110),95,33)
    b.box((100,-159,116,-139),95,136,"#d4c1a3","#a27d65",CUT)
    b.box((98,-161,118,-137),136,140,"#b6a691","#8e7a65",CUT)
    b.face([(102,-157,140),(114,-157,140),(114,-141,140),(102,-141,140)],"#625d54")
    b.instance("TavenEntrance","res://buildings/taven/entrance/TavenDoor.tscn",0,38)
    b.save(HERE,"Taven","")
    swing_sheet((26,49),(2,10),leaf).save(HERE/"entrance/taven_leaf.png")


if __name__ == "__main__":
    build()
