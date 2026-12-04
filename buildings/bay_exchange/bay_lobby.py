"""Banking lobby with a warm enamel skyline and sliding entrance glazing."""
from pathlib import Path
from PIL import Image,ImageDraw


def entry(f):
    f.rect(70,0,124,52,"#b39c82","#586861")
    f.rect(73,2,121,49,"#53635b","#58645a")
    f.rect(75,12,119,15,"#aa9174")
    f.line(71,1,123,1,"#d4c7a6")


def canopy_sign(b):
    x,y=b.project(-7,82,64)
    p=b.pen
    p.rounded_rectangle((x-37,y-12,x+37,y+9),2,"#b68069","#735f53")
    p.line((x-34,y-10,x+34,y-10),"#deab83")
    for i,ht in enumerate((4,7,10)):
        p.rectangle((x-31+i*5,y-4-ht//2,x-28+i*5,y+2),"#ead4b0")
    p.line((x-32,y+5,x-18,y+5),"#f6e3be",2)
    for i,rows in enumerate(((30,17,30,17,30),(14,17,31,17,17),(17,10,4,4,4))):
        for j,mask in enumerate(rows):
            for k in range(5):
                if mask&(16>>k):
                    a,c=x-13+i*14+k*2,y-8+j*2
                    p.rectangle((a,c,a+1,c+1),"#f6e3be")
    # The small second line is native lettering on the face attached to the canopy.
    letters=((7,4,6,4,7),(5,5,2,5,5),(3,4,4,4,3),(5,5,7,5,5),
             (2,5,7,5,5),(5,7,7,5,5),(3,4,5,5,3),(7,4,6,4,7))
    for i,rows in enumerate(letters):
        for j,mask in enumerate(rows):
            for k in range(3):
                if mask&(4>>k):
                    p.point((x-10+4*i+k,y+3+j),"#edcf9f")


def draw_leaf():
    w,h=49,39
    sheet=Image.new("RGBA",(w*7,h))
    for i in range(7):
        frame=Image.new("RGBA",(w,h))
        p=ImageDraw.Draw(frame)
        offset=round(i*21/6)
        for x in (-offset,24+offset):
            p.rectangle((x,0,x+24,h-1),"#7e9a91","#49685f")
            p.rectangle((x+2,2,x+22,h-4),"#8aa79c","#68877c")
            p.line((x+3,14,x+11,4),"#c0cdb7",2)
            p.rectangle((x+1,22,x+23,24),"#c3ccb4")
            p.rectangle((x+8,22,x+13,24),"#aa846d")
        sheet.paste(frame,(i*w,0))
    sheet.save(Path(__file__).parent/"entrance/lobby_glass.png")
