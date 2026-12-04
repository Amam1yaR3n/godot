"""ORIEL leather goods and silk boutique, Palma Terrace ground-floor arcade."""
from pathlib import Path

from swing_door import swing_sheet

GREEN, DEEP, BRASS, GOLD = "#385a51", "#394941", "#b29567", "#e7c990"
IVORY, SUEDE, CORDOVAN = "#f5dfae", "#c49875", "#905e53"


def storefront(f, x):
    f.rect(x,0,x+86,61,GREEN,DEEP)
    f.rect(x+2,5,x+61,49,BRASS,DEEP)
    f.rect(x+4,8,x+59,47,"#b7a393","#625c52")
    # A silk scarf threads through a brass rail behind two stepped plinths.
    f.line(x+5,43,x+58,43,GOLD,2)
    f.poly([(x+40,44),(x+48,44),(x+46,36),(x+51,24),
            (x+44,19),(x+41,33),(x+38,36)],"#7c9890",GREEN)
    f.line(x+41,40,x+44,24,"#d8ca9e")
    f.rect(x+6,8,x+33,16,"#d8c5a6","#9d8b73")
    f.line(x+7,15,x+32,15,IVORY)
    f.rect(x+33,8,x+56,12,"#c5b296","#94816b")
    for dx,h,w,leather in ((20,17,9,CORDOVAN),(45,13,7,SUEDE)):
        c=x+dx
        f.poly([(c-5,h+9),(c-4,h+15),(c-2,h+18),(c+2,h+18),
                (c+4,h+15),(c+5,h+9),(c+3,h+9),(c+2,h+14),
                (c-2,h+14),(c-3,h+9)],BRASS,"#715a49")
        f.poly([(c-w+2,h+10),(c+w-2,h+10),(c+w,h+1),
                (c+w-1,h),(c-w,h)],leather,"#6b5047")
        f.line(c-w+2,h+8,c,h+5,"#e2bb92")
        f.line(c,h+5,c+w-2,h+8,"#d7aa82")
        f.line(c,h+4,c,h+7,GOLD,2)
    f.line(x+5,35,x+10,41,"#d8cabc")
    # Recess and threshold remain in view as the door swings inward.
    f.rect(x+62,0,x+85,50,BRASS,DEEP)
    f.rect(x+64,2,x+83,47,"#494c43","#55574a")
    f.rect(x+65,7,x+81,11,"#84705c")
    f.line(x+62,1,x+85,1,IVORY)
    cx,cy=f.point(x+43,59)
    p=f.pen
    p.rounded_rectangle((cx-43,cy-7,cx+43,cy+8),3,BRASS,DEEP)
    p.rounded_rectangle((cx-41,cy-6,cx+41,cy+6),2,GREEN)
    # Foil-stamped fan clasp beside original, broadly tracked engraved letters.
    p.polygon([(cx-34,cy-3),(cx-28,cy-3),(cx-25,cy),
               (cx-31,cy+4),(cx-36,cy)],GOLD)
    p.line((cx-34,cy-2,cx-31,cy+2,cx-28,cy-2),GREEN)
    glyphs=((14,17,17,17,14),(30,17,30,20,18),(14,4,4,4,14),
            (31,16,30,16,31),(16,16,16,16,31))
    for i,rows in enumerate(glyphs):
        for row,mask in enumerate(rows):
            for col in range(5):
                if mask & (16>>col):
                    px,py=cx-20+11*i+2*col,cy-4+2*row
                    p.rectangle((px,py,px+1,py+1),IVORY)


def door(face):
    face.panel(0,0,19,35,BRASS,DEEP)
    face.panel(2,2,17,32,"#839080","#675f50")
    face.line([(3,11),(10,4)],"#bdbe9f",2)
    face.panel(4,25,15,30,GREEN,DEEP)
    face.line([(5,27),(14,27)],BRASS)
    face.line([(15,14),(15,23)],"#654f40",2)
    face.line([(14,14),(14,22)],GOLD)


def draw_leaf():
    swing_sheet((26,50),(2,9),door).save(Path(__file__).parent/"entrance/oriel_leaf.png")
