"""Nacre, the jeweller in Shell Gallery's smaller street window."""
from pathlib import Path
from swing_door import swing_sheet

VELVET, GOLD, PEARL="#6a7470","#c7a67a","#f5e3c4"


def display(f):
    f.rect(77,0,102,50,"#be9f7c","#7f7563")
    f.rect(79,2,100,47,"#63675d","#767768")
    f.line(80,12,99,12,"#a08b70",2)
    f.line(76,1,102,1,PEARL)
    f.rect(104,8,137,49,"#d9c5a3","#897c69")
    f.rect(106,11,135,46,"#a7ada3","#7a887c")
    f.rect(107,12,134,16,"#b1a38e","#93846e")
    # Raised velvet bust with a beaded necklace and a slightly larger centre pearl.
    f.poly([(108,19),(110,25),(113,28),(114,35),(122,35),(123,28),
            (126,25),(128,19),(124,17),(112,17)],VELVET,"#616960")
    f.poly([(113,18),(115,21),(122,21),(124,18)],"#828276")
    for x,h in ((113,31),(114,28),(116,26),(118,25),(120,26),(122,28),(123,31)):
        f.line(x,h,x,h+1,PEARL)
    f.line(118,23,118,25,"#f6e8d0",2)
    f.rect(126,17,133,19,"#98736e","#776762")
    f.poly([(126,20),(126,25),(132,26),(133,20)],"#967d78","#6e6763")
    p=f.pen
    x,y=f.point(130,21)
    p.ellipse((x-2,y-2,x+1,y+1),outline=GOLD)
    p.point((x,y-2),PEARL)
    f.line(107,37,113,44,"#cbd1bd")
    cx,cy=f.point(104,60)
    p.rounded_rectangle((cx-34,cy-8,cx+34,cy+8),2,GOLD,"#8e7965")
    p.rectangle((cx-32,cy-6,cx+32,cy+6),"#516d68")
    # A pearl in an open shell at the left of the engraved wordmark.
    p.arc((cx-30,cy-4,cx-20,cy+5),0,180,GOLD,2)
    p.ellipse((cx-27,cy-3,cx-23,cy+1),PEARL)
    glyphs=((17,25,21,19,17),(14,17,31,17,17),(15,16,16,16,15),(30,17,30,20,18),(31,16,30,16,31))
    for i,rows in enumerate(glyphs):
        for j,mask in enumerate(rows):
            for k in range(5):
                if mask&(16>>k):
                    a,c=cx-16+i*9+k,cy-4+j*2
                    p.line((a,c,a,c+1),PEARL)


def glass(s):
    s.panel(0,0,20,35,"#b59d80","#827762")
    s.panel(2,2,18,31,"#91a69c","#6f8178")
    s.line([(3,15),(12,4)],"#c3cbb5",2)
    s.panel(4,25,16,27,"#93998a","#7c887a")
    s.line([(16,14),(16,23)],GOLD,2)
    s.line([(4,32),(16,32)],"#d3c1a2")


def draw_leaf():
    swing_sheet((27,51),(2,11),glass).save(Path(__file__).parent/"entrance/nacre_leaf.png")
