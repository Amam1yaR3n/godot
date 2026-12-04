"""Brass high/low tide dial mounted on an octagonal painted backboard."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(25,33))
    d=ImageDraw.Draw(im)
    dark,jade="#53675d","#728b7d"
    bronze,gold,paper="#977d55","#d3b278","#e7d7b3"
    d.polygon([(6,4),(18,4),(24,10),(24,24),(18,32),(6,32),(0,25),(0,11)],
              fill=jade,outline=dark)
    d.line([(2,11),(7,6),(17,6)],fill="#a2ae94")
    d.rounded_rectangle((9,0,15,7),2,fill=gold,outline=bronze)
    d.rectangle((11,2,13,3),fill=(0,0,0,0))
    d.ellipse((2,6,22,27),fill=gold,outline=bronze)
    d.ellipse((4,8,20,25),fill=paper,outline="#9e9478")
    d.arc((5,9,19,24),180,360,fill="#8aa6a1",width=2)
    d.arc((5,9,19,24),8,170,fill="#d6b582",width=2)
    for x,y in ((6,17),(8,12),(12,10),(16,12),(18,17),(16,21),(12,23),(8,21)):
        d.point((x,y),fill="#8a826a")
    d.line((12,17,9,12),fill="#a36351",width=2)
    d.ellipse((11,16,13,18),fill=gold,outline=bronze)
    d.rectangle((6,28,18,30),fill=gold,outline=bronze)
    d.line((9,29,15,29),fill="#b59a69")
    im.save(HERE/"tide_clock.png")


if __name__=="__main__":
    draw()
