"""Draw each connectivity pattern on a 36 by 22 projected ground grid."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
W, D, H = 36, 22, 9
# Open connections in atlas order. Each tile is anchored at its front midpoint.
PORTS = ("EW", "NS", "NE", "ES", "SW", "WN", "E", "S", "W", "N")
STONE, SUN, EDGE = "#decbab", "#f2e1bf", "#776d5d"
SOIL = "#876d58"
LEAF, GREEN, LIGHT = "#4f6756", "#78916b", "#a2ad7d"


def foliage(d, x, y, bloom):
    # Low rosettes spread sideways, below the seat on either side of the bed.
    d.polygon([(x-6,y-2),(x-4,y-2),(x-5,y-5),(x-2,y-4),(x,y-2),
               (x+2,y-5),(x+5,y-6),(x+4,y-3),(x+7,y-4),(x+5,y),
               (x+2,y+1),(x-3,y+1)], fill=LEAF)
    d.polygon([(x-5,y-1),(x-7,y-4),(x-6,y-6),(x-4,y-6),(x-1,y-3),
               (x+1,y-4),(x+2,y-6),(x+4,y-6),(x+4,y-2),(x+2,y)],fill=GREEN)
    d.line((x-5,y-5,x-3,y-3),fill=LIGHT)
    d.line([(x-4,y-4),(x-2,y-3),(x-1,y-1)], fill=GREEN, width=2)
    d.line([(x+1,y-1),(x+3,y-3),(x+5,y-4)], fill=GREEN, width=2)
    d.line((x+2,y-3,x+4,y-5), fill=LIGHT)
    if bloom:
        dx, dy = x-1, y-5
        shade, petal, center = bloom
        d.polygon([(dx-3,dy-1),(dx-2,dy-3),(dx,dy-2),(dx+2,dy-3),
                   (dx+3,dy-1),(dx+2,dy+1),(dx,dy+2),(dx-2,dy+1)],fill=shade)
        d.line((dx-2,dy-1,dx,dy-2),fill=petal,width=2)
        d.line((dx+1,dy,dx+2,dy-2),fill=petal)
        d.line((dx,dy,dx+1,dy),fill=center)
        if bloom[0] == "#ad6359":
            d.rectangle((dx+2,dy+1,dx+4,dy+3),fill=shade)
            d.line((dx+2,dy+1,dx+4,dy+1),fill=petal)
            d.point((dx+3,dy+2),fill=center)


def module(ports, variant):
    im = Image.new("RGBA", (W, D+H))
    d = ImageDraw.Draw(im)
    # Floor of the planting channel continues to every open boundary.
    def soil(x, y):
        cx = 8 <= x < W-8
        cy = 5 <= y < D-6
        return ((cx and cy) or (cy and (("W" in ports and x<8) or ("E" in ports and x>=W-8)))
                or (cx and (("N" in ports and y<5) or ("S" in ports and y>=D-6))))
    for y in range(D):
        for x in range(W):
            if soil(x,y):
                color = SOIL if soil(x,y-1) else "#796450"
                if not soil(x-1,y):
                    color = "#907960"
            else:
                color = STONE
                if (("N" not in ports and y==1) or ("W" not in ports and x==1)):
                    color = SUN
                if soil(x,y-1):
                    color = SUN
                if (("W" not in ports and x==0) or ("E" not in ports and x==W-1)
                        or ("N" not in ports and y==0)):
                    color = EDGE
            d.point((x,y),fill=color)
    if "S" not in ports:
        # The cap projects one pixel past the brick face.
        for y,col in enumerate(("#ead8b6","#bba385","#ab9078","#927968",
                                 "#c69a83","#c69a83","#c69a83","#b18875",EDGE)):
            d.line((0,D+y,W-1,D+y),fill=col)
        d.line((14,D+4,14,D+6),fill="#a78070")
        for x,side in ((0,"W"),(W-1,"E")):
            if side not in ports:
                d.line((x,D-1,x,D+H-1),fill=EDGE)
                d.point((x,D-1),fill="#948371")
        # One fine joint on the sitting surface, away from the connection.
        joint = 10 if variant%2 else 25
        d.line((joint,D-5,joint,D-1),fill="#c7b397")
        d.line((joint,D+1,joint,D+2),fill="#aa907b")
    if "N" not in ports:
        d.line((25,1,25,3),fill="#c9b59a")
    for x,side in ((1,"W"),(W-8,"E")):
        if side not in ports and ("S" in ports or "N" in ports):
            d.line((x,11,x+6,11),fill="#c8b598")
    coral=("#ad6359","#de8a75","#f4cc8a")
    cream=("#b39c71","#f2dfaa","#dfad6c")
    if ports=="EW":
        foliage(d,7,13,coral)
        foliage(d,19,13,None)
        foliage(d,28,14,cream)
    elif ports=="NS":
        foliage(d,17,7,cream)
        foliage(d,19,19,coral)
    else:
        foliage(d,16 if "W" not in ports else 12,13,coral if variant%2 else cream)
        if "E" in ports:
            foliage(d,28,14,None)
        elif "W" in ports:
            foliage(d,24,13,None)
        if "S" in ports:
            foliage(d,18,20,None)
        if "N" in ports:
            foliage(d,19,7,None)
    return im


if __name__ == "__main__":
    atlas = Image.new("RGBA", (W*len(PORTS),D+H))
    for i,ports in enumerate(PORTS):
        atlas.paste(module(ports,i),(i*W,0))
    atlas.save(HERE/"modules.png")
