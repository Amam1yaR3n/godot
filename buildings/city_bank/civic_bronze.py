"""City Bank's gilded nameplate and paired bronze entrance doors."""
from pathlib import Path
from swing_door import swing_sheet

BRONZE, GOLD, EDGE="#9b8968","#d8ba85","#675f53"


def inscription(f):
    cx,cy=f.point(142,73)
    p=f.pen
    p.rectangle((cx-52,cy-7,cx+52,cy+6),"#caaf86",EDGE)
    p.rectangle((cx-50,cy-6,cx+50,cy+5),"#536778")
    letters={"C":(15,16,16,16,15),"I":(14,4,4,4,14),"T":(31,4,4,4,4),
             "Y":(17,10,4,4,4),"B":(30,17,30,17,30),"A":(14,17,31,17,17),
             "N":(17,25,21,19,17),"K":(17,18,28,18,17)}
    x=cx-48
    for ch in "CITY BANK":
        if ch==" ":
            x+=4
            continue
        for j,mask in enumerate(letters[ch]):
            for k in range(5):
                if mask&(16>>k):
                    a,c=x+2*k,cy-5+j*2
                    p.rectangle((a,c,a+1,c+1),"#f2dba8")
        x+=12


def leaf(s):
    s.panel(0,0,19,35,"#8d8269",EDGE)
    s.panel(2,2,17,21,"#768279",BRONZE)
    s.panel(4,4,15,19,"#7c8980","#a89571")
    s.line([(5,12),(10,6)],"#aab1a1")
    s.panel(2,23,17,32,"#8a8065","#b29a73")
    s.line([(4,30),(15,30)],BRONZE)
    s.panel(15,14,18,24,"#bca373",EDGE)
    s.line([(16,15),(16,22)],"#ead09b",2)


def draw_leaf():
    size=(46,50)
    sheet=swing_sheet(size,(2,10),leaf)
    sheet.alpha_composite(swing_sheet(size,(42,10),leaf,right_hinge=True))
    sheet.save(Path(__file__).parent/"entrance/bronze_leaf.png")
