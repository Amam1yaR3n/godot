"""TAVEN watchmaker: walnut collectors' cases, enamel hunter and fitted travel casket."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"jewelry"))
from room_parts import shell,INK,IVORY
from room_scene import write_room
from parquet import dress_shell
from cabinets import draw_cases
from service import draw_service
from longcase_clock import draw as draw_longcase

NUT="#82614f";BRONZE="#bb9869";WINE="#82596b";GREEN="#667e70";DARK="#594b47"


def clock(p,x,y):
    p.rounded_rectangle((x-13,y-22,x+13,y+24),5,NUT,INK,2)
    p.arc((x-10,y-21,x+10,y-10),180,350,BRONZE,2)
    p.ellipse((x-9,y-15,x+9,y+3),BRONZE,INK);p.ellipse((x-7,y-13,x+7,y+1),IVORY,DARK)
    p.line([(x-4,y-8),(x,y-6),(x+3,y-11)],DARK)
    p.rectangle((x-6,y+5,x+6,y+20),"#706659",DARK)
    p.line((x,y+5,x,y+15),BRONZE,2);p.ellipse((x-3,y+13,x+3,y+19),BRONZE,DARK)


def build():
    size=(540,330);door=270
    im,p=shell(size,door,"#bca78c","#ac8b74","#947460",BRONZE,True)
    dress_shell(im,door)
    clock(p,404,28)
    draw_longcase().save(HERE/"longcase_clock.png")
    p.rectangle((174,15,354,48),NUT,INK)
    for i in range(8):
        for j in range(3):
            x=176+i*22;y=17+j*10;p.rectangle((x,y,x+19,y+8),"#a08364","#6b5347")
            p.line((x+7,y+3,x+12,y+3),BRONZE,2)
    im.save(HERE/'room.png')
    draw_service(HERE)
    cases=[("古董腕表",["watch","chrono","watch"],440,(79,279),"cushion"),
           ("链式怀表",["pocket","pocket","pocket"],560,(196,279),"stand"),
           ("古董胸针",["brooch","pendant","brooch"],490,(345,279),"box"),
           ("古董珍珠",["pearls","chain","pearls"],430,(464,279),"neck"),
           ("正装腕表",["watch"]*3,510,(79,204),"cushion"),
           ("计时腕表",["chrono"]*3,650,(196,204),"cushion"),
           ("珐琅首饰",["brooch","pendant","earring"],610,(345,204),"tray"),
           ("古董戒指",["ring"]*3,470,(464,204),"box"),
           ("典藏珐琅猎表",["pocket"],1750,(156,125),"dome"),
           ("祖母绿冠饰套匣",["brooch"],2100,(309,125),"casket"),
           ("鉴赏台旅行表匣",["chrono"],1600,(427,125),"casket")]
    draw_cases(HERE)
    write_room(HERE,"TavenInterior",size,door,[c[:4] for c in cases],(60,89),(497,88),850,2600,restock=1500,ceiling=5,
               standing_props=[("longcase_clock",119,82,11)],clerk_depth=28)
if __name__=="__main__":build()
