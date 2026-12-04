"""Sloop Tavern's curved hull, deck seams and brass portholes."""
from pathlib import Path
from types import SimpleNamespace
import sys
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"art_tools"))
from urban_pixel import lettering

OUTLINE=[(17,22),(285,22),(318,33),(347,49),(372,68),(389,91),
         (382,127),(365,161),(337,195),(303,223),(277,236),(17,236)]


def draw():
    im=Image.new("RGBA",(400,259))
    d=ImageDraw.Draw(im)
    ink,bronze="#6c5e5b","#baa081"
    mask=Image.new("L",im.size)
    ImageDraw.Draw(mask).polygon(OUTLINE,fill=255)
    d.rectangle((0,0,399,258),fill="#b19379")
    for k,x in enumerate(range(-200,480,12)):
        d.line((x,236,x+160,76),fill="#9c806d")
        if k%3==0:
            d.line((x+1,236,x+161,76),fill="#c09e7d")
        for y in range(98+k%3*13,234,41):
            xx=x+236-y
            d.line((xx,y,xx+6,y+5),fill="#a08670")
    # Plank rows and ribs sink lower toward the bow; floor planks keep the same bearing.
    for x in range(18,390):
        bend=round(max(0,x-285)*.28 + max(0,x-330)*.41 + max(0,x-365)*.46)
        d.line((x,22+bend,x,84+bend),fill="#777c85")
        for y in range(30,85,9):
            d.point((x,y+bend),fill="#606975")
            d.point((x,y+bend+1),fill="#8a8c90")
        d.line((x,22+bend,x,27+bend),fill=bronze)
        d.line((x,81+bend,x,84+bend),fill="#776b69")
    for x in (21,59,127,246,287,331,363):
        bend=round(max(0,x-285)*.28 + max(0,x-330)*.41)
        d.polygon([(x-3,25+bend),(x+4,25+bend),(x+2,41+bend),(x+1,83+bend),
                   (x-3,83+bend),(x-3,42+bend)],fill="#a58b73",outline=ink)
    for cx in (103,228):
        d.ellipse((cx-12,43,cx+12,67),fill="#bca074",outline=ink)
        d.ellipse((cx-9,46,cx+9,64),fill="#afc5bd",outline="#837965")
        d.chord((cx-7,49,cx+7,62),0,180,fill="#91afa7")
        d.line((cx-6,58,cx+1,58),fill="#d6dac2")
        for dx,dy in ((0,-11),(-11,0),(11,0),(0,11)):
            d.point((cx+dx,55+dy),fill="#e1c698")
    d.rounded_rectangle((149,52,211,65),4,fill="#675e61",outline="#a38b72")
    lettering(SimpleNamespace(point=lambda x,y:(x,y),pen=d),164,56,"THE SLOOP","#ddc396")
    d.line((180,32,180,51),fill="#ddbb83")
    d.polygon([(178,34),(178,46),(165,46)],fill="#d5b17d",outline="#aa8c6d")
    d.polygon([(182,35),(190,45),(182,45)],fill="#ddc294",outline="#aa8c6d")
    d.polygon([(165,48),(193,48),(188,51),(171,51)],fill="#c5a274")
    im.putalpha(mask)
    # Outside edge and low forward bulwark.
    d.line(OUTLINE+[OUTLINE[0]],fill=ink,width=2)
    for left,right in ((18,72),(129,277)):
        d.rectangle((left,225,right,236),fill="#747a83",outline=ink)
        d.line((left+1,226,right-1,226),fill=bronze)
    d.line([(278,229),(303,217),(333,191),(360,160),(376,128),(384,94)],fill=bronze,width=5)
    d.line((18,27,18,225),fill=bronze,width=4)
    d.rectangle((73,231,128,236),fill="#ba9d7d",outline=ink)
    d.line((74,232,127,232),fill="#e2c69b")
    im.save(HERE/"room.png")


if __name__=="__main__":
    draw()
