"""Grass tongues and pale shell chips at the edge of a gravel path (1×)."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new('RGBA',(64,16))
pen = ImageDraw.Draw(image)
for x in range(64):
    y = (6,6,7,8,8,9,8,7,7,6,5,6,7,8,7,6)[x//4]
    pen.line((x,y-2,x,y),fill='#a8bd93')
    pen.line((x,y+1,x,y+2),fill='#c6b99e')
for x,y in [(3,6),(17,9),(34,6),(45,5),(58,7)]:
    pen.line((x-1,y-2,x+2,y+1),fill='#82976f')
    pen.line((x+1,y+1,x+4,y-1),fill='#8ea27c')
for x,y in [(9,11),(11,12),(28,10),(39,3),(52,10),(62,9)]:
    pen.line((x,y,x+1,y),fill='#dfd3be')
    pen.point((x,y+1),fill='#b4a68f')
image.save(Path(__file__).with_name('edge.png'))
