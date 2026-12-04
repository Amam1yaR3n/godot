"""Sea-green maitre d' station, with brass bell and open reservation book."""
from pathlib import Path
from PIL import Image, ImageDraw

im=Image.new("RGBA",(60,37))
d=ImageDraw.Draw(im)
edge,green,gold="#536d61","#779686","#c5a273"
d.rounded_rectangle((1,7,58,36),5,fill=gold,outline="#8e795a")
d.rounded_rectangle((1,6,58,32),4,fill=green,outline=edge)
for x in (4,8,13,48,53,56):
    d.line((x,13,x,29 if x in (4,56) else 31),fill="#638475")
d.rounded_rectangle((16,17,44,30),2,fill="#648476",outline=gold)
d.polygon([(24,22),(26,20),(28,21),(30,19),(32,20),(34,20),(36,22),(31,27),(29,27)],fill="#d4b177",outline="#a88d61")
for x in (27,30,33):
    d.line((x,21,30,26),fill="#e6c995")
d.rounded_rectangle((0,5,59,14),4,fill="#c8b697",outline="#978971")
d.rounded_rectangle((0,2,59,12),4,fill="#e4d5b8",outline="#a5967e")
d.line((4,4,53,4),fill="#f1e2c5")
d.polygon([(7,0),(14,0),(17,2),(20,1),(28,1),(26,10),(18,9),(15,10),(5,8)],fill="#f2dfb9",outline="#96795a")
d.line((16,2,15,8),fill="#baa282")
for x in (9,20):
    for y in (3,5):
        d.line((x,y,x+4,y),fill="#c8ad86")
d.ellipse((41,7,51,10),fill="#a68657",outline="#977a53")
d.pieslice((42,3,50,10),180,360,fill="#d4b077",outline="#a68b61")
d.point((46,2),fill="#8c795c")
d.point((45,4),fill="#efcd93")
im.save(Path(__file__).with_name("host_desk.png"))
