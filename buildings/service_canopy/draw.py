"""Native painted canvas and braces, with a clear unloading opening."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new('RGBA',(80,56))
p = ImageDraw.Draw(image)
timber = '#675949'
for x,side in ((7,1),(72,-1)):
    p.rectangle((x-2,3,x+2,53),fill='#a68d69',outline=timber)
    p.line((x-1,5,x-1,51),fill='#c1a782')
    p.rectangle((x-3,51,x+3,54),fill='#928a78',outline=timber)
    p.line((x,39,x+side*12,26),fill=timber,width=4)
    p.line((x,37,x+side*11,26),fill='#aa8e6b',width=2)
p.rectangle((7,5,72,9),fill='#997f61',outline=timber)
edge = '#836d4d'
p.polygon([(9,7),(70,7),(78,26),(78,32),(1,32),(1,26)],fill='#c6a267',outline=edge)
for i,(start,end) in enumerate(((10,21),(22,32),(33,46),(47,57),(58,69))):
    x1 = (3,18,33,47,61)[i]
    x2 = (17,32,46,60,76)[i]
    cream = i%2==1
    p.polygon([(start,8),(end,8),(x2,25),(x1,25)],fill='#ded2b0' if cream else '#c8a663')
    p.line((start,9,end,9),fill='#eee2bf' if cream else '#dfbc79')
    p.line((x1,24,x2,24),fill='#c4b799' if cream else '#ae8d56')
    p.rectangle((x1,28,x2,31),fill='#d3c4a0' if cream else '#b89658')
p.line((2,26,77,26),fill='#f0d7a4')
p.line((2,27,77,27),fill='#9c8461')
image.save(Path(__file__).with_name('sprite.png'))
