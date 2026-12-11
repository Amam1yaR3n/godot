"""A barrel converted into a table flanked by a pair of three-legged stools."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(61,34))
    d=ImageDraw.Draw(im)
    ink,wood,oak="#765e4e","#ad8664","#ccaa7b"
    d.polygon([(18,9),(42,9),(44,16),(44,23),(42,28),(37,31),(24,31),
               (19,28),(17,22),(17,16)],fill=wood,outline=ink)
    for x in (21,26,33,39):
        d.line([(x,12),(x+(1 if x>30 else -1),19),(x,28)],fill="#99765c")
    for y in (13,23):
        d.line([(18,y),(22,y+3),(29,y+4),(37,y+3),(43,y)],fill="#746e67",width=3)
        d.line([(18,y-1),(22,y+2),(30,y+3),(37,y+2),(43,y-1)],fill="#a1917d")
        d.point((23,y+2),fill="#d1b695")
    d.ellipse((14,2,46,16),fill="#aa805d",outline=ink)
    d.ellipse((14,0,46,13),fill=oak,outline=ink)
    d.line((18,4,41,4),fill="#b28f6c")
    d.line((16,8,44,8),fill="#b28f6c")
    im.save(HERE/"barrel_table.png")
    stool=Image.new("RGBA",(15,16))
    d=ImageDraw.Draw(stool)
    cx,cy=7,4
    for dx in (-4,1,4):
        x=cx+dx
        foot=x+(-1 if dx<0 else 1)
        d.line((x,cy+3,foot,cy+11-(dx==1)*2),fill=ink,width=3)
        d.line((x,cy+4,foot,cy+10-(dx==1)*2),fill=wood)
    d.line((cx-4,cy+8,cx+4,cy+8),fill=ink)
    d.ellipse((cx-7,cy-3,cx+7,cy+5),fill=wood,outline=ink)
    d.ellipse((cx-7,cy-4,cx+7,cy+2),fill=oak,outline=ink)
    stool.save(HERE/"barrel_stool.png")


if __name__=="__main__":
    draw()
