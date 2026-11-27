from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new('RGBA',(64,16))
pen = ImageDraw.Draw(image)
# Thin bedding seam, one chipped lip, two different clumps of grass.
pen.line((0,7,63,7),fill='#95967b')
pen.line((0,8,63,8),fill='#c8bd9d')
pen.line((19,8,23,8,23,9,25,9),fill='#a9a18a')
pen.point((24,10),fill='#d6c7a7')
for x,reach in [(10,3),(39,2),(54,1)]:
    pen.line((x-2,6,x,8,x+reach,5),fill='#80936e')
    pen.line((x,7,x+1,5),fill='#adb992')
image.save(Path(__file__).with_name('edge.png'))
