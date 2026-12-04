"""Five arching leather-fern fronds, each with its own rachis and pinnae."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

from math import hypot, sin, pi
im=Image.new("RGBA",(69,51))
d=ImageDraw.Draw(im)
def frond(root, elbow, tip, spread, green, fertile=False):
    def curve(t):
        return tuple((1-t)**2*a+2*t*(1-t)*b+t*t*c for a,b,c in zip(root,elbow,tip))
    def pixel(x,y):
        return round(x),round(y)
    axis=[pixel(*curve(i/16)) for i in range(17)]
    d.line(axis,fill="#58694b",width=2)
    for i in range(2,9):
        t=i/10
        x,y=curve(t)
        dx,dy=(elbow[0]-root[0])*(1-t)+(tip[0]-elbow[0])*t,(elbow[1]-root[1])*(1-t)+(tip[1]-elbow[1])*t
        scale=hypot(dx,dy);u,v=dx/scale,dy/scale
        for side in (-1,1):
            reach=(0.48+0.55*sin(t*pi))*spread*(1.0 if side==1 else 0.87)
            ex=x+u*4-v*side*reach;ey=y+v*4+u*side*reach
            a,b=(x+ex)/2,(y+ey)/2
            color="#ad875e" if fertile and t>.58 else green
            d.polygon([pixel(x,y),pixel(a-u*2,b-v*2),pixel(ex,ey),pixel(ex+u,ey+v),
                       pixel(a+u*2,b+v*2)],fill=color,outline="#657151")
            d.line([pixel(a,b),pixel(ex,ey)],fill="#c0a578" if fertile and t>.58 else "#a8b583")
    d.line(axis,fill="#8c9c6e")
frond((30,42),(21,22),(24,4),6,"#87996a")
frond((31,42),(36,19),(47,4),5,"#899764",True)
frond((32,43),(48,19),(64,20),5,"#8f9e70")
frond((30,43),(14,22),(4,37),6,"#92a572")
frond((33,43),(47,31),(58,44),5,"#96a575")
im.save(HERE/"sprite.png")
sh=Image.new("RGBA",im.size)
s=ImageDraw.Draw(sh)
s.polygon([(18,44),(29,40),(47,39),(64,40),(59,44),(43,47),(28,47)],fill=(54,66,50,46))
s.ellipse((25,42,39,46),fill=(55,64,47,66))
sh.save(HERE/"shadow.png")

# Juvenile crown keeps just three newly unfurled fronds.
im=Image.new("RGBA",im.size)
d=ImageDraw.Draw(im)
frond((31,43),(25,34),(25,23),3,"#99a67b")
frond((32,43),(38,31),(44,28),3,"#859a68")
frond((30,43),(21,34),(15,40),3,"#97a579")
im.save(HERE/"young.png")
sh=Image.new("RGBA",im.size)
ImageDraw.Draw(sh).ellipse((26,42,48,46),fill=(54,66,50,48))
sh.save(HERE/"young_shadow.png")
