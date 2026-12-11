"""A horseshoe leather banquette wrapped around a single brass pedestal table."""
from math import cos, sin, pi
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def arc(rx, ry, cy, start=0, stop=32):
    return [(round(32 + rx*cos(pi + pi*i/32)),round(cy + ry*sin(pi + pi*i/32)))
            for i in range(start,stop+1)]


def draw():
    im=Image.new("RGBA",(65,47))
    d=ImageDraw.Draw(im)
    ink, wood, welt="#795d4e","#947259","#a17858"
    leather, light, piping="#bd8965","#d3a27a","#e3ba8c"
    # Upholstered horseshoe is open at its south edge.
    d.polygon(arc(31,16,18)+[(63,36),(58,38),(48,38),(46,34)]
              +list(reversed(arc(14,7,34)))+[(17,38),(5,38),(1,36)],fill=wood,outline=ink)
    d.polygon(arc(31,16,18)+list(reversed(arc(27,13,19))),fill=piping,outline=welt)
    for a in range(0,32,4):
        d.polygon(arc(27,13,19,a,a+4)+list(reversed(arc(27,12,31,a,a+4))),
                  fill=(leather,"#c18d69")[(a//4)%2],outline=welt)
        d.line(arc(26,12,20,a+1,a+3),fill=light)
    d.polygon(arc(27,12,31)+list(reversed(arc(14,6,33))),fill=light,outline=welt)
    d.line(arc(14,6,33),fill=ink)
    for l,r in [(2,6),(58,62)]:
        d.rectangle((l,18,r,35),fill=leather,outline=welt)
        d.line((l+1,18,l+1,34),fill=piping)
    im.save(HERE/"leather_banquette.png")
    im=Image.new("RGBA",(65,47))
    d=ImageDraw.Draw(im)
    # Low central base and brass foot, separated from the bench by the open floor.
    d.ellipse((25,39,39,45),fill="#bc9a63",outline="#8b7655")
    d.line((28,40,35,40),fill="#dbc693")
    d.rectangle((30,28,34,41),fill="#c2a16d",outline="#907855")
    d.line((31,29,31,40),fill="#e0c58c")
    d.ellipse((18,19,46,31),fill="#c1ad89",outline="#94836c")
    d.ellipse((18,17,46,29),fill="#e5d5b3",outline="#9b8b72")
    d.arc((20,19,44,27),175,272,fill="#f6e7c8")
    im.crop((18,17,47,46)).save(HERE/"brass_cafe_table.png")


if __name__ == "__main__":
    draw()
