"""HUE AUTO body and paint, branded fascia and the colour-matching office."""
from pathlib import Path
from swing_door import swing_sheet

BORDER, RED, LIGHT = "#81584b","#a96957","#f4dfb4"
SWATCH=("#ba8067","#ceb17e","#87a192","#758d9d")


def sign(p,cx,cy):
    p.rounded_rectangle((cx-39,cy-8,cx+39,cy+8),3,RED,BORDER)
    # Four offset colour chips distinguish the paint shop from a general garage.
    for i,col in enumerate(SWATCH):
        x,y=cx-35+i*2,cy-4+i
        p.polygon([(x,y),(x+5,y-1),(x+7,y+5),(x+2,y+6)],col,BORDER)
    letters={"H":(17,17,31,17,17),"U":(17,17,17,17,14),"E":(31,16,30,16,31),
             "A":(14,17,31,17,17),"T":(31,4,4,4,4),"O":(14,17,17,17,14)}
    x=cx-19
    for ch in "HUE AUTO":
        if ch==" ":
            x+=3
            continue
        for j,row in enumerate(letters[ch]):
            for k in range(5):
                if row & (16>>k):
                    a,b=x+k,cy-4+j*2
                    p.line((a,b,a,b+1),LIGHT)
        x+=8
    for dx in (-36,36):
        p.point((cx+dx,cy+5),"#e3c398")


def counter(p,x,b):
    p.rectangle((x,b-18,x+29,b-14),fill="#a58e74",outline="#746c5b")
    for i,c in enumerate(SWATCH):
        a=x+2+7*i
        p.rectangle((a,b-25,a+5,b-19),fill=c,outline="#68695c")
        p.line((a,b-26,a+5,b-26),"#d4c8aa")
        p.line((a+1,b-22,a+3,b-22),"#e9d9b7")


def jamb(p,cx,b):
    p.rectangle((cx-11,b-39,cx+11,b),fill="#a3ae9e",outline="#5e6d65")
    p.rectangle((cx-9,b-37,cx+9,b-2),fill="#586153",outline="#687360")
    p.line((cx-8,b-12,cx+8,b-12),"#9e896e",2)
    p.line((cx-11,b,cx+11,b),"#dac7a4")


def steel(s):
    s.panel(0,0,18,34,"#72908b","#4f6864")
    s.panel(2,2,16,21,"#8aaba5","#536f6e")
    s.line([(3,10),(9,4)],"#bccab3",2)
    s.panel(3,24,15,31,"#7e9285","#5d7166")
    s.line([(3,31),(15,31)],"#a4b29d")
    s.line([(14,17),(14,24)],LIGHT,2)


def draw_leaf():
    swing_sheet((26,49),(2,9),steel).save(Path(__file__).parent/"entrance/hue_leaf.png")
