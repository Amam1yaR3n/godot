"""SNAP phone cases and charging accessories in Coral Corner's east bay."""
from pathlib import Path
from swing_door import swing_sheet


def storefront(f,l):
    slate,bronze="#526a70","#a58a72"
    f.rect(l,0,l+21,46,bronze,slate)
    f.rect(l+2,2,l+19,43,"#505d56","#626e61")
    f.rect(l+3,13,l+18,16,"#a79274")
    f.line(l,1,l+21,1,"#e6d0af")
    f.rect(l+22,5,l+45,45,"#ded0b4",slate)
    f.rect(l+24,8,l+43,42,"#919d92","#657770")
    p=f.pen
    for dx,tone in ((28,"#be9176"),(37,"#8c828d")):
        x,y=f.point(l+dx,35)
        p.line((x,y-2,x,y),slate)
        p.rounded_rectangle((x-3,y,x+3,y+9),2,tone,slate)
        p.rectangle((x-2,y+1,x-1,y+2),"#d2c0a6")
        p.point((x-2,y+1),"#645f5c")
    x,y=f.point(l+33,18)
    p.line((x-6,y+3,x-6,y-2,x-4,y-4,x+1,y-4,x+3,y-1,
            x+3,y+2,x+1,y+3,x-2,y+3,x-3,y+2),"#e8d8b9")
    p.rectangle((x+5,y-1,x+8,y+4),"#d7c8ae",slate)
    f.line(l+24,10,l+43,10,bronze,2)


def plate(f,l):
    # Mounted on brackets over the first-floor balcony rim, above the door swing.
    p=f.pen
    cx,cy=f.point(l+23,65)
    for dx in (-17,17):
        p.line((cx+dx,cy-8,cx+dx,cy), "#746c60",2)
    p.rounded_rectangle((cx-24,cy-6,cx+24,cy+6),2,"#bd826f","#825e56")
    p.rectangle((cx-22,cy-5,cx+22,cy+5),"#795e68")
    for i,rows in enumerate(((15,16,14,1,30),(17,25,21,19,17),(14,17,31,17,17),(30,17,30,16,16))):
        for j,mask in enumerate(rows):
            for k in range(5):
                if mask & (16>>k):
                    a,b=cx-21+i*11+k*2,cy-4+j*2
                    p.rectangle((a,b,a+1,b+1),"#f5dab9")


def leaf(s):
    s.panel(0,0,16,32,"#af927b","#596f6a")
    s.panel(2,2,14,28,"#839d94","#677b72")
    s.line([(3,10),(8,4)],"#bfccb4")
    s.panel(4,16,10,22,"#957a83","#736572")
    s.line([(6,18),(8,18)],"#efccaa")
    s.line([(13,17),(13,24)],"#e0c6a0",2)


def draw_leaf():
    swing_sheet((23,47),(2,9),leaf).save(Path(__file__).parent/"entrance/snap_leaf.png")
