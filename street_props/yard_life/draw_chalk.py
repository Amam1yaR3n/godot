"""Draw the child's chalk marks in ground coordinates at native resolution."""
from math import cos, pi, sin
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
DIGITS=("010110010010111","110001010100111","110001010001110","101101111001001",
        "111100110001110","011100111101111","111001010010010","111101111101111")
COLORS=("#f2e5c7","#a4c7c5","#e1ad99")


def draw(rotation):
    im=Image.new("RGBA",(80,84))
    pen=ImageDraw.Draw(im)
    def at(x,y):
        c,s=rotation
        return (40+round(c*x-s*y),42+round(.6*(s*x+c*y)))
    cells=[(0,23),(-7,13),(7,13),(0,3),(-7,-7),(7,-7),(0,-17),(0,-27)]
    for i,(x,y) in enumerate(cells):
        color=COLORS[0 if i in (0,3,6,7) else 1 if x<0 else 2]
        if i==7:
            points=[(x+7*cos(j*pi/12),y+5-10*sin(j*pi/12)) for j in range(13)]
        else:
            points=[(x-7,y+5),(x-7,y-5),(x+7,y-5),(x+7,y+5),(x-7,y+5)]
        pen.line([at(a,b) for a,b in points],color)
        center=at(x,y)
        for j,cell in enumerate(DIGITS[i]):
            if cell=="1":
                pen.point((center[0]+j%3-1,center[1]+j//3-2),color)
    return im


if __name__=="__main__":
    atlas=Image.new("RGBA",(320,84))
    for i,rotation in enumerate(((1,0),(-1,0),(0,1),(0,-1))):
        atlas.paste(draw(rotation),(i*80,0))
    atlas.save(HERE/"ChalkHopscotch.png")
