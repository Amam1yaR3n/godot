"""SEAM, the denim and everyday clothing tenant at the west end of Palm Arcade."""
from pathlib import Path

from swing_door import swing_sheet

NAVY, INDIGO, THREAD = "#465b68","#698399","#e4bc83"


def display(f, start):
    f.rect(start,6,start+42,47,"#d9c8a9","#796e60")
    f.rect(start+2,9,start+40,44,"#87a09a","#5f7978")
    for x in (start+12,start+30):
        f.rect(x-4,10,x+4,12,"#cbbba0","#958772")
        f.line(x,12,x,21,"#a59b86",2)
    x=start+11
    f.rect(x-1,31,x+2,36,THREAD)
    f.poly([(x-3,33),(x-8,30),(x-9,25),(x-6,24),(x-4,27),(x-4,18),
            (x+5,18),(x+5,26),(x+7,23),(x+10,26),(x+7,31),(x+3,33)],INDIGO,NAVY)
    f.line(x+1,31,x+1,19,THREAD)
    f.line(x-4,25,x-1,25,"#bac1a8")
    x=start+30
    f.poly([(x-5,32),(x+5,32),(x+6,17),(x+2,17),(x,24),(x-2,17),(x-6,17)],"#bb9174","#886c59")
    f.line(x-4,30,x+4,30,"#e5c9a0")
    f.line(start+2,35,start+8,41,"#b0c8b7")
    # The display continues visually into the recessed doorway.
    f.rect(start+43,0,start+67,49,"#b29a7e","#6d6458")
    f.rect(start+45,2,start+65,46,"#4f6057","#6c7464")
    f.rect(start+46,16,start+64,19,"#ac9474")
    f.line(start+43,1,start+67,1,"#ead4af")


def fascia(b,f):
    x,y=f.point(40,58)
    p=b.pen
    p.rounded_rectangle((x-36,y-9,x+36,y+9),3,"#b18e63","#6b6153")
    p.rounded_rectangle((x-35,y-8,x+35,y+7),2,NAVY)
    # Button and stitched seam at the hem of a branded denim patch.
    for dx in (-31,29):
        p.rectangle((x+dx,y-5,x+dx+1,y-4),THREAD)
    for dx in range(-28,29,5):
        p.line((x+dx,y+5,x+dx+2,y+5),"#c3a575")
    glyphs=[(15,16,14,1,30),(31,16,30,16,31),(14,17,31,17,17),(17,27,21,17,17)]
    for i,rows in enumerate(glyphs):
        for j,row in enumerate(rows):
            for k in range(5):
                if row & (16>>k):
                    a=x-23+i*12+k*2
                    c=y-6+j*2
                    p.rectangle((a,c,a+1,c+1),"#f5e3bc")


def door(face):
    face.panel(0,0,19,34,"#ad9274","#716758")
    face.panel(2,2,17,26,"#8b9f99","#596f6d")
    face.line([(3,11),(9,4)],"#bdc9b7",2)
    face.panel(3,17,12,22,NAVY,"#6b776d")
    face.line([(5,19),(10,19)],THREAD)
    face.panel(2,29,17,32,INDIGO,NAVY)
    face.line([(15,18),(15,25)],"#e9cfa3",2)


def draw_leaf():
    swing_sheet((27,50),(2,11),door).save(Path(__file__).parent/"entrance/seam_leaf.png")
