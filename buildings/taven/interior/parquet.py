"""Walnut wall panelling, oak parquet and woven runner from the full-room reference."""
from PIL import Image,ImageDraw


def dress_shell(im,door):
    w,h=im.size
    floor=Image.new("RGB",(w,h),"#8b6a54")
    d=ImageDraw.Draw(floor)
    colors=("#a78465","#ad8968","#a48064","#b08c6f","#ab8469")
    # A continuous basket weave; each group of three slats changes grain direction.
    for j,y in enumerate(range(50,h,18)):
        for i,x in enumerate(range(0,w,18)):
            for k in range(3):
                c=colors[(i*7+j*3+k)%len(colors)]
                if (i+j)%2:
                    d.rectangle((x+k*6,y,x+k*6+5,y+17),c)
                    d.line((x+k*6,y+1,x+k*6,y+16),"#947456")
                    d.line((x+k*6+1,y+2,x+k*6+1,y+9),"#b89472")
                else:
                    d.rectangle((x,y+k*6,x+17,y+k*6+5),c)
                    d.line((x+1,y+k*6,x+16,y+k*6),"#937258")
                    d.line((x+2,y+k*6+1,x+10,y+k*6+1),"#b89472")
    im.paste(floor.crop((9,56,w-9,h-14)),(9,56))
    d=ImageDraw.Draw(im)
    for x in range(10,w-15,34):
        d.rectangle((x,7,x+32,53),"#845a46","#694a3e")
        d.rectangle((x+3,12,x+29,45),"#936b51","#ab805c")
        d.line((x+5,43,x+28,43),"#76543f")
        d.line((x+31,9,x+31,51),"#b48a63")
    for y,c in ((6,"#624635"),(8,"#c69a6e"),(48,"#b48a63"),(51,"#74513f"),(54,"#4f3c36"),(55,"#84664f")):
        d.line((9,y,w-10,y),c)
    l,r,top,bottom=door-29,door+29,64,h-24
    d.rectangle((l,top,r,bottom),"#5c5145","#745740")
    d.rectangle((l+2,top+2,r-2,bottom-2),"#576c56","#bea36c")
    d.rectangle((l+5,top+5,r-5,bottom-5),outline="#a89463")
    for y in range(top+12,bottom-5,16):
        for x,sgn in ((l+6,1),(r-6,-1)):
            d.line([(x,y-3),(x+3*sgn,y),(x,y+3)],"#9e9269")
    for y in (top+13,bottom-12):
        d.polygon([(door,y-5),(door+4,y),(door,y+5),(door-4,y)],outline="#c2a36d")
        d.line((door-8,y,door-4,y),"#c2a36d")
        d.line((door+4,y,door+8,y),"#c2a36d")
