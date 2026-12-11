"""Scalloped run of painted timber pickets with two capped posts."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
SIZE=(83,38)
EDGE="#877f6d"


def draw():
    fence=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(fence)
    for y in (13,23):
        d.rectangle((5,y,72,y+3),fill="#b9af96",outline=EDGE)
        d.line((6,y+1,71,y+1),fill="#d7cab0")
    for i,top in enumerate((6,8,9,10,9,8,6)):
        x=13+8*i
        d.polygon([(x-2,top+2),(x,top),(x+3,top+2),(x+3,27),(x-2,27)],
                  fill="#ded4bc",outline=EDGE)
        d.line((x-1,top+3,x-1,25),fill="#f0e4ca")
        d.point((x+1,15),fill="#ad9e85")
    for x in (5,70):
        d.rectangle((x-3,5,x+3,30),fill="#d1c5aa",outline=EDGE)
        d.line((x-2,7,x-2,27),fill="#ede1c7")
        d.polygon([(x-4,4),(x,1),(x+4,4),(x+4,7),(x-4,7)],fill="#86988a",outline="#647569")
        d.line((x-3,4,x,2),fill="#b3bfaa")
        d.line((x-3,8,x+3,8),fill="#a89980")
    # One replacement slat, one knot broken from the adjacent lower edge.
    d.polygon([(34,13),(37,10),(40,12),(40,26),(35,26)],fill="#d5bc97",outline=EDGE)
    d.line((36,14,36,24),fill="#e3ceac")
    d.point((37,15),fill="#948671")
    d.line((51,27,52,26),fill=(0,0,0,0))
    d.line((4,26,4,29),fill="#8b826d")
    fence.save(HERE/"sprite.png")
    sh=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(sh)
    d.rectangle((9,31,77,32),fill=(67,67,54,43))
    for x in range(13,62,8):
        d.polygon([(x,28),(x+4,28),(x+11,33),(x+7,33)],fill=(67,67,54,48))
    for x in (5,70):
        d.polygon([(x-3,29),(x+3,28),(x+12,34),(x+7,35)],fill=(67,67,54,55))
    sh.save(HERE/"shadow.png")


if __name__ == "__main__":
    draw()
