from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new('RGBA',(64,16))
pen = ImageDraw.Draw(image)
# Dust collects against the lower lip of each slab in shallow scallops.
for x in range(64):
    lip = 7 + int(13 <= x < 23 or 46 <= x < 52)
    pen.line((x, lip-1, x, lip), fill='#95826c')
    pen.point((x, lip+1), fill='#b2a38b')
for a,b in [(1,8),(15,21),(29,41),(53,60)]:
    pen.line((a,9,b,9),fill='#d3c7af')
for x,y in [(3,5),(9,4),(13,5),(26,6),(39,4),(54,5),(60,5)]:
    pen.line((x,y,x+1,y),fill='#b7a388')
for x,y in [(6,11),(19,10),(32,12),(45,10),(58,11)]:
    pen.point((x,y),fill='#bbac93')
pen.line([(24,8),(26,9),(26,10),(29,11)],fill='#ad9f88')
image.save(Path(__file__).with_name('edge.png'))
