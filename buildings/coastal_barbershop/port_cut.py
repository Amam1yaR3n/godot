"""Port Cut's enamel sign and glazed timber door."""
from pathlib import Path

from swing_door import swing_sheet


def enamel(p, x, y):
    p.rounded_rectangle((x-28,y-7,x+28,y+7),2,"#ae936e","#706650")
    p.rounded_rectangle((x-27,y-6,x+27,y+6),2,"#426765")
    p.line((x-23,y+5,x+23,y+5),"#ba9d77")
    letters = {"P":(14,9,14,8,8),"O":(6,9,9,9,6),"R":(14,9,14,10,9),
               "T":(7,2,2,2,2),"C":(7,8,8,8,7),"U":(9,9,9,9,6)}
    start=x-23
    for letter in "PORT CUT":
        if letter == " ":
            start+=4
            continue
        for row,mask in enumerate(letters[letter]):
            for col in range(4):
                if mask & (8>>col):
                    px,py=start+col,y-4+row*2
                    p.line((px,py,px,py+1),"#f5e3b9")
        start+=6


def door(face):
    face.panel(0,0,19,36,"#779185","#485d55")
    face.panel(2,2,17,24,"#748e86","#4e665e")
    face.line([(3,11),(9,5)],"#b3c0ab",2)
    # The small brass scissors decal and the fielded lower panel stay on the leaf.
    face.line([(6,18),(12,13)],"#e1c391")
    face.line([(6,14),(12,18)],"#e1c391")
    face.panel(2,27,17,34,"#698275","#52685e")
    face.line([(3,33),(16,33)],"#a1ad94")
    face.line([(16,17),(16,24)],"#e2c28e",2)


def draw_leaf():
    swing_sheet((26,51),(2,10),door).save(Path(__file__).parent/"entrance/port_cut_leaf.png")
