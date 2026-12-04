"""Sunshine mimosa, alternating pinnae and tiny radial flowers on a red runner."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im=Image.new("RGBA",(52,28))
d=ImageDraw.Draw(im)
stem="#8d7961"
d.line([(2,22),(11,21),(18,17),(25,17),(33,12),(40,12),(49,8)], fill=stem)
for x,y,dx,dy,n in [(10,21,-2,-2,4),(12,20,2,1,4),(18,17,-1,-2,4),
                       (24,17,2,1,5),(31,13,-1,-2,4),(37,12,2,-2,5),(42,11,2,1,4)]:
    d.line([(x,y),(x+dx*n,y+dy*n)],fill=stem)
    for k in range(1,n):
        a,b=x+k*dx,y+k*dy
        d.line([(a,b),(a+dy*2,b-dx)],fill="#758c68",width=2)
        d.point((a+dy*2,b-dx),fill="#a9b589")
        d.line([(a,b),(a-dy*2,b+dx)],fill="#869c73",width=2)
for x,y,ey in [(14,11,19),(33,5,12)]:
    d.line([(x,y+2),(x+1,ey)], fill=stem)
    d.ellipse((x-3,y-2,x+3,y+2),fill="#a47578")
    d.ellipse((x-2,y-2,x+2,y+1),fill="#cc999d")
    for dx,dy in [(-3,-1),(-1,-3),(1,-2),(3,0),(0,1)]:
        d.point((x+dx,y+dy),fill="#e5b6b1")
im.save(HERE/"sprite.png")
