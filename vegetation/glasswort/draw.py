"""Succulent jointed stems with individual red terminal segments."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im=Image.new("RGBA",(36,28))
d=ImageDraw.Draw(im)
greens=("#646e53","#8c986a","#b0b480")
salmon=("#8b6558","#b67e6a","#d3a089")
def branch(points, blush=0):
    for i, ((x,y),(u,v)) in enumerate(zip(points,points[1:])):
        shade,mid,light=salmon if i>=len(points)-1-blush else greens
        d.line([(x,y),(u,v)],fill=shade,width=3)
        d.line([(x,y-1),(u,v)],fill=mid,width=2)
        d.point((u-1,v),fill=light)
        d.point((x,y),fill=shade)
branch([(14,23),(13,18),(12,14),(11,10),(11,6),(12,2)],2)
branch([(11,10),(8,8),(7,5)],1)
branch([(12,14),(15,11),(16,8)],1)
branch([(19,23),(21,19),(23,16),(24,12),(25,8)])
branch([(23,16),(27,14),(29,10)],1)
branch([(13,23),(10,21),(7,18),(6,15),(4,12)],1)
branch([(7,18),(9,15),(9,13)])
branch([(17,24),(20,23),(24,22),(28,20),(30,17)])
branch([(19,23),(17,20),(16,17)],1)
branch([(16,24),(13,24),(10,23),(8,21)],1)
im.save(HERE/"sprite.png")
shadow=Image.new("RGBA",im.size)
ImageDraw.Draw(shadow).polygon([(9,23),(20,21),(32,22),(34,24),(26,26),(15,26)],fill=(70,65,54,44))
shadow.save(HERE/"shadow.png")
