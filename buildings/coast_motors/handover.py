"""Coast Motors vehicle handover lane and glazed receiving-office doors."""
from pathlib import Path
from swing_door import swing_sheet
from urban_pixel import lettering

BLUE, DARK, CREAM, JADE="#627c84","#475e62","#f3dfb4","#8fada1"


def office(f):
    f.rect(179,0,237,55,BLUE,DARK)
    f.rect(182,1,234,52,"#656e60","#5b635c")
    f.rect(183,13,233,16,"#ac9176")
    for x in (185,219):
        f.rect(x,17,x+8,22,CREAM,"#8a806e")
    f.line(179,1,237,1,"#e0c7a3")


def trade_sign(b,f):
    cx,cy=f.point(202,79)
    p=b.pen
    p.rounded_rectangle((cx-35,cy-10,cx+35,cy+10),3,"#a99c81",DARK)
    p.rounded_rectangle((cx-33,cy-9,cx+33,cy+8),2,BLUE,DARK)
    # Small key on the left and an enamel wordmark on the original mount.
    p.ellipse((cx-29,cy-6,cx-21,cy+2),outline=CREAM,width=2)
    p.line((cx-23,cy,cx-17,cy+6,cx-15,cy+4),CREAM,2)
    for i,rows in enumerate(((15,16,16,16,15),(14,17,17,17,14),(14,17,31,17,17),
                             (15,16,14,1,30),(31,4,4,4,4))):
        for j,mask in enumerate(rows):
            for k in range(5):
                if mask&(16>>k):
                    a,c=cx-12+i*8+k,cy-7+j*2
                    p.line((a,c,a,c+1),CREAM)
    lettering(f,195,75,"MOTORS","#e1c394")


def canopy(b):
    cx,cy=b.project(162,70,70)
    p=b.pen
    # Sign is hung above the lane, between the fascia corners and the rear posts.
    p.rounded_rectangle((cx-35,cy-6,cx+35,cy+7),2,BLUE,DARK)
    p.line((cx-31,cy+1,cx-27,cy+4,cx-23,cy+1),CREAM,2)
    glyphs={"D":(30,17,17,17,30),"R":(30,17,30,20,18),"O":(14,17,17,17,14),
            "P":(30,17,30,16,16),"F":(31,16,30,16,16)," ":(0,0,0,0,0)}
    for i,ch in enumerate("DROP OFF"):
        for j,row in enumerate(glyphs[ch]):
            for k in range(5):
                if row&(16>>k):
                    a,c=cx-19+i*6+k,cy-4+j*2
                    p.line((a,c,a,c+1),"#f6e5c5")


def glass(s):
    s.panel(0,0,25,39,BLUE,DARK)
    s.panel(2,2,23,34,"#809991","#587174")
    s.line([(3,12),(11,4)],"#bcc8b4",2)
    s.panel(2,21,23,23,JADE,DARK)
    s.line([(21,14),(21,25)],CREAM,2)


def draw_leaf():
    size=(57,55)
    left=swing_sheet(size,(2,11),glass)
    right=swing_sheet(size,(53,11),glass,right_hinge=True)
    left.alpha_composite(right)
    left.save(Path(__file__).parent/"entrance/receiving_leaf.png")
