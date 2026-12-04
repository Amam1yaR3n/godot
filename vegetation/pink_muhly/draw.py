"""Fine panicles above an arched basal crown. Each panicle has open air."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im=Image.new("RGBA",(52,45))
d=ImageDraw.Draw(im)
for root, joint, tip in [((18,38),(10,22),(9,12)),((20,38),(16,17),(19,7)),
                        ((22,37),(26,14),(34,2)),((24,38),(33,19),(44,10)),
                        ((25,38),(36,26),(48,20)),((20,38),(23,24),(29,16))]:
    x,y=joint
    u,v=tip
    d.line([root,joint,tip],fill="#92916d")
    for k,reach in [(1,6),(3,5),(5,4),(7,2)]:
        t=k/9
        a,b=round(x+(u-x)*t),round(y+(v-y)*t)
        for side in [-1,1]:
            ex,ey=a+side*reach+2,b-3-(k%3)
            d.line([(a,b),(ex,ey)],fill="#b79393")
            d.line([(ex,ey),(ex+side,ey-1)],fill="#cdabaa")
    d.point((u,v),fill="#dbb9b4")
for tx,ty,bx,by in [(2,34,8,27),(5,40,11,32),(8,22,15,25),(14,20,19,26),
                      (27,19,25,25),(34,24,29,25),(41,27,32,25),(43,35,35,30),
                      (35,39,31,33),(29,41,28,35),(12,42,15,35)]:
    rx=18+tx//6
    d.polygon([(rx,39),(bx-1,by),(tx,ty),(bx+1,by+1),(rx+2,40)],fill="#849170",outline="#69795d")
    d.line([(tx,ty),(bx,by),(rx,36)],fill="#a2ab80")
im.save(HERE/"sprite.png")
sh=Image.new("RGBA",im.size)
ImageDraw.Draw(sh).ellipse((12,38,45,43),fill=(65,69,54,46))
sh.save(HERE/"shadow.png")
