"""Marlin Liquors: blue brick, sunken stock alcove and mahogany floor."""
from pathlib import Path
from types import SimpleNamespace
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"art_tools"))
from urban_pixel import lettering


def draw():
    im = Image.new("RGBA",(400,259))
    d = ImageDraw.Draw(im)
    ink, plum, brass = "#62514e","#835956","#cdac79"
    d.rectangle((15,17,386,238),fill="#b4a38d",outline=ink)
    for i, x in enumerate(range(20,383,9)):
        tone=("#ac886f","#b28c70","#af8a73","#b58e74")[i%4]
        d.rectangle((x,82,min(382,x+8),230),fill=tone)
        d.line((x,82,x,230),fill="#9c7e68")
        for y in range(96+(i*21)%43,230,47):
            d.line((x+1,y,min(382,x+8),y),fill="#9b7d67")
    d.rectangle((18,22,383,83),fill="#bac1b3")
    for i,y in enumerate(range(23,83,6)):
        for x in range(18-i%2*8,384,16):
            left,right=max(18,x),min(383,x+14)
            d.rectangle((left,y,right,y+4),fill=("#8c9d9e","#93a3a3","#96a4a1")[(x//16+i)%3])
    d.rectangle((16,17,385,25),fill=plum,outline=ink)
    d.line((17,19,384,19),fill="#b48777")
    d.rectangle((19,80,382,85),fill=plum,outline=ink)
    # Bottles stored end-on in the fixed cellar lattice, beyond a short flight of steps.
    d.polygon([(25,59),(33,59),(33,48),(44,48),(44,40),(80,40),(80,46),
               (93,46),(93,54),(102,54),(102,103),(25,103)],fill="#d7c29c",outline=ink)
    d.polygon([(29,62),(37,62),(37,51),(48,51),(48,44),(76,44),(76,50),
               (89,50),(89,58),(98,58),(98,97),(29,97)],fill="#705b4f",outline=ink)
    d.rectangle((47,55,81,77),fill="#65594f",outline="#514e49")
    for y in (59,68):
        for x in range(51,81,10):
            d.ellipse((x,y,x+3,y+3),fill="#81846a",outline="#595e50")
            d.point((x+1,y),fill="#ba9b72")
    for x in (47,58,69):
        for y in (55,66):
            d.line((x,y,x+11,y+10),fill="#a48062")
            d.line((x+11,y,x,y+10),fill="#a48062")
    for y,half in ((81,24),(87,28),(94,32),(101,35)):
        d.rectangle((64-half,y,64+half,y+4),fill="#ad967b",outline="#876f5c")
        d.line((65-half,y,63+half,y),fill="#d1b58e")
    # Brand fish, bill pointing east; separate the sickle tail from the dorsal fin.
    d.polygon([(177,37),(183,39),(180,34),(184,35),(187,37),(193,34),(196,28),
               (200,33),(210,33),(216,36),(229,33),(218,38),(212,40),(199,42),
               (194,45),(194,42),(185,41),(179,45),(181,40)],
              fill="#748e84",outline="#586d65")
    d.line([(187,39),(197,40),(208,38),(216,36)],fill="#c4bc92")
    d.point((212,35),fill=ink)
    d.rounded_rectangle((152,47,251,61),3,fill="#e0cba7",outline=ink)
    d.rounded_rectangle((154,49,249,59),2,outline="#b49372")
    lettering(SimpleNamespace(point=lambda x,y:(x,y),pen=d),174,52,"MARLIN LIQUORS",plum)
    for x in (15,382):
        d.rectangle((x,18,x+4,238),fill="#bea688",outline=ink)
        d.line((x+1,26,x+1,235),fill="#dec9a8")
    for left,right in ((16,256),(317,385)):
        d.rectangle((left,224,right,238),fill="#8a9c98",outline="#677e7d")
        d.line((left+1,226,right-1,226),fill="#c0c2ab")
        d.line((left+1,232,right-1,232),fill="#829391")
    d.rectangle((257,229,316,238),fill="#b7a389",outline="#877f6f")
    d.line((258,232,315,232),fill="#dfceb0")
    d.rounded_rectangle((261,205,311,219),2,fill=plum,outline=ink)
    d.rounded_rectangle((263,207,309,217),1,outline=brass)
    d.line([(280,212),(286,211),(294,212),(287,214),(282,213),(279,215),(280,212),(278,210)],fill=brass)
    im.save(HERE/"room.png")


if __name__ == "__main__":
    draw()
