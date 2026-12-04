"""Three printed menu icons at the dimensions of the shared lightbox insert."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
im = Image.new("RGB",(72,20),"#f3dfb8")
d = ImageDraw.Draw(im)
for x in (23,48):
    d.line((x,1,x,18),fill="#d6b996")


def burger(x,y,w):
    right=x+w
    d.rounded_rectangle((x+1,y+6,right-1,y+10),2,fill="#d19b60",outline="#9a724f")
    d.rounded_rectangle((x,y+5,right,y+8),1,fill="#76503d")
    d.polygon([(x,y+5),(right,y+5),(right-2,y+6),(x+w//2,y+8),(x+3,y+6)],
              fill="#edb954")
    d.line((x+2,y+4,right-2,y+4),fill="#7d935b",width=2)
    d.pieslice((x,y-1,right,y+9),180,360,fill="#d99e5a",outline="#a47448")
    d.point((x+4,y+1),fill="#f6dd9c")


burger(4,4,15)
burger(25,6,12)
for x,y in ((38,5),(40,3),(42,6),(44,4)):
    d.line((x,y,x,y+6),fill="#c2914c",width=2)
    d.point((x,y),fill="#f1c16a")
d.polygon([(36,9),(46,9),(45,16),(38,16)],fill="#bc7359",outline="#965644")
d.line((39,11,43,12),fill="#efd6a2")
d.line([(60,6),(62,2),(65,2)],fill="#a75f4c",width=2)
d.polygon([(54,6),(66,6),(64,17),(56,17)],fill="#bc705a",outline="#8e5546")
d.line((54,6,66,6),fill="#bbac8b",width=2)
d.line((55,6,65,6),fill="#faf0d4")
d.line([(57,10),(60,12),(63,10)],fill="#efc36c")
im.save(HERE/"gull_menu.png")
