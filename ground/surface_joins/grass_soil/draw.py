from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new('RGBA',(64,16))
pen = ImageDraw.Draw(image)
# Alternating worn shoulders with small runners of rooted turf.
for x in range(64):
    y = (7,8,10,11,9,7,7,6,4,5,6,9,10,8,7,7)[x//4]
    pen.line((x,min(6,y)-1,x,y),fill='#a8ba91')
    pen.line((x,y+1,x,max(9,y+2)),fill='#b6aa89')
for x,y in [(6,8),(13,10),(25,6),(43,6),(51,10)]:
    pen.line((x-2,y,x,y+1,x+2,y),fill='#8f9d76')
    pen.line((x,y,x+1,y-2),fill='#b6c394')
for x,y in [(2,4),(18,13),(35,3),(56,12)]:
    pen.line((x,y,x+3,y),fill='#b69f83')
image.save(Path(__file__).with_name('edge.png'))
