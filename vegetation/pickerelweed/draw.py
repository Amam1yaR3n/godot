"""Emergent heart-shaped leaves and tightly packed blue-violet racemes."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im=Image.new("RGBA",(38,40))
d=ImageDraw.Draw(im)
rim, leaf, lit = "#526e59","#7f986f","#a0b186"
for x,y in [(8,18),(24,14),(27,22),(12,27)]:
    d.line([(16,36),(x,y)],fill=rim,width=2)
for outline,vein in [
    ([(8,21),(4,18),(2,9),(7,10),(12,13),(14,18),(13,21),(9,19)],[(4,11),(8,15),(10,18)]),
    ([(24,16),(21,13),(21,6),(25,3),(28,3),(29,8),(28,13),(26,16),(25,14)],[(27,5),(24,12)]),
    ([(26,25),(23,22),(25,17),(29,15),(36,14),(33,19),(31,23),(28,24),(27,22)],[(33,16),(28,20),(26,23)]),
    ([(12,28),(8,29),(5,33),(6,25),(9,21),(12,21),(13,23),(15,21),(17,23),(16,26)],[(8,28),(12,24)]),
]:
    d.polygon(outline,fill=leaf,outline=rim)
    d.line(vein,fill=lit)
for x,y,h in [(13,1,10),(20,10,7)]:
    d.line([(16,35),(x+1,y+h)], fill="#73875b",width=2)
    for k in range(h):
        w=1 if k<2 or k==h-1 else 2
        a=x+(1 if k>h//2 else 0)
        d.line((a-w,y+k,a+w,y+k),fill="#766d8e")
        if k%2==0:
            d.line((a-w,y+k,a,y+k),fill="#b0a4c1")
d.line([(12,36),(15,37),(20,36)],fill="#a5b8a6")
im.save(HERE/"sprite.png")
