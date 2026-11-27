"""Native pixels for beach wrack, worn asphalt and a brown pelican perched on a piling."""
from math import cos, pi, sin
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent


def pelican(pose):
    im = Image.new("RGBA", (36, 33))
    d = ImageDraw.Draw(im)
    ink, dark, wing, feather = "#564e47", "#71675a", "#918474", "#aa9c85"
    buff, ivory, bill = "#d6bd91", "#eee1ba", "#c5a168"

    def shape(points, color):
        d.polygon(points, fill=color, outline=ink)

    # The feet stay on the crown while the head moves to and from the folded wing.
    for x in (18, 22):
        d.line((x,23,x-1,27), fill=ink, width=2)
        d.line((x-3,27,x+1,27), fill=ink)
    shape([(13,14),(18,12),(22,13),(26,17),(29,21),(32,23),(26,23),
           (23,25),(17,25),(13,22),(11,18)], dark)
    shape([(15,14),(19,13),(23,15),(26,18),(30,22),(24,21),(26,23),
           (20,22),(16,20),(14,17)], wing)
    d.line([(16,15),(19,15),(24,18)],fill=feather,width=2)
    d.line([(19,18),(22,19),(25,21)],fill="#796f63")
    d.line([(20,16),(24,18),(27,20)],fill=feather)

    if pose < 3:
        # Head and bill tilt at the neck, with a broad lower pouch and hooked tip.
        h=[0,1,2][pose]
        shape([(13,9+h),(17,9+h),(18,13),(16,15),(15,19),(13,20),
               (11,18),(10,15),(11,12+h)],buff)
        shape([(12,6+h),(15,5+h),(17,6+h),(18,8+h),(17,11+h),(14,12+h),
               (11,11+h),(10,9+h)],ivory)
        shape([(12,9+h),(14,11+h),(12,14+h),(7,17+h),(3,18+h),(2,18+h),
               (5,15+h),(10,10+h)],bill)
        d.line([(11,10+h),(7,14+h),(3,17+h)],fill="#dbbd83")
        d.point((13,8+h),fill="#453e37")
    else:
        # Tuck and preen, the warm long bill runs across the near wing.
        h=pose-3
        shape([(13,11+h),(17,11+h),(18,14),(15,17),(14,20),(11,19),
               (10,16),(11,13)],buff)
        shape([(13,8+h),(16,7+h),(19,8+h),(20,11+h),(18,13+h),
               (15,13+h),(12,11+h)],ivory)
        shape([(18,10+h),(21,12+h),(25,17+h),(24,18+h),(21,16+h),
               (18,14+h),(17,12+h)],bill)
        d.point((17,9+h),fill="#453e37")
    return im


def wrack(kind, direction):
    rng=Random(280+kind)
    im=Image.new("RGBA",(33,33))
    d=ImageDraw.Draw(im)
    angle=pi*(direction+1)/6
    def xy(t,n):
        return (round(16+t*cos(angle)-n*sin(angle)),round(16+t*sin(angle)+n*cos(angle)))
    for stem in range([2,3,4,5][kind]):
        start=rng.uniform(-10,-4)
        end=start+rng.uniform(7,17)
        drift=rng.uniform(-2.4,2.4)
        shade=rng.choice(["#806d48","#756948","#9c804b"])
        curve=[(t,drift+sin(t*.4+stem)*1.35) for t in range(round(start),round(end)+1,2)]
        d.line([xy(t,n) for t,n in curve],fill=shade)
        for j,(t,n) in enumerate(curve[1:-1]):
            side=1 if (j+stem)%2 else -1
            tip=xy(t+1.8,n+side*rng.uniform(1.7,3.6))
            d.line([xy(t,n),tip],fill=rng.choice([shade,"#99834c","#a18b56"]))
            if (j+kind)%3==0:d.point((tip[0]+1,tip[1]),fill="#c09e5f")
    return im


def asphalt(kind, variant):
    rng=Random(631+variant)
    im=Image.new("RGBA",(42,22))
    d=ImageDraw.Draw(im)
    if kind=="oil":
        # Diffuse remnants and darker overlapping drops, including absorbent dry edges.
        for j in range(11):
            x=round(rng.triangular(6,34,21))
            y=round(rng.triangular(5,17,11))
            rx=rng.randint(1,5) if j<6 else rng.randint(1,3)
            ry=max(1,rx//2)
            d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=(71,65,70,rng.choice((48,65,78,92))))
        d.line([(18,11),(20,10),(23,10)],fill=(102,91,100,102))
    else:
        x,y=rng.randint(2,6),rng.randint(2,6)
        r,b=rng.randint(32,39),rng.randint(15,19)
        poly=[(x+2,y),(r-4,y+1),(r,y+3),(r-1,b-3),(r-3,b),(x+6,b-1),(x,b-3),(x+1,y+2)]
        d.polygon(poly,fill=(97,103,101,124),outline=(100,100,91,152))
        for j in range(16):
            d.point((rng.randint(x+4,r-4),rng.randint(y+3,b-3)),
                    fill=rng.choice(((92,96,91,100),(145,143,131,160))))
    return im


def atlas(name, frames):
    w,h=frames[0][0].size
    im=Image.new("RGBA",(w*len(frames[0]),h*len(frames)))
    for y,row in enumerate(frames):
        for x,frame in enumerate(row):im.paste(frame,(x*w,y*h))
    im.save(ROOT/(name+".png"))


if __name__=="__main__":
    # A long look over the water, then a single short bout of preening.
    atlas("pelican",[[pelican(p)] for p in (0,0,0,0,0,1,2,3,4,3,4,3,2,1,0,0)])
    atlas("wrack",[[wrack(k,d) for k in range(4)] for d in range(5)])
    for kind in ("oil","patch"):
        atlas(kind,[[asphalt(kind,k) for k in range(4)]])
