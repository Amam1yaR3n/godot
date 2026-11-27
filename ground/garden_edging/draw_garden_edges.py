"""Native green-space edging. All connection centres fall on a 32px map pitch."""
from pathlib import Path
from PIL import Image

OUT=Path(__file__).parent
PORTS=("EW","NS","ES","WS","WN","EN")


def linear(name,swatch):
    atlas=Image.new("RGBA",(32*len(PORTS),32))
    for col,ports in enumerate(PORTS):
        for y in range(32):
            for x in range(32):
                dx,dy=x-16,y-16
                ew=("E" in ports and dx>=-2 or "W" in ports and dx<=2) and -2<=dy<=2
                ns=("N" in ports and dy<=2 or "S" in ports and dy>=-2) and -2<=dx<=2
                if not ew and not ns:continue
                across=ew and (not ns or abs(dy)>=abs(dx))
                depth=dy+2 if across else dx+2
                along=x if across else y
                color=swatch(depth,along,across)
                atlas.putpixel((col*32+x,y),tuple(bytes.fromhex(color[1:]))+(255,))
    atlas.save(OUT/(name+".png"))


def brick():
    def swatch(depth,along,across):
        if along%8==0:return "#a99880"
        return ("#927b67","#d39e82","#c38970","#a97561","#796952")[depth]
    linear("brick",swatch)


def timber():
    def swatch(depth,along,across):
        if along==0: return "#746758"
        if depth==2 and along in (3,29):return "#64685d"
        if depth==2 and 13<=along<=20:return "#88735e"
        return ("#8c7f6a","#b5a086","#aa9379","#907a64","#716553")[depth]
    linear("timber",swatch)


def radius_stone():
    from math import atan2, hypot, pi
    ring=Image.new("RGBA",(64,64))
    for y in range(64):
        for x in range(64):
            u,v=(x-31.5)/29,(y-31.5)/19
            r=hypot(u,v)
            if not .82<=r<=1.04:continue
            angle=(atan2(v,u)/(2*pi))%1
            seam=min((angle*18)%1,1-(angle*18)%1)<.045
            col="#978b76" if seam else "#a49b84" if r>1 or r<.849 else "#deceb2" if r<.9 else "#c9b99e"
            ring.putpixel((x,y),tuple(bytes.fromhex(col[1:]))+(255,))
    atlas=Image.new("RGBA",(128,32))
    for index,(x,y) in enumerate(((0,0),(32,0),(32,32),(0,32))):
        atlas.paste(ring.crop((x,y,x+32,y+32)),(index*32,0))
    atlas.save(OUT/"radius_stone.png")


def flush_entry():
    from PIL import ImageDraw

    atlas = Image.new("RGBA", (64, 32))
    for index in range(2):
        tile = Image.new("RGBA", (32, 32))
        d = ImageDraw.Draw(tile)
        def slab(bounds, color):
            x0, y0, x1, y1 = bounds
            if index:
                bounds = (y0, x0, y1, x1)
            d.rectangle(bounds, fill=color)
        slab((6, 8, 25, 31), "#b8a990")
        slab((7, 8, 24, 31), "#d6c6ac")
        for y, joint in ((9, 18), (17, 13), (25, 20)):
            slab((7, y, 24, y), "#c6b79e")
            slab((joint, y + 1, joint, min(31, y + 7)), "#c6b79e")
        for left, right in ((0, 5), (26, 31)):
            slab((left, 14, right, 18), "#998a74")
            slab((left, 14, right, 15), "#d6c3a4")
            slab((left, 16, right, 17), "#c3ae91")
        atlas.paste(tile, (32 * index, 0))
    atlas.save(OUT / "flush_entry.png")


if __name__=="__main__":
    brick()
    timber()
    radius_stone()
    flush_entry()
