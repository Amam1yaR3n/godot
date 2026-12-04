"""Nacre's rounded limestone island plinths and individual pearl mounts."""
from math import cos,sin,pi
from pathlib import Path
import sys
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"jewelry"))
from pearl_displays import draw_furnishings
from room_scene import write_room
from room_parts import shell,INK,IVORY

PEARL="#e6d5bb";SEA="#76978e";PLUM="#805c6f";GOLDEN="#ba9a69"


def fan(p,x,y,r):
    ends=[(round(x+r*cos(a*pi/12)),round(y+r*sin(a*pi/12))) for a in range(13,24)]
    p.polygon([(x-2,y+3),*ends,(x+3,y+3)],PEARL,"#9f8878")
    for tip in ends[1:-1:2]:p.line([(x,y+1),tip],"#be9f8b")
    p.ellipse((x-3,y-1,x+3,y+5),IVORY,"#ad9789")


def build():
    size=(329,303);door=51
    im,p=shell(size,door,"#e1d1bd","#c6c4b8","#aaa99e",PEARL)
    for x in (14,124,201,307):
        p.rectangle((x,8,x+7,50),PEARL,"#a79686")
        p.line((x+2,12,x+2,46),IVORY)
    # Soft travertine relief and fluting pick up the lobes of the centrepiece.
    p.arc((130,1,206,62),180,360,"#c5aa94",3)
    p.arc((133,4,203,59),180,360,"#f0dfc6",2)
    fan(p,168,41,28)
    for x in (14,124,201,307):
        p.rectangle((x-2,7,x+9,12),PEARL,"#af9985")
        p.line((x+3,15,x+3,47),"#f4e1cc")
        p.line((x+6,16,x+6,46),"#c7af99")
    for j,y in enumerate(range(60,282,17)):
        for i,x in enumerate(range(-20+(j%2)*17,321,35)):
            l,r=max(10,x),min(319,x+33)
            if l<r:
                p.rectangle((l,y,r,y+15),("#c9c1b9","#c6c1b8","#cbc5bb")[(i+j*2)%3])
                p.line((l,y,r,y),"#d9cfc2")
                if (i+j)%5==2 and r-l>20:
                    p.line([(l+9,y+11),(l+12,y+10),(l+18,y+10)],"#beb6ae")
    for x in (28,231):
        p.rounded_rectangle((x,12,x+66,47),7,SEA,INK)
        for i in range(3):
            xx=x+4+i*20;p.rectangle((xx,17,xx+17,42),"#a7bfb2","#74958a")
            p.line((xx+2,35,xx+12,23),"#c7d4be")
    im.save(HERE/'room.png')
    draw_furnishings(HERE)
    cases=[("珍珠耳钉",["earring"],220,(63,171)),("单排珠链",["pearls"],320,(261,171)),
           ("多层珠链",["pearls"],620,(165,212)),("母贝胸针",["brooch"],360,(153,141)),
           ("彩石吊坠",["pendant"],480,(90,258)),("绸盒礼品套装",["ring"],570,(244,255))]
    write_room(HERE,"NacreInterior",size,door,cases,(55,87),(288,90),560,1900,restock=1200,ceiling=4,clerk_depth=25)
if __name__=="__main__":build()
