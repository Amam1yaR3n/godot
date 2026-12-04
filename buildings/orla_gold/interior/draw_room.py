"""ORLA gold hall with wedding sets, a double-pan balance and a sun over the counter."""
from pathlib import Path
from math import pi,cos,sin
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"jewelry"))
from goldsmith import draw_furnishings
from room_parts import shell,INK,IVORY
from room_scene import write_room

RED="#995954";GILT="#d1a669";OAK="#9a7153";LINEN="#ddc6a4"


def sun(p,x,y,r):
    for i in range(12):
        a=i*pi/6
        p.line((x+round((r+2)*cos(a)),y+round((r+2)*sin(a)),x+round((r+6)*cos(a)),y+round((r+6)*sin(a))),GILT,2)
    p.ellipse((x-r,y-r,x+r,y+r),GILT,"#936b4c")
    p.arc((x-r+2,y-r+2,x+r-2,y+r-2),180,295,"#f6dc9a")


def build():
    size=(402,265);door=203
    im,p=shell(size,door,LINEN,"#be9781","#ab826c",GILT)
    for x in (11,89,180,215,309,379):
        p.rectangle((x,9,x+6,50),"#c8af90",INK);p.line((x+2,11,x+2,48),"#ead9bd")
    p.rounded_rectangle((132,8,260,48),12,"#c09c78","#987f66",2)
    p.rounded_rectangle((138,12,254,45),10,LINEN)
    # Wedge voussoirs read separately from the hammered brass sun.
    for i in range(11):
        a=pi+i*pi/11
        b=a+pi/11
        points=[(197+round(rx*cos(t)),48+round(ry*sin(t))) for rx,ry,t in
                ((62,44,a),(62,44,b),(54,38,b),(54,38,a))]
        p.polygon(points,("#bc8369","#c28d71","#b88169")[i%3],"#9b735c")
    sun(p,197,30,10)
    p.line((191,29,194,29),"#9e774d");p.line((200,29,203,29),"#9e774d")
    p.arc((193,29,200,35),0,160,"#ad7c4b")
    # Red clay skirting and offset fired tiles, carried through the glazed entrance.
    for y in (51,56):
        for x in range(8+(y%2)*9,393,18):
            p.rectangle((x,y,min(x+16,393),y+3),"#c1886c","#ad7d65")
    for j,y in enumerate(range(63,245,15)):
        for i,x in enumerate(range(-18+14*(j%2),394,29)):
            left,right=max(10,x),min(392,x+27)
            if left<right:
                p.rectangle((left,y,right,y+13),("#ba8e77","#bc927c","#c09881")[(i+2*j)%3])
                p.line((left,y,right,y),"#cda58b")

    # Chain sample board and wedding wrapping shelves on the back wall.
    p.rectangle((273,11,351,47),GILT,INK);p.rectangle((276,14,348,44),RED,INK)
    for i in range(6):
        x=280+i*11;p.line([(x,15),(x+1,30),(x+4,35+i%2*3),(x+7,30),(x+8,15)],GILT)
        p.ellipse((x+3,33+i%2*3,x+5,37+i%2*3),"#f7dca2")
    sun(p,door,size[1]-23,3)
    im.save(HERE/'room.png')
    draw_furnishings(HERE)
    cases=[("细金链",["chain","pendant","chain"],140,(59,147),"neck"),
           ("实心金手镯",["bangle"]*3,210,(158,146),"rod"),
           ("婚戒对戒",["ring"]*3,250,(302,143),"box"),
           ("金耳饰",["earring"]*3,125,(57,210),"stand"),
           ("纪念吊坠",["pendant","brooch","pendant"],160,(157,212),"stand"),
           ("婚庆金饰套装",["bangle","pendant","ring"],520,(298,210),"box")]
    write_room(HERE,"OrlaInterior",size,door,[c[:4] for c in cases],(69,83),(365,90),390,1050,restock=600,ceiling=3,clerk_depth=26)
if __name__=="__main__":build()
