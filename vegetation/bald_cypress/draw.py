"""Tiered deciduous sprays, fluted buttress and three emergent knees."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

from random import Random
im=Image.new("RGBA",(84,107))
d=ImageDraw.Draw(im)
rim,wood,light="#65594b","#947c64","#b39a79"
d.polygon([(19,98),(27,92),(31,83),(33,64),(35,26),(36,6),(38,25),(39,60),(40,82),
           (43,91),(50,96),(46,98),(41,96),(37,100),(33,97),(28,100),(26,97)],fill=wood,outline=rim)
d.polygon([(22,97),(29,92),(34,79),(35,67),(35,85),(32,94),(28,97)],fill=light)
d.line([(38,69),(37,86),(38,93),(41,96)],fill="#796555",width=2)
for y,side,w in [(78,-1,21),(73,1,27),(64,-1,27),(56,1,19),(49,-1,17),(40,1,15),(32,-1,11),(22,1,7)]:
    d.line([(36,y),(36+side*w//2,y-4),(36+side*w,y-10)],fill=rim,width=3)
    d.line([(36,y-1),(36+side*w//2,y-5),(36+side*w,y-10)],fill=wood)
def spray(x,y,w,h,side,seed):
    rng=Random(seed)
    def pt(a,b):return round(x+side*a*w),round(y+b*h)
    contour=[(0,0),(.13,-.38),(.31,-.53),(.43,-.65),(.67,-.55),(.85,-.28),(1,.10)]
    # An irregular curtain of soft hanging shoot tips, deeper toward the outside.
    for i in range(8,0,-1):
        t=i/9
        contour.extend([(t+.035,.08+.10*t),(t,.18+rng.random()*.30)])
    d.polygon([pt(a,b) for a,b in contour],fill="#7d9069",outline="#576f56")
    d.polygon([pt(a,b) for a,b in [(0,-.04),(.21,-.34),(.43,-.55),(.64,-.47),
               (.82,-.27),(.92,-.02),(.69,-.13),(.60,.06),(.45,-.07),(.27,.14),(.21,-.04)]],fill="#a2ae7b")
    for t in [.28,.50,.72]:
        d.line([pt(t,-.25),pt(t+.06,-.08),pt(t+.10,.13)],fill="#8e9e73")
for y,w,h,side,seed in [(64,31,16,1,8),(69,31,16,-1,12),(57,27,16,-1,1),
                        (52,29,16,1,2),(41,21,14,1,4),(43,23,15,-1,6),
                        (32,15,13,-1,7),(28,19,13,1,9),(20,12,12,-1,10),(16,12,12,1,11)]:
    spray(36,y,w,h,side,seed)
d.polygon([(28,20),(32,14),(32,11),(35,7),(36,2),(38,6),(39,12),(43,16),(44,19),
           (40,17),(39,21),(36,16),(34,19),(33,16)],fill="#8c9e73",outline="#5d7356")
d.line([(36,5),(35,11),(32,15)],fill="#acb589")
for x,y,w,h in [(53,99,4,8),(66,96,3,6),(73,101,2,4)]:
    d.polygon([(x-w,y),(x-w+1,y-2),(x-1,y-h),(x+1,y-h),(x+w-1,y-2),(x+w,y)],fill=wood,outline=rim)
    d.line([(x-1,y-2),(x,y-h+1)],fill=light)
im.save(HERE/"sprite.png")
sh=Image.new("RGBA",im.size)
s=ImageDraw.Draw(sh)
s.polygon([(22,98),(34,93),(52,88),(60,84),(75,83),(81,85),(76,89),(80,90),(70,94),(55,97),(43,101),(32,101)],fill=(60,71,56,45))
s.ellipse((26,95,48,101),fill=(62,65,54,60))
sh.save(HERE/"shadow.png")
