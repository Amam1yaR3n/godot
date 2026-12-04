"""Build the engine steam loop and the one-shot burst, in map pixels."""
import math
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def lobe(draw, x, y, radius, color, height=0.85):
    rx, ry = round(radius), round(radius * height)
    if rx < 1 or ry < 1:
        return
    x, y = round(x), round(y)
    draw.ellipse((x-rx, y-ry, x+rx, y+ry), fill=color)


def steam(i):
    im = Image.new("RGBA", (32, 40))
    draw = ImageDraw.Draw(im)
    for j in range(6):
        t = ((i / 12 + j / 6) % 1)
        x = 14 + 3.5 * math.sin(t*9) + 5*t
        y = 37 - t*33
        r = 1.5 + 4.5*t
        a = round(220 * min(1, t*12, (1-t)*3.7))
        lobe(draw, x+1, y+1, r, (177,184,179,a))
        lobe(draw, x, y, r, (232,233,220,a))
        lobe(draw, x-1, y-1, r*.68, (250,245,223,a))
    return im


def burst(i):
    im = Image.new("RGBA", (96, 88))
    d = ImageDraw.Draw(im)
    t = i / 10
    spread = 1 - (1-t)**3
    cx, cy = 48, 64
    for dx, dy, radius in [(-26,-9,10), (20,-22,13), (-13,-29,15), (8,-40,13), (30,-4,8)]:
        x, y = cx+dx*spread, cy+dy*spread-12*t
        r = radius*min(1,t*7)*(1-.5*t)
        a = round(220*min(1,(1-t)*2.2))
        lobe(d, x, y, r, (84,76,73,a))
        lobe(d, x-1, y-2, r*.82, (137,122,106,a))
    heat = max(0,1-t/.78)
    for dx,dy,r in [(-18,-9,13),(17,-12,14),(-7,-27,15),(4,-9,18),(0,0,13)]:
        x,y = cx+dx*spread,cy+dy*spread-t*10
        radius = r*min(1,.35+t*5)*math.sqrt(heat)
        lobe(d,x,y,radius,(181,79,52,255))
        lobe(d,x-1,y+1,radius*.78,(235,128,62,255))
        lobe(d,x-1,y+3,radius*.48,(255,196,99,255))
    lobe(d,cx,cy-4,11*heat,(255,232,157,255))
    for dx,dy in [(-42,-20),(36,-28),(-21,-43),(40,-6),(18,-49)]:
        x,y = cx+dx*spread,cy+dy*spread+8*t*t
        if .08 < t < .7:
            d.line((round(x-dx*.09),round(y-dy*.09),round(x),round(y)),
                   fill=(249,177,86,255),width=2 if t<.4 else 1)
    return im


def sheet(name, count, paint):
    frames = [paint(i) for i in range(count)]
    w,h = frames[0].size
    out = Image.new("RGBA", (count*w,h))
    for i, frame in enumerate(frames):
        out.paste(frame,(i*w,0))
    out.save(HERE / (name+".png"))


sheet("steam",12,steam)
sheet("burst",11,burst)
