"""The store's double arched walnut cabinet with stocked glass shelves."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def bottle(d,x,y,width,height,glass,label):
    """Paint a small shelf bottle upward from its heel."""
    shoulder=y-height+4
    d.polygon([(x+2,y-height),(x+4,y-height),(x+4,shoulder-1),
               (x+width-1,shoulder+1),(x+width-1,y),(x,y),(x,shoulder+1),
               (x+2,shoulder-1)],fill=glass,outline="#655c4f")
    d.line((x+2,y-height,x+4,y-height),fill="#c3a675")
    d.rectangle((x+1,shoulder+3,x+width-2,y-2),fill=label)
    d.point((x+width//2,y-3),fill=glass)
    d.point((x+1,shoulder+1),fill="#c3b89b")


def draw():
    im=Image.new("RGBA",(92,58))
    d=ImageDraw.Draw(im)
    edge,wood,rim="#66514c","#986e56","#bc976e"
    d.rectangle((1,4,90,56),fill=wood,outline=edge)
    d.polygon([(0,4),(3,0),(88,0),(91,4),(91,7),(0,7)],fill="#ae8364",outline=edge)
    d.line((3,2,88,2),fill=rim)
    for i,l in enumerate((5,48)):
        r=l+37
        d.rounded_rectangle((l,8,r,37),8,fill="#70594c",outline=edge)
        d.rectangle((l,18,r,40),fill="#70594c",outline=edge)
        d.line((l+1,17,l+1,39),fill="#856c53")
        for row,base in enumerate((23,39)):
            for j,dx in enumerate((2,11,21,29)):
                glass=("#899078","#ba9b65","#aa785d","#986e69")[(i+row+j)%4]
                label=("#d3c29a","#dfccaa","#d6b5a0")[(row+j)%3]
                h=(10,13,12,11)[(row+j)%4]
                bottle(d,l+dx,base,7 if j!=2 else 6,h,glass,label)
            d.rectangle((l,base+1,r,base+3),fill=rim,outline="#87694e")
        d.rectangle((l,44,r,55),fill="#936b54",outline=edge)
        d.rectangle((l+2,46,r-2,53),outline="#ad8464")
        d.line([(l+14,47),(l+14,49),(l+20,49),(l+20,47)],fill=edge)
        d.line((l+15,48,l+19,48),fill="#d4b580")
    for x in (1,44,87):
        d.rectangle((x,8,x+3,56),fill="#9f745a",outline=edge)
        d.rectangle((x-1,39,x+4,42),fill=rim,outline=edge)
    d.line((2,56,89,56),fill=edge)
    im.save(HERE/"bottle_hutch.png")


if __name__=="__main__":
    draw()
