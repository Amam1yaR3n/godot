from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new("RGBA",(64,32))
d = ImageDraw.Draw(image)
paint = "#efe5c9"
for left in (1,33):
    d.line([(left,26),(left,17),(left+28,17),(left+28,26)],fill=paint)
    x = left+14
    tip = 19 if left==1 else 25
    base = 25 if left==1 else 19
    dy = 1 if tip<base else -1
    d.line((x,base,x,tip),fill=paint,width=2)
    d.line([(x-2,tip+2*dy),(x,tip),(x+2,tip+2*dy)],fill=paint)
image.save(Path(__file__).with_name("boarding_edge.png"))
