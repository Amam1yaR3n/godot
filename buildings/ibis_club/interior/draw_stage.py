"""Native stage fittings for the Ibis cabaret and the smaller Inlet Sloop stage."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"art_tools"))
from urban_pixel import pixel_lettering

WINE, SEAM, DEEP = "#a06662", "#794e50", "#654a4c"
FOLD, LIGHT = "#b67d6d", "#c9947c"
BRASS, GOLD = "#b49366", "#dfc295"


def tile(w,h):
    im = Image.new("RGBA",(w,h))
    return im, ImageDraw.Draw(im)


def backdrop():
    image,d = tile(184,58)
    d.rectangle((0,0,183,57), fill="#925f5e",outline=SEAM)
    widths = (11,15,10,13)
    x=1
    for i in range(16):
        width=widths[i%4]
        d.polygon([(x+2,1),(x+width-3,1),(x+width-5,56),(x,56)], "#9f6a64")
        d.line((x+width-2,3,x+width-4,55), "#87585a", width=2)
        x+=width
        if x >= 182:
            break
    return image


def swag(w,h):
    image,d = tile(w,h)
    def curve(inset,depth):
        # Parabolic cloth edge, sampled directly on the native pixel grid.
        span=w-1-2*inset
        return [(x,round(2+depth*(1-((x-inset)*2/span-1)**2)))
                for x in range(inset,w-inset)]
    hem=curve(1,h-4)
    d.polygon([(1,1),(w-2,1),*reversed(hem)], WINE, SEAM)
    d.line(hem,BRASS)
    d.line(curve(3,h-6),DEEP)
    d.line(curve(5,(h-5)*.70),FOLD)
    d.line(curve(6,(h-6)*.50),SEAM)
    d.line(curve(8,(h-7)*.35),LIGHT)
    for x in (0,w-4):
        d.rounded_rectangle((x,0,x+3,4),1,fill=BRASS,outline=SEAM)
        d.point((x+1,1),GOLD)
    return image


def side_curtain(w,h,right):
    image,d=tile(w,h)
    # Keep the folds turned towards the left-hand light on both sides.
    def pts(points):
        return [(round((1-u if right else u)*(w-1)),round(v*(h-1))) for u,v in points]
    d.polygon(pts([(0,.03),(.96,.03),(.94,.19),(.78,.38),(.60,.53),(.30,.65),
                   (.29,.69),(.51,.91),(.55,.97),(.41,.99),(.27,.97),(.16,1),(0,.97)]),WINE,SEAM)
    d.polygon(pts([(.55,.06),(.75,.06),(.65,.26),(.41,.47),(.17,.62),
                   (.33,.44),(.48,.26)]), SEAM if right else FOLD)
    d.line(pts([(.86,.11),(.74,.31),(.47,.51),(.22,.62)]),FOLD if right else LIGHT)
    d.line(pts([(.30,.1),(.25,.36),(.12,.57)]),FOLD if right else SEAM)
    d.line(pts([(.18,.70),(.23,.85),(.22,.96)]),DEEP)
    d.line(pts([(.23,.70),(.32,.88),(.41,.96)]),FOLD)
    d.line(pts([(.03,.62),(.15,.65),(.33,.66)]), BRASS,width=2)
    d.line(pts([(.03,.61),(.22,.64)]),GOLD)
    d.line(pts([(.25,.66),(.37,.72),(.35,.77)]),BRASS)
    d.line(pts([(.32,.75),(.31,.80)]),GOLD,width=2)
    return image


def brass_ibis():
    image,d = tile(32,23)
    edge,shade,gold="#8f6c50","#b38859","#dfb778"
    d.polygon([(1,17),(5,11),(9,8),(14,7),(17,8),(19,7),(17,5),(17,3),(19,1),
               (22,0),(25,1),(26,3),(25,5),(22,5),(21,6),(23,9),(22,12),
               (19,15),(15,17),(10,17),(7,19),(5,19),(6,17)],gold,edge)
    d.polygon([(3,16),(7,12),(12,9),(16,9),(15,12),(12,15),(7,16)], "#edc58a")
    d.line([(7,16),(11,15),(15,13)],shade)
    d.line([(21,2),(23,1),(25,2)],"#f1d29c")
    d.point((23,3),"#6e5546")
    d.line([(25,3),(28,4),(30,6),(31,9)],edge)
    d.line([(26,3),(28,4),(30,6)],gold)
    for x in (11,16):
        d.line([(x,17),(x-1,20),(x+2,20)],shade)
    d.rounded_rectangle((5,20,21,22),1,fill=shade,outline=edge)
    d.line((7,20,19,20),gold)
    return image


def platform():
    image,d = tile(198,43)
    edge, face = "#86674f","#b38664"
    d.rounded_rectangle((0,7,197,42),14,fill=face,outline=edge)
    for x in range(12,190,10):
        y=32 if x<20 or x>178 else 34
        d.line((x,y,x,40),"#a0785f")
        d.line((x+1,y+1,x+1,39),"#bc906b")
    d.rounded_rectangle((0,0,197,34),13,fill="#c39e79",outline=edge)
    d.rectangle((2,0,195,15),fill="#c39e79")
    d.line((2,0,195,0),edge)
    for row,(y,left,right) in enumerate([(7,3,194),(15,1,196),(24,3,194)]):
        d.line((left,y,right,y),"#b48d6b")
        for x in range(18+row*23,right-1,68):
            d.line((x,y+1,x,min(31,y+7)),"#b99271")
    d.line([(1,22),(3,27),(7,31),(13,33),(183,33),(191,30),(195,26)],
           "#d9b58a")
    d.line([(1,27),(5,32),(12,36),(185,36),(192,33),(196,29)], "#9a785a")
    return image


def draw():
    backdrop().save(HERE/"stage_backdrop.png")
    platform().save(HERE/"stage_platform.png")
    brass_ibis().save(HERE/"brass_ibis.png")
    name,d = tile(38,7)
    pixel_lettering(d,1,1,"IBIS CLUB","#e9cb9c")
    name.save(HERE/"ibis_letters.png")
    light,d = tile(4,3)
    d.rounded_rectangle((0,0,3,2),1,fill=BRASS,outline="#96795f")
    d.line((1,1,2,1),GOLD)
    light.save(HERE/"footlight.png")
    for prefix,w,h,sw,sh in (("club",23,57,47,17),("inlet",15,46,43,12)):
        swag(sw,sh).save(HERE/(prefix+"_swag.png"))
        for direction in ("west","east"):
            side_curtain(w,h,direction=="east").save(HERE/(prefix+"_"+direction+"_curtain.png"))


if __name__ == "__main__":
    draw()
