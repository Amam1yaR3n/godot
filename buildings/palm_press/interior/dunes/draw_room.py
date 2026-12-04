"""Chamfered dune pavilion and its planted sand court, drawn at game scale."""
from pathlib import Path
from types import SimpleNamespace
import sys
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[3]/"art_tools"))
from urban_pixel import lettering

MINT, INK, CREAM, SAND = "#80998a","#5c7266","#ebd9b4","#d8c7a6"
FLOOR = [(16,112),(68,65),(329,65),(383,112),(383,231),(16,231)]


def window(d,x):
    d.rectangle((x,23,x+55,59),fill="#c3ab85",outline="#8a795f")
    d.rectangle((x+3,26,x+52,55),fill="#b2c8bc",outline="#8c9e8e")
    d.polygon([(x+4,48),(x+11,44),(x+18,45),(x+27,49),(x+41,44),(x+51,43),(x+51,54),(x+4,54)],fill="#c9bc98")
    d.polygon([(x+4,51),(x+16,47),(x+27,48),(x+39,51),(x+51,50),(x+51,54),(x+4,54)],fill="#ddcda7")
    for y in (27,30,33,36):
        d.line((x+3,y,x+52,y),fill="#9a886c")
    for dx in (10,45):
        d.line((x+dx,25,x+dx,37),fill="#86765f")
    d.line((x+49,34,x+49,43),fill="#958870")
    d.rectangle((x-1,55,x+56,59),fill="#c6b08a",outline="#9b876b")
    d.line((x,56,x+55,56),fill="#e0cba4")


def oats(d,x,y,lean):
    for dx,ht in ((-5,9),(-2,13),(3,11),(6,7)):
        d.line([(x,y),(x+dx//2,y-ht//2),(x+dx+lean,y-ht)],fill="#798771")
    for dx,ht in ((-2,19),(3,17),(6,14)):
        end=x+dx+lean
        d.line([(x,y),(x+dx//2,y-ht//2),(end,y-ht)],fill="#968e6c")
        d.line((end,y-ht,end+2,y-ht-2),fill="#ae9568",width=2)
        d.point((end+1,y-ht-2),fill="#d7bc82")


def draw():
    im=Image.new("RGBA",(400,259))
    d=ImageDraw.Draw(im)
    outline=[(11,60),(65,8),(332,8),(388,60),(388,241),(11,241)]
    d.polygon(outline,fill="#d9c7a4",outline=INK,width=2)
    cornice=[(13,62),(66,11),(331,11),(385,62)]
    d.line(cornice,fill=MINT,width=5)
    d.line(cornice,fill="#a3b39b")
    skirting=[(15,112),(68,65),(329,65),(384,112)]
    d.line(skirting,fill=MINT,width=9)
    d.line(skirting,fill="#9daf98",width=2)
    window(d,88);window(d,256)
    d.pieslice((163,20,235,79),180,360,fill="#526e64",outline="#b19e7b",width=2)
    d.line((164,50,234,50),fill="#af9c76")
    for delta,h in [(-13,5),(-8,9),(0,12),(8,9),(13,5)]:
        d.line((199,37,199+delta,37-h),fill="#d3b883")
    lettering(SimpleNamespace(pen=d,point=lambda x,y:(x,y)),173,41,"PALM PRESS",CREAM)
    ground=Image.new("RGBA",im.size,(225,214,185,255))
    g=ImageDraw.Draw(ground)
    for end in (-180,13,81,176,252,344,461,629):
        g.polygon([(288,230),(end,65),(end+13,65)],fill="#c5cbb1")
    for y in range(68,232,14):
        g.line((14,y,386,y),fill="#d2c9ad")
    for x in range(16,385,24):
        g.line((x,65,x,231),fill="#d7cfb2")
    mask=Image.new("1",im.size)
    ImageDraw.Draw(mask).polygon(FLOOR,fill=1)
    im.paste(ground,(0,0),mask)
    # A low, elliptical limestone curb with an uninterrupted dark inner edge.
    d.ellipse((173,123,262,170),fill="#b0a389",outline="#938773")
    d.ellipse((172,119,261,166),fill="#d5c5a6",outline="#978c77")
    d.ellipse((177,124,256,159),fill="#ad9b7c",outline="#a39175")
    d.ellipse((179,127,254,158),fill="#ddc49a")
    for x,y in ((185,144),(198,151),(220,149),(235,138),(207,137)):
        d.line((x,y,x+4,y-1),fill="#cdb58d")
    for x,y,k in ((193,147,-1),(219,139,2),(241,150,1)):
        oats(d,x,y,k)
    for x,y,dx in ((176,133,3),(181,153,2),(201,162,1),(229,163,-1),(250,156,-3),(253,129,-2)):
        d.line((x,y,x+dx,y-3),fill="#b4a68c")
    for x in (11,383):
        d.rectangle((x,64,x+5,240),fill=MINT,outline=INK)
    for a,b in ((11,258),(318,388)):
        d.rectangle((a,230,b,240),fill=MINT,outline=INK)
        d.line((a+1,232,b-1,232),fill="#b4bda3")
    d.rectangle((259,232,317,241),fill="#c1b296",outline="#9a8f79")
    d.line((260,234,316,234),fill=CREAM)
    im.save(HERE/"room.png")


if __name__=="__main__":
    draw()
