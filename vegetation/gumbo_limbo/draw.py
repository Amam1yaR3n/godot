"""A forked copper trunk under loose tiers of compound foliage."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im=Image.new("RGBA",(101,97))
d=ImageDraw.Draw(im)
rim,bark,sun="#6e5147","#ad765c","#c78e6d"
def limb(path,width):
    d.line(path,fill=rim,width=width+2,joint="curve")
    d.line(path,fill=bark,width=width,joint="curve")
    d.line([(x-1,y-1) for x,y in path],fill=sun,width=max(1,width//3),joint="curve")
limb([(45,67),(36,57),(28,56),(20,50),(18,42)],6)
limb([(28,55),(27,44),(22,36)],3)
limb([(47,66),(56,53),(68,45),(74,32),(73,23)],7)
limb([(65,48),(74,46),(84,38)],4)
limb([(42,62),(45,47),(41,40),(39,27)],5)
limb([(42,45),(49,37),(55,29)],3)
d.polygon([(35,88),(40,84),(41,75),(43,67),(42,63),(37,59),(34,56),(40,57),
           (46,61),(51,58),(55,53),(58,52),(54,61),(51,67),(49,77),(49,83),
           (54,87),(50,88),(47,87),(44,90),(41,88)],fill=bark,outline=rim)
d.polygon([(38,86),(42,81),(44,70),(47,65),(48,62),(47,72),(45,80),(44,86)],fill=sun)
for x,y in [(43,76),(47,68),(42,82)]:
    d.polygon([(x-2,y+2),(x-1,y-1),(x+2,y-2),(x+1,y+1)], fill="#dfb48a")
    d.point((x-1,y+2),fill="#8c6454")
# Paint the deep canopy pads first. Individual sprays cross their forward rim.
def crown(x,y,rx,ry,light):
    edge="#536746"
    outline=[(-1,0),(-.91,-.45),(-.68,-.55),(-.56,-.86),(-.22,-.81),
             (0,-1),(.33,-.93),(.48,-.68),(.78,-.55),(.8,-.32),(1,-.02),
             (.89,.42),(.62,.38),(.46,.78),(.21,.67),(.02,.95),(-.22,.62),
             (-.5,.73),(-.67,.36),(-.91,.41)]
    from random import Random
    rng=Random(31*x+y)
    d.polygon([(round(x+a*rx)+rng.randrange(-1,2),round(y+b*ry)+rng.randrange(-1,2))
               for a,b in outline],fill="#76865b",outline=edge)
    shoulder=[(-.83,-.18),(-.59,-.46),(-.38,-.44),(-.19,-.72),(.12,-.66),
              (.32,-.47),(.56,-.38),(.66,-.16),(.4,-.18),(.19,.05),(-.17,.03),
              (-.42,.21),(-.6,.07)]
    d.polygon([(round(x+a*rx)+rng.randrange(-1,2),round(y+b*ry)) for a,b in shoulder],
              fill="#91a16d")
    for ox,oy,side in [(-.5,-.04,-1),(-.13,-.34,1),(.32,.02,1)]:
        a,b=round(x+ox*rx)+rng.randrange(-2,3),round(y+oy*ry)+rng.randrange(-2,3)
        for k in range(rng.choice((2,3))):
            u,v=a+side*k*3,b+k
            d.polygon([(u,v),(u+side,v-3),(u+side*4,v-4),(u+side*3,v-1)],fill=light)
            d.polygon([(u,v+1),(u+side*2,v+1),(u+side*3,v+3),(u+side*2,v+4)],fill="#98a36d")
for spec in [(39,23,15,11,"#adba7c"),(59,25,14,11,"#a6b179"),(75,13,20,11,"#b3bd84"),
             (23,32,17,10,"#afba7d"),(16,44,15,10,"#9eae72"),(78,34,16,10,"#adba80"),
             (48,40,18,10,"#b2bb7c")]:
    crown(*spec)
im.save(HERE/"sprite.png")
sh=Image.new("RGBA",im.size)
s=ImageDraw.Draw(sh)
s.polygon([(39,87),(47,83),(59,79),(62,75),(79,72),(88,74),(94,73),(99,78),(94,82),(97,85),(88,89),(78,89),(69,93),(55,92),(47,90)],fill=(57,68,48,53))
s.ellipse((39,85,54,90),fill=(55,60,47,74))
sh.save(HERE/"shadow.png")
