"""Three shallow lined trays inside the bakery's scallop-edged island."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(100,40))
    d=ImageDraw.Draw(im)
    edge,jade,trim="#7f7467","#8aa598","#b09b7e"
    d.polygon([(1,18),(98,18),(98,35),(94,39),(5,39),(1,36)],fill=jade,outline=edge)
    for x in (16,37,60,82):
        d.line((x,22,x,37),fill="#7b998d")
    d.line((3,36,96,36),fill=trim)
    d.line((5,38,94,38),fill="#baaa8d")
    for cx in (18,50,81):
        d.polygon([(cx,27),(cx+3,30),(cx,33),(cx-3,30)],fill="#d3b39d",outline="#ad9383")
    d.polygon([(6,0),(93,0),(99,17),(99,21),(0,21),(0,17)],fill=jade,outline=edge)
    for i in range(3):
        x=5+i*30
        d.polygon([(x+3,3),(x+27,3),(x+29,15),(x,15)],fill="#c6a27d",outline="#977d67")
        d.polygon([(x+5,5),(x+25,5),(x+27,13),(x+2,13)],
                  fill="#edd8b4",outline="#d9bf9d")
        d.line((x+3,14,x+26,14),fill="#ac8c71")
        d.rectangle((x+11,14,x+17,16),fill="#e4ceb0",outline="#b89f83")
    d.rectangle((1,17,98,20),fill="#e4cfb1")
    for i in range(7):
        x=i*14+1
        d.polygon([(x,20),(x+13,20),(x+11,23),(x+7,25),(x+3,24)],
                  fill="#e4cfb1",outline="#b7a08b")
        d.line((x+2,20,x+11,20),fill="#e4cfb1")
        d.line([(x+4,21),(x+7,23),(x+9,21)],fill="#c29d87")
        d.point((x+7,21),fill="#c29d87")
    im.save(HERE/"shell_counter.png")


if __name__=="__main__":
    draw()
