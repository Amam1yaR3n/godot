"""Native 72 × 64 painted timber shed, anchored at the front sill."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new('RGBA', (72,64))
p = ImageDraw.Draw(image)
outline = '#575b4e'
p.rectangle((5,22,66,61),fill='#97a38a',outline=outline)
for x in range(8,66,6):
    p.line((x,27,x,58),fill='#798975')
    p.line((x+1,28,x+1,58),fill='#abb49a')
p.rectangle((6,24,65,29),fill='#78816d')
p.rectangle((5,58,66,61),fill='#a59578',outline=outline)
p.rectangle((13,29,48,61),fill='#d3c19a',outline='#666352')
p.rectangle((16,32,45,59),fill='#bbaa88',outline='#756d58')
for x in (21,26,34,40):
    p.line((x,33,x,58),fill='#a49576')
p.line((30,32,30,59),fill='#6e6955')
for x,dx in [(18,10),(43,-10)]:
    p.line((x,55,x+dx,35),fill='#83785f',width=3)
    p.line((x,54,x+dx,34),fill='#d8c69d',width=2)
    for y in (34,55):
        p.rectangle((x-2,y,x+2,y+1),fill='#5c6258')
p.rectangle((28,44,33,46),fill='#5d6357')
p.rectangle((30,46,32,49),fill='#ae9768',outline='#716b50')
p.rectangle((51,32,62,40),fill='#d2c5a7',outline=outline)
for y in (34,36,38):
    p.line((53,y,60,y),fill='#697567')
p.polygon([(2,24),(6,12),(9,2),(63,2),(66,12),(70,24),(70,26),(2,26)],fill='#ae7761',outline='#66554d')
p.polygon([(9,3),(62,3),(65,12),(6,12)],fill='#9a6759')
for x in (14,26,38,50,60):
    p.line((x,4,x-2,12),fill='#855e53')
    p.line((x-2,15,x-4,23),fill='#926350')
    p.line((x-1,15,x-3,23),fill='#bd8b71')
p.line((6,13,65,13), fill='#d39f80')
p.line((3,24,69,24),fill='#c99778')
image.save(Path(__file__).with_name('sprite.png'))
