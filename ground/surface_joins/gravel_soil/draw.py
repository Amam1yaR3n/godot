from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new('RGBA',(64,16))
pen = ImageDraw.Draw(image)
from random import Random
rng = Random(706)
for x in range(64):
    lip = (8,7,6,7,8,10,9,8)[x//8]
    for y in range(4,14):
        if rng.random() < max(0,min(1,(lip+3-y)/7)):
            pen.point((x,y),fill=rng.choice(('#cfbfa7','#c4b297','#c9b69a')))
for x,y in [(4,9),(14,11),(19,6),(34,8),(41,5),(52,12),(58,9)]:
    pen.line((x,y,x+2,y),fill='#dfd1b7')
    pen.point((x+1,y+1),fill='#ae9d82')
pen.line((24,12,29,12),fill='#b29c80')
pen.line((45,10,48,10),fill='#b7a589')
image.save(Path(__file__).with_name('edge.png'))
