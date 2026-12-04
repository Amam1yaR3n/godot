"""Sea-facing concha workshop with a tile oven and a shell mosaic threshold."""
from math import cos, sin, pi
from pathlib import Path
from types import SimpleNamespace
import sys
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"art_tools"))
from urban_pixel import lettering


def shell(d,cx,y,r,color,groove):
    d.pieslice((cx-r,y-r,cx+r,y+r),180,360,fill=color,outline=groove)
    for a in (212,244,274,306,336):
        d.line((cx,y,cx+round((r-2)*cos(a*pi/180)),y+round((r-2)*sin(a*pi/180))),fill=groove)


def draw():
    im=Image.new("RGBA",(400,259))
    d=ImageDraw.Draw(im)
    ink,cream,clay="#897569","#e6d3b2","#c59785"
    d.rectangle((25,17,373,238),fill=cream,outline=ink)
    for i,y in enumerate(range(88,231,12)):
        for x in range(28-(i%2)*16,371,32):
            l,r=max(28,x),min(370,x+31)
            d.rectangle((l,y,r,y+11),fill=("#d9c29e","#dfc7a4","#dbc3a2")[(x//32+i)%3])
            d.line((l,y+11,r,y+11),fill="#cbb291")
            d.line((r,y+1,r,y+10),fill="#d1b898")
    d.rectangle((27,20,371,88),fill="#e2cdb1")
    d.rectangle((28,84,370,89),fill="#bfa891",outline=ink)
    # The vault and flue belong to the rear wall; bricks follow the mouth of the oven.
    d.rectangle((85,18,107,48),fill=clay,outline=ink)
    d.rectangle((82,39,110,44),fill="#ddba9c",outline="#ab8c78")
    d.pieslice((52,39,140,117),180,360,fill=clay,outline="#a47e70",width=2)
    d.rectangle((52,78,140,93),fill=clay,outline="#a47e70")
    d.pieslice((65,51,127,103),180,360,fill="#d9b398",outline="#a88673")
    center=(96,77)
    for a in range(190,352,20):
        rad=a*pi/180
        d.line((96+round(24*cos(rad)),77+round(19*sin(rad)),96+round(31*cos(rad)),77+round(25*sin(rad))),fill="#ba957e")
    d.pieslice((72,57,120,97),180,360,fill="#806152",outline="#a7846f")
    d.rectangle((72,77,120,82),fill="#806152")
    for x,y in ((81,78),(91,79),(101,77),(111,79)):
        d.polygon([(x-4,y),(x-3,y-4),(x-1,y-3),(x+1,y-8),(x+2,y-4),(x+4,y-3),(x+4,y)],
                  fill="#c48d64")
        d.line((x-1,y-1,x+1,y-4),fill="#e1b477")
    d.rectangle((66,82,126,87),fill="#b1937f",outline=ink)
    d.rectangle((53,88,139,94),fill="#c4a18a",outline="#a38674")
    # High shuttered window gives a level horizon across the workbench.
    d.rectangle((260,40,347,80),fill="#d8c4a6",outline=ink)
    d.rectangle((272,43,335,75),fill="#b4cfc2",outline="#8a9b8c")
    d.rectangle((273,59,334,68),fill="#91b4aa")
    d.polygon([(273,70),(283,68),(298,67),(311,67),(324,64),(334,64),(334,75),(273,75)],fill="#deca9e")
    d.polygon([(314,58),(321,54),(325,55),(329,53),(334,54),(334,59)],fill="#9cafa0")
    for x in (260,336):
        d.rectangle((x,41,x+11,77),fill="#90a99a",outline="#6c897b")
        for y in range(44,76,4):
            d.line((x+2,y,x+9,y-1),fill="#688a7d")
    d.line((270,78,337,78),fill="#ebe0c1")
    d.rounded_rectangle((157,41,234,61),5,fill="#97818a",outline="#786c72")
    d.line((162,58,229,58),fill="#d1b6a2")
    shell(d,174,52,6,"#ddba9b","#af8977")
    lettering(SimpleNamespace(point=lambda x,y:(x,y),pen=d),186,47,"CONCHA","#f1ddba")
    for x in (25,369):
        d.rectangle((x,17,x+4,238),fill="#b99e89",outline=ink)
    d.rectangle((25,17,373,22),fill="#a3b19c",outline=ink)
    for l,r in ((26,245),(308,372)):
        d.rectangle((l,226,r,238),fill="#bda89a",outline=ink)
        d.line((l+1,227,r-1,227),fill="#e2c6aa")
    d.rectangle((246,229,307,238),fill="#c3b199",outline=ink)
    d.line((247,231,306,231),fill="#e6d1ad")
    d.rounded_rectangle((225,199,331,221),6,fill="#d9b5a2",outline="#c59f8c")
    for x in (241,260,279,298,317):
        shell(d,x,214,7,"#ecd0a8","#c29682")
    im.save(HERE/"room.png")


if __name__=="__main__":
    draw()
