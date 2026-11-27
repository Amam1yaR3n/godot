"""Weathered posts and two slack hemp lines."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = (96,36)
POSTS = (5,43,81)


def draw():
    rail = Image.new("RGBA",SIZE)
    shade = Image.new("RGBA",SIZE)
    d,s=ImageDraw.Draw(rail),ImageDraw.Draw(shade)
    for left in POSTS[:-1]:
        for height,sag in [(9,5),(17,4)]:
            points=[(left+x,height+round(sag*x*(38-x)/361)) for x in range(39)]
            for x,y in points:
                d.line((x,y,x,y+2),fill="#81725e")
                d.point((x,y+1),fill="#dfc8a1" if x%5 else "#b89f7b")
            s.line([(x+5,26+(y-height)//2) for x,y in points],fill=(64,60,55,38))
    for x in POSTS:
        d.rounded_rectangle((x-3,4,x+3,27),radius=2,fill="#978778",outline="#655f55")
        d.line((x-1,6,x-1,24),fill="#b7a28c")
        d.line((x+1,12,x+1,17),fill="#837569")
        d.ellipse((x-3,2,x+3,6),fill="#c9b299",outline="#75695a")
        for y in (8,16):
            d.line((x-2,y+2,x+2,y),fill="#d6bd98",width=2)
        s.polygon([(x-3,26),(x+3,25),(x+11,30),(x+8,32),(x,30)],
                  fill=(64,61,50,52))
    rail.save(HERE/"sprite.png")
    shade.save(HERE/"shadow.png")


if __name__ == "__main__":
    draw()
