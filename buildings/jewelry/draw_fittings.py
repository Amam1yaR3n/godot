"""Native-pixel jewellery case goods and their removable velvet mounts."""
from math import cos, sin, pi
from PIL import Image, ImageDraw

SILVER = ("#535963", "#a8afb0", "#f0eade")
GOLD = ("#896744", "#d1a15f", "#ffe1a0")


def sprite(kind, metal=SILVER, gem="#75a79a"):
    im = Image.new("RGBA", (24, 24))
    p = ImageDraw.Draw(im)
    dark, mid, light = metal
    if kind in ("ring", "earring", "bangle"):
        rect = (4, 6, 19, 19) if kind == "bangle" else (7, 8, 17, 18)
        p.ellipse(rect, outline=dark, width=3)
        l,t,r,b = rect
        p.arc((l+1,t+1,r-1,b-1), 12, 275, mid, 2)
        p.arc((l+1,t+1,r-1,b-1), 195, 250, light)
        if kind == "ring":
            p.polygon([(8,8),(10,5),(14,5),(16,8),(12,12)],gem,dark)
            p.line((10,6,13,6),light)
        if kind == "earring":
            p.arc((10,2,15,11),165,450,mid)
            p.ellipse((10,14,14,19),fill=light,outline=dark)
    elif kind in ("chain","pearls","pendant"):
        points=[(round(12+8*cos(a*pi/16)),round(6+11*sin(a*pi/16))) for a in range(17)]
        p.line(points,dark,3)
        for n,(x,y) in enumerate(points):
            if n%2==0:
                p.rectangle((x-1,y-1,x+1,y+1),mid)
                p.point((x-1,y-1),light)
        if kind=="pendant":
            p.polygon([(12,15),(16,18),(12,22),(8,18)],gem,dark)
            p.point((11,18),light)
    elif kind=="brooch":
        for x,y in [(8,9),(15,9),(8,15),(15,15)]:
            p.ellipse((x-4,y-4,x+4,y+4),mid,dark)
            p.arc((x-3,y-3,x+3,y+3),185,260,light)
        p.polygon([(12,7),(17,12),(12,17),(7,12)],gem,dark)
        p.line((10,11,12,9),light)
    elif kind in ("watch","pocket","chrono"):
        if kind=="pocket":
            p.arc((3,0,13,11),30,230,mid,2)
            p.ellipse((10,1,15,7),outline=dark)
            p.line((12,5,12,8),mid,2)
        else:
            p.rounded_rectangle((8,0,15,23),2,"#88674f",dark)
            for y in [2,4,19,21]:p.point((11,y),mid)
        p.ellipse((4,5,20,20),mid,dark)
        p.ellipse((6,7,18,18),"#e0d9bc",dark)
        p.line([(9,10),(12,13),(15,9)],dark)
        p.point((12,8),dark);p.point((12,17),dark)
        if kind=="chrono":p.ellipse((13,12,16,15),outline=dark)
    elif kind=="strap":
        p.rounded_rectangle((7,1,15,22),2,"#966f55",dark)
        p.rectangle((7,2,15,7),outline=mid,width=2)
        for y in (11,14,17):p.point((11,y),dark)
        p.line((8,9,8,19),"#baa182")
    elif kind=="parcel":
        p.polygon([(2,7),(17,4),(22,7),(21,18),(5,20),(2,17)],"#c7a77d",dark)
        p.line([(3,8),(12,13),(21,7)],"#987c61")
        p.line([(10,6),(12,18)],mid)
        p.rectangle((13,9,18,14),"#e6d7b5",dark)
    else:
        raise ValueError(kind)
    return im


def display(kinds, colors, metal=SILVER, mount="tray", gem="#75a79a"):
    """One case in full, picked and empty states; merchandise sits inside the glass."""
    wood, trim, velvet, highlight = colors
    sheet=Image.new("RGBA",(76*3,54))
    for state in range(3):
        im=Image.new("RGBA",(76,54)); p=ImageDraw.Draw(im)
        p.rectangle((3,24,72,51),wood,"#55463e")
        for x in (5,67):p.rectangle((x,48,x+4,53),trim,"#55463e")
        p.rectangle((6,34,69,47),trim,"#695443")
        for l,r in [(8,35),(39,67)]:
            p.rectangle((l,36,r,45),wood,"#725743")
            p.line((l+4,38,r-4,38),trim)
        p.polygon([(1,29),(4,5),(71,5),(74,29),(73,34),(2,34)],trim,"#55463e")
        p.rectangle((4,6,71,28),"#a9b5ae","#677977")
        p.rectangle((6,9,69,27),velvet,"#65525a")
        for i,kind in enumerate(kinds):
            x=8+i*20
            if mount=="neck":
                p.polygon([(x,24),(x+3,19),(x+2,11),(x+6,7),(x+12,7),(x+15,11),(x+14,18),(x+18,24)],highlight,"#65525b")
            elif mount=="rod":
                p.rounded_rectangle((x-1,14,x+20,19),2,trim,"#785f50")
                if i!=1:p.rectangle((x+7,19,x+10,24),trim)
            elif mount=="box":
                p.rectangle((x,7,x+17,25),trim,"#705748");p.rectangle((x+2,9,x+15,16),highlight)
                p.rectangle((x+2,18,x+15,23),velvet)
            elif mount=="stand":
                p.line((x+9,9,x+9,24),trim,2);p.line((x+2,10,x+16,10),trim,2);p.line((x+5,24,x+13,24),trim)
            elif mount=="cushion":
                p.rounded_rectangle((x+1,7,x+17,25),4,highlight,"#66554f")
                p.line((x+3,23,x+14,23),velvet)
            else:
                p.rectangle((x,13,x+18,25),highlight,"#735f66")
                p.line((x+3,23,x+15,23),velvet)
            if state==0 or (state==1 and i==2):
                im.alpha_composite(sprite(kind,metal,gem), (x-2,4))
        p.line((3,30,72,30),"#e2d3af");p.line((5,7,12,7),"#e5e7d7")
        p.line((5,11,10,6),"#dde0d0");p.line((63,26,68,21),"#c1d5ce")
        sheet.alpha_composite(im,(state*76,0))
    return sheet


def breakable_glass(path):
    """Draw tempered glass states at native case resolution; broken fragments leave visible gaps."""
    atlas=Image.new("RGBA",(76*3,62))
    for frame in (1,2):
        im=Image.new("RGBA",(76,62));p=ImageDraw.Draw(im)
        if frame==1:
            for chain in [[(20,7),(24,12),(30,12),(34,18)],[(8,24),(17,21),(25,22),(34,18)],
                          [(34,18),(38,24),(45,26)],[(34,18),(41,13),(51,12),(55,7)],
                          [(34,18),(42,18),(50,20),(58,17)]]:
                p.line(chain,"#c7d9d2")
        else:
            for shard in [[(7,6),(16,6),(9,11)],[(50,7),(69,7),(66,15),(60,10),(55,12)],
                          [(5,23),(11,19),(9,25)],[(60,27),(66,18),(70,26)],
                          [(18,53),(25,54),(21,57)],[(56,56),(62,54),(60,58)]]:
                p.polygon(shard,"#a6bcb4","#718e86");p.line(shard[:2],"#e2e6d8")
        atlas.alpha_composite(im,(76*frame,0))
    atlas.save(path)


def sill(p,l,r,y,trim,glass,lining,goods):
    if r-l<22:return
    p.rectangle((l,y-10,r,y+1),trim,"#655b50")
    p.rectangle((l+2,y-9,r-2,y-2),glass,"#788c83")
    p.line((l+3,y-2,r-3,y-2),lining)
    for i,kind in enumerate(goods):
        x=round(l+(i+.5)*(r-l)/len(goods))
        if kind in ("pocket","chrono","watch"):
            p.ellipse((x-3,y-8,x+3,y-2),"#dfc89e","#857458");p.point((x,y-5),"#716958")
        elif kind in ("pearls","chain"):
            p.arc((x-4,y-10,x+4,y-3),0,180,"#e0d7bc",2)
        else:
            p.polygon([(x,y-8),(x+3,y-5),(x,y-2),(x-3,y-5)],lining,"#9a886c")
    p.line((l+3,y-6,l+6,y-9),"#dae2d4")


def opening_strip(folder, key, *, old_iron=False):
    """Frames between the artist's closed and open poses, hinged safe or sliding till."""
    source=Image.open(folder/(key+".png")).convert("RGBA")
    w,h=source.width//3,source.height
    closed=source.crop((0,0,w,h));opened=source.crop((w,0,2*w,h))
    strip=Image.new("RGBA",(w*7,h))
    for frame in range(7):
        t=frame/6
        if frame==0:im=closed.copy()
        elif frame==6:im=opened.copy()
        elif key=="cashier":
            im=closed.copy()
            x=39 if old_iron else 43
            drawer=opened.crop((x,30,72 if old_iron else 74,41))
            depth=max(1,round(11*t))
            im.alpha_composite(drawer.crop((0,11-depth,drawer.width,11)),(x,30))
        else:
            im=opened.copy()
            pen=ImageDraw.Draw(im)
            hinge=18 if not old_iron else 17
            pen.rectangle((0,0,hinge-1,h-1),fill=(0,0,0,0))
            top=14 if not old_iron else 16
            edge=round(hinge+26*cos(pi*0.80*t));rise=round(6*sin(pi*0.80*t))
            pen.polygon([(hinge,top),(edge,top-rise),(edge,46-rise),(hinge,46)],"#839088","#514f48")
            a=round(hinge+(edge-hinge)*0.25);b=round(hinge+(edge-hinge)*0.78)
            pen.line([(a,top+4),(b,top+3-rise//2),(b,41-rise//2),(a,42),(a,top+4)],"#abb09b")
            pen.line((b,top+10-rise//2,b,top+18-rise//2),"#d4c5a7",2)
        strip.alpha_composite(im,(w*frame,0))
    strip.save(folder/(key+"_opening.png"))
