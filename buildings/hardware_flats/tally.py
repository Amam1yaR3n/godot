"""Tally Salvage receiving counter at the street-facing Boatyard Lane hardware shop."""
from pathlib import Path
from swing_door import swing_sheet

STEEL, INK, RUST, OCHRE="#8c9e99","#586b64","#aa7964","#d4b387"


def receiving(p,x,y):
    # The left display continues to sell hardware beside the receiving counter.
    p.rectangle((x-38,y-33,x+2,y-7),STEEL,INK)
    p.rectangle((x-36,y-30,x,y-9),"#76877e",INK)
    p.rectangle((x-34,y-15,x-1,y-11),OCHRE,INK)
    # Brass pan scale and tagged wooden transit box on the receiving counter.
    p.rectangle((x-31,y-18,x-18,y-15),"#a49373",INK)
    p.line((x-25,y-18,x-25,y-24),OCHRE,2)
    p.polygon([(x-32,y-25),(x-18,y-25),(x-21,y-22),(x-29,y-22)],"#bdad87",INK)
    p.rectangle((x-15,y-24,x-2,y-16),RUST,INK)
    p.line((x-13,y-22,x-4,y-18),OCHRE)
    p.rectangle((x-7,y-23,x-3,y-21),"#e2ca9c")
    p.rectangle((x+6,y-40,x+31,y),OCHRE,INK)
    p.rectangle((x+9,y-38,x+28,y-2),"#536357",INK)
    p.line((x+10,y-13,x+27,y-13),"#aa9275",2)
    p.line((x+6,y,x+31,y),"#dfcaa1")
    # Chamfered sign with four tally strokes crossed by the fifth.
    p.polygon([(x-38,y-58),(x-34,y-62),(x+25,y-62),(x+30,y-57),
               (x+30,y-43),(x-38,y-43)],"#647565",INK)
    for dx in (-34,-31,-28,-25):p.line((x+dx,y-55,x+dx,y-48),OCHRE)
    p.line((x-36,y-49,x-23,y-54),"#ecd09d",2)
    letters=((31,4,4,4,4),(14,17,31,17,17),(16,16,16,16,31),(16,16,16,16,31),(17,10,4,4,4))
    for i,rows in enumerate(letters):
        for j,row in enumerate(rows):
            for k in range(5):
                if row&(16>>k):
                    a,c=x-18+i*9+k,y-60+j*2
                    p.line((a,c,a,c+1),"#f1d8a9")
    small=((3,4,2,1,6),(2,5,7,5,5),(4,4,4,4,7),(5,5,5,5,2),(2,5,7,5,5),(3,4,5,5,3),(7,4,6,4,7))
    for i,rows in enumerate(small):
        for j,row in enumerate(rows):
            for k in range(3):
                if row&(4>>k):p.point((x-12+i*4+k,y-49+j),"#dab98e")


def door(s):
    s.panel(0,0,19,35,"#879783",INK)
    s.panel(2,3,17,17,"#879f99","#5d766d")
    s.line([(3,10),(9,4)],"#b2c0a8")
    for y in (22,26,30):
        s.line([(3,y),(16,y)],"#697e70")
    s.line([(15,18),(15,24)],OCHRE,2)


def draw_leaf():
    swing_sheet((26,51),(2,10),door).save(Path(__file__).parent/"entrance/tally_leaf.png")
