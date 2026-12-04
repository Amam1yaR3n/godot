"""Button-like flower heads over the fork of a prostrate frogfruit runner."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im=Image.new("RGBA",(47,23))
d=ImageDraw.Draw(im)
stem,edge,top="#8f8269","#697e59","#96a975"
d.line([(2,18),(10,15),(15,16),(23,13),(32,13),(39,9),(44,5)],fill=stem)
d.line([(10,15),(8,12),(12,8),(19,6)],fill=stem)
d.line([(16,16),(20,19),(28,19)],fill=stem)
for x,y,side in [(4,18,-1),(8,15,1),(11,11,-1),(15,8,1),(15,16,-1),
                   (20,19,1),(24,13,-1),(30,13,1),(37,10,-1),(42,7,1)]:
    d.polygon([(x,y),(x-3,y-1),(x-4,y-3),(x-2,y-4),(x,y-3)],fill=top,outline=edge)
    d.polygon([(x,y),(x+2,y+side*2),(x+4,y+side*2),(x+4,y),(x+2,y-side)],fill="#859c68",outline=edge)
    d.point((x-2,y-3),fill="#a6b581")
for x,y,root in [(8,10,15),(20,4,13),(33,7,12)]:
    d.line((x,y+1,x-1,root),fill="#748359")
    d.ellipse((x-2,y-1,x+2,y+1),fill="#b4aa91")
    d.line((x-2,y,x+1,y+1),fill="#e9dfc4")
    d.line((x,y-2,x+1,y-1),fill="#8b7572")
im.save(HERE/"sprite.png")
