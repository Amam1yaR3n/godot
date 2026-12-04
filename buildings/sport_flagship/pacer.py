"""PACER's track-lane wordmark, running shoes and steel-framed shop door."""
from pathlib import Path

from swing_door import swing_sheet

CREAM, CLAY, SLATE = "#f3dfbe", "#c98765", "#545d5b"


def wordmark(f):
    x,y=f.point(176,84)
    p=f.pen
    p.rounded_rectangle((x-31,y-15,x+31,y+14),3,SLATE,"#765d50")
    # Three offset lanes form a wing pointing in the direction of a runner.
    for i in range(3):
        a=x-15+i*9
        p.polygon([(a-5,y-6),(a+1,y-6),(a+8,y-12),(a+4,y-12)],CREAM)
    letters=((30,17,30,16,16),(14,17,31,17,17),(15,16,16,16,15),
             (31,16,30,16,31),(30,17,30,20,18))
    for i,rows in enumerate(letters):
        for j,row in enumerate(rows):
            for k in range(5):
                if row & (16>>k):
                    a,b=x-27+i*11+k*2,y-2+j*2
                    p.rectangle((a,b,a+1,b+1),CREAM)
    p.line((x-23,y+10,x+24,y+10),CLAY)


def shoes(f):
    for x,h,color in ((26,27,"#c8876c"),(45,34,"#95a597"),(28,77,"#d8bd92")):
        f.rect(x-7,h-3,x+8,h-1,"#b7a58b","#867661")
        f.poly([(x-6,h),(x-6,h+7),(x-3,h+6),(x-1,h+8),
                (x+3,h+4),(x+7,h+3),(x+8,h+1),(x+7,h)],color,SLATE)
        f.line(x-5,h+1,x+7,h+1,CREAM)
        f.line(x-1,h+4,x+1,h+5,CREAM)


def entry(f):
    f.rect(159,0,192,54,SLATE,"#615a50")
    f.rect(162,1,189,51,"#a69179","#746655")
    f.rect(164,3,187,48,"#4f5149")
    f.line(165,20,185,20,"#9b8970",2)
    f.line(165,15,185,15,"#786d5d")
    f.line(159,1,192,1,CREAM)


def steel(face):
    face.panel(0,0,23,37,SLATE,"#464d49")
    face.panel(2,2,21,32,"#889990","#646e65")
    face.line([(3,13),(12,4)],"#c2c7ae",2)
    face.panel(2,21,21,23,CLAY,SLATE)
    face.line([(18,13),(18,25)],"#47534d",3)
    face.line([(18,14),(18,24)],CREAM)
    face.panel(2,33,21,35,"#97978b","#797e73")


def draw_leaf():
    swing_sheet((30,52),(2,11),steel).save(Path(__file__).parent/"entrance/pacer_leaf.png")
