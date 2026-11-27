"""Four open-work cement panels with recessed petal-shaped vents."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
SIZE=(88,37)
INK="#877b69"
RIM="#ae9e87"
VOID=(0,0,0,0)


def petal(d,x,y,rx,ry):
    d.polygon([(x-rx,y),(x,y-ry),(x+rx,y),(x,y+ry)],fill=RIM)
    d.polygon([(x-rx+1,y+1),(x,y-ry+1),(x+rx-1,y+1),(x,y+ry)],fill=VOID)


def draw():
    wall=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(wall)
    d.rectangle((3,5,82,30),fill="#dfcfb3",outline=INK)
    for i in range(4):
        x=6+18*i
        d.line((x,8,x,26),fill=RIM)
        cx=x+9
        for dx,dy,rx,ry in [(0,-5,2,4),(0,5,2,4),(-5,0,4,2),(5,0,4,2)]:
            petal(d,cx+dx,17+dy,rx,ry)
        for sign in (-1,1):
            for direction in (-1,1):
                k=cx+sign*7
                v=17+direction*8
                d.polygon([(k,v),(k-sign*3,v),(k,v-direction*3)],fill=RIM)
                d.point((k-sign,v-direction), fill=VOID)
    d.rectangle((3,27,82,31),fill="#c7b59b",outline=INK)
    d.line((4,27,81,27),fill=RIM)
    d.line((4,28,81,28),fill="#e4d4b7")
    d.rectangle((2,2,83,7),fill="#d9c9ad",outline=INK)
    d.line((3,4,82,4),fill="#f1e1c5")
    d.line((3,6,82,6),fill="#d1c0a4")
    d.line((4,7,81,7),fill=RIM)
    wall.save(HERE/"sprite.png")
    shadow=Image.new("RGBA",SIZE)
    ImageDraw.Draw(shadow).polygon([(3,29),(81,28),(87,32),(87,35),(9,35)],
                                   fill=(67,65,53,45))
    shadow.save(HERE/"shadow.png")


if __name__ == "__main__":
    draw()
