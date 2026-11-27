from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new('RGBA',(64,16))
pen = ImageDraw.Draw(image)
# The concrete cut stays straight while loose aggregate spills over it.
pen.line((0,7,63,7),fill='#ad9e88')
for a,b in [(0,10),(14,29),(33,49),(55,63)]:
    pen.line((a,8,b,8),fill='#d6c9b1')
for x,y,w in [(4,5,2),(6,7,1),(11,9,3),(13,11,1),(25,5,2),
              (32,8,3),(34,10,1),(47,5,1),(50,9,2),(61,6,1)]:
    pen.line((x,y+1,x+w,y+1),fill='#b3a58e')
    pen.line((x,y,x+w-1,y),fill='#e1d5bf')
image.save(Path(__file__).with_name('edge.png'))
