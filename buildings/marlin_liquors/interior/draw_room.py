"""Marlin Liquors: blue brick, sunken stock alcove and mahogany floor."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
from cellar_wall import paint_cellar_wall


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
    paint_cellar_wall(d)
    d.rectangle((16,17,385,25),fill=plum,outline=ink)
    d.line((17,19,384,19),fill="#b48777")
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
