"""A backless timber seat on two terrazzo piers."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
SIZE=(70,33)


def draw():
    bench=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(bench)
    for x in (8,47):
        d.polygon([(x+2,11),(x+12,11),(x+14,26),(x,26)],fill="#b3a695",outline="#7b7267")
        d.line((x+3,14,x+2,23),fill="#d0c4b2",width=2)
        d.point((x+7,20),fill="#988978")
        d.line((x+10,23,x+11,23),fill="#948776")
    for y in (4,9):
        d.rounded_rectangle((2,y,64,y+6),radius=1,fill="#c39a74",outline="#816a58")
        d.line((4,y+1,61,y+1),fill="#d8ae83")
    d.rectangle((2,14,64,17),fill="#ab8062",outline="#806654")
    for x in (11,54):
        d.point((x,6),fill="#a58365")
        d.point((x,11),fill="#a58365")
    bench.save(HERE/"sprite.png")
    sh=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(sh)
    d.polygon([(5,21),(59,21),(69,25),(66,30),(13,30)],fill=(73,65,54,49))
    sh.save(HERE/"shadow.png")


if __name__ == "__main__":
    draw()
