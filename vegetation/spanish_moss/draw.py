"""Two separate curtains draped over the live oak's low scaffold branches."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
im = Image.new("RGBA", (79,30))
d = ImageDraw.Draw(im)
shadow, sage, silver = "#738276", "#93a296", "#b3beb0"

def strand(x, y, shape, color):
    d.line([(x+u,y+v) for u,v in shape], fill=color)

def curtain(x,y,long):
    drop=20 if long else 12
    # Tangled saddle folds over the bark. Independent hanging fibres enclose
    # slivers of the light grass behind it, even at walking scale.
    strand(x,y,[(-5,3),(-3,1),(1,0),(5,1),(7,4)],shadow)
    strand(x,y,[(-4,3),(-1,1),(3,1),(5,3)],silver)
    for dx,length,bend in [(-4,drop-4,-1),(-2,drop+1,-2),(1,drop-3,1),(4,drop-1,2),(6,drop-7,1)]:
        strand(x+dx,y+2,[(0,0),(bend,3),(bend,6),(0,9),
                          (bend-1,length-3),(bend,length)],shadow)
        strand(x+dx,y+2,[(-1,0),(bend-1,3),(bend-1,6),(-1,8)],sage)
    strand(x-3,y+3,[(0,0),(-2,3),(-1,7),(0,9),(-2,12)],silver)
    strand(x+2,y+2,[(0,0),(2,3),(1,6),(0,8),(1,10)],silver)
    strand(x-2,y+4,[(0,0),(-1,5),(1,8),(3,8),(5,3)],sage)

curtain(9,3,True)
curtain(66,4,False)
strand(12,6,[(0,0),(2,3),(4,5),(7,5),(9,2),(10,0)],sage)
im.save(HERE/"sprite.png")
