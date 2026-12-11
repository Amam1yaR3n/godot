"""Walnut panelling, basket-weave parquet and an independent woven runner."""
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


def runner():
    # The long side borders repeat in opposite directions like the woven sample.
    im = Image.new("RGBA", (59, 243))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 3, 57, 239), 2, fill="#796c51", outline="#77674d")
    d.rectangle((3, 5, 55, 237), fill="#536a57", outline="#c1a877")
    d.rectangle((6, 8, 52, 234), outline="#aa996f")
    for x, direction in ((8, 1), (50, -1)):
        for y in range(22, 221, 11):
            d.line([(x,y),(x+2*direction,y-3),(x+direction,y-5)],fill="#988d67")
            d.line((x+direction,y-2,x+4*direction,y-3), fill="#ab9b70")
    for y, direction in ((18,1),(224,-1)):
        d.polygon([(29,y-5),(34,y),(29,y+5),(24,y)],outline="#c3a975")
        for x, dx in ((22,-1),(36,1)):
            d.line([(x,y),(x+3*dx,y+2*direction),(x+6*dx,y),
                    (x+5*dx,y-3*direction)],fill="#b59f70")
    for x in range(3, 57, 3):
        for y in (0, 239):
            d.line((x,y+1+(x%2),x,y+3),fill="#bba47b")
    return im
