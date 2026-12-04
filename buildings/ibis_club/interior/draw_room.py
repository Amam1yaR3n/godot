"""Ibis Club's velvet stage, brass ibis emblem and inlaid dance floor."""
from pathlib import Path
from types import SimpleNamespace
import sys
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"art_tools"))
from urban_pixel import lettering


def draw():
    im=Image.new("RGBA",(400,259))
    d=ImageDraw.Draw(im)
    shade,velvet,gold="#755653","#a86d62","#cfab7c"
    d.rectangle((12,12,387,243),fill="#946f73",outline="#725e62")
    for y in range(83,231,13):
        for x in range(14+(y%2)*8,385,16):
            d.line([(x,y),(x+6,y+5),(x+8,y+9)],fill="#987579")
            d.line([(x+8,y+9),(x+10,y+5),(x+16,y)],fill="#987579")
    d.rectangle((15,17,384,78),fill="#6f827c",outline="#526860")
    for x in range(17,384,12):
        d.line((x,19,x,73),fill="#788982")
    d.rectangle((14,70,386,82),fill="#826769",outline=shade)
    d.line((15,72,385,72),fill=gold)
    # Velvet drape with a bright scalloped valance and turned-back side curtains.
    d.rectangle((35,17,218,89),fill="#905e59",outline=shade)
    for x in range(39,217,8):
        d.line((x,20,x,88),fill="#a16960",width=2)
        d.line((x+4,24,x+4,87),fill="#875d5b")
    for x in (37,79,121,163):
        d.pieslice((x,3,x+48,41),0,180,fill=velvet,outline=shade)
        d.arc((x+1,6,x+47,40),10,169,fill=gold)
        d.arc((x+5,11,x+43,35),10,169,fill="#b38170")
    for left,flip in ((35,1),(219,-1)):
        d.polygon([(left,20),(left+20*flip,20),(left+16*flip,41),(left+5*flip,65),
                   (left+11*flip,86),(left,86)],fill=velvet,outline=shade)
        d.line([(left+14*flip,30),(left+9*flip,45),(left+3*flip,58)],fill="#c08a75")
        d.line((left,62,left+6*flip,64),fill=gold,width=2)
    # A seated ibis with a down-curved bill, distinct from the flag-shaped sailboat.
    d.polygon([(118,51),(124,49),(128,48),(132,46),(131,44),(129,42),(130,39),
               (133,37),(137,37),(140,39),(138,41),(135,40),(133,41),(135,44),
               (136,47),(135,50),(132,52),(126,53),(120,53),(115,55)],fill="#dfb68b")
    d.line([(139,39),(143,40),(146,42),(147,45)],fill="#d3ad81")
    d.point((136,38),fill="#80605b")
    lettering(SimpleNamespace(point=lambda x,y:(x,y),pen=d),109,57,"IBIS CLUB","#e4c595")
    d.rounded_rectangle((28,78,225,115),17,fill="#9e7363",outline=shade)
    d.rectangle((28,78,225,95),fill="#aa8069")
    d.rounded_rectangle((28,73,225,107),15,fill="#c09b7d",outline="#987a68")
    d.rectangle((28,73,225,87),fill="#bf997a")
    d.line((31,75,222,75),fill="#c9a689")
    for x in range(46,218,23):
        d.rectangle((x,109,x+1,110),fill="#e3c894")
    # A muted fanburst, permanently set into the floor between the tables.
    d.rounded_rectangle((104,132,266,211),5,fill="#64847c",outline=gold,width=2)
    d.rounded_rectangle((108,136,262,207),2,fill="#718780",outline="#a9957d")
    center=(185,171)
    for pt in ((109,150),(121,136),(152,136),(185,136),(218,136),(249,136),
               (262,150),(262,192),(245,207),(214,207),(156,207),(125,207),(109,192)):
        d.line((center,pt),fill="#a79b83")
    d.polygon([(158,171),(185,157),(212,171),(185,185)],fill="#b0857b",outline=gold)
    d.rectangle((12,12,387,18),fill="#a48977",outline=shade)
    d.line((14,14,385,14),fill="#d6b994")
    for x in (12,383):
        d.rectangle((x,17,x+4,243),fill="#aa8e75",outline=shade)
    for l,r in ((13,172),(229,386)):
        d.rectangle((l,231,r,243),fill="#6e8479",outline="#5b716a")
        d.line((l+1,232,r-1,232),fill=gold)
    d.rectangle((173,236,228,243),fill="#af9680",outline=shade)
    d.line((174,238,227,238),fill="#dcc5a1")
    im.paste((0,0,0,0),(388,0,400,259))
    im.save(HERE/"room.png")


if __name__=="__main__":
    draw()
