"""Separate near and far pieces of one fan bar so the bartender stands inside it."""
from math import sin, cos, pi
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    ink,wood,gold="#715852","#9e785e","#d2ad78"
    back=Image.new("RGBA",(106,69))
    d=ImageDraw.Draw(back)
    d.pieslice((4,1,101,58),180,360,fill="#b78578",outline=ink,width=2)
    for angle in range(0,181,20):
        a=angle*pi/180
        d.line((53+round(15*cos(a)),29-round(7*sin(a)),
                53+round(46*cos(a)),29-round(26*sin(a))),fill=gold)
    d.pieslice((34,21,71,37),180,360,fill=wood,outline=gold)
    d.rectangle((7,29,98,64),fill=wood,outline=ink)
    d.rectangle((12,32,93,60),fill="#705e58",outline=ink)
    for j,x in enumerate((17,25,36,45,58,69,80,87)):
        y=45
        c=("#8b9a80","#ca9f73","#b68577")[(j*2)%3]
        h=(8,6,10,7)[j%4]
        d.rectangle((x+2,y-h,x+3,y-h+3),fill=c)
        d.rounded_rectangle((x,y-h+3,x+5,y),1,fill=c,outline="#706954")
        d.line((x+1,y-2,x+4,y-2),fill="#d6c29b")
    d.rectangle((12,46,93,48),fill=gold,outline="#94785d")
    for x in (21,33,45,61,73,85):
        d.line((x,49,x,51),fill="#cccbba")
        d.polygon([(x,51),(x+3,55),(x+2,56),(x-2,56),(x-3,55)],fill="#c2c1ae",outline="#97978a")
    back.save(HERE/"fan_bar_back.png")

    front=Image.new("RGBA",(110,38))
    d=ImageDraw.Draw(front)
    path=[(1,9),(7,10),(16,15),(37,19),(72,19),(94,15),(103,10),(108,9),
          (106,25),(99,30),(86,34),(70,37),(37,37),(21,34),(8,30),(3,25)]
    d.polygon(path,fill="#a57369",outline=ink)
    for x in range(7,105,4):
        y=round(11+10*sin(pi*x/109))
        d.line((x,y,x,y+12),fill="#8d6561")
    for poly in [[(8,16),(21,21),(21,29),(8,24)],[(33,23),(76,23),(76,33),(33,33)],
                 [(88,21),(102,16),(101,25),(88,29)]]:
        d.polygon(poly,fill="#617a70",outline=gold)
    top=[(0,8),(3,3),(9,1),(13,3),(13,6),(21,9),(36,12),(71,12),
         (89,9),(96,6),(96,3),(101,1),(107,3),(109,8),(106,13),
         (94,18),(73,22),(36,22),(15,18),(4,13)]
    d.polygon(top,fill="#c29a78",outline=ink)
    d.line([(2,9),(10,14),(24,18),(38,20),(72,20),(89,17),(101,13),(107,9)],fill="#e4be86")
    front.save(HERE/"fan_bar_front.png")


if __name__=="__main__":
    draw()
