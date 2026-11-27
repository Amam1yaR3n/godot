"""Native U-shaped back lane bin store. Bins are the shared WheelieBin scene."""
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).parent
back = Image.new('RGBA',(88,52))
p = ImageDraw.Draw(back)
ink = '#625c50'
p.rectangle((6,5,81,28),fill='#a99a80',outline=ink)
p.rectangle((7,22,80,27),fill='#b8b1a0',outline='#857e6f')
for y in (11,16,21):
    p.line((8,y,79,y),fill='#837763')
    p.line((9,y+1,78,y+1),fill='#b9a88b')
for x in (24,61):
    p.line((x,8,x,21),fill='#96866f')
    for y in (10,19):
        p.point((x+1,y),fill='#706959')
p.rectangle((6,4,81,7),fill='#ccbea2',outline=ink)
back.save(root/'back.png')

sides = Image.new('RGBA',back.size)
p = ImageDraw.Draw(sides)
for x in (5,76):
    p.rectangle((x,5,x+6,49),fill='#998972',outline=ink)
    p.rectangle((x+1,7,x+5,23),fill='#c5b79a')
    p.line((x+1,22,x+5,22),fill='#dbc9aa')
    for y in (29,35,41):
        p.line((x+1,y,x+5,y),fill='#796f60')
    p.rectangle((x-1,45,x+7,50),fill='#ada796',outline='#726d60')
    for top in (1,20):
        p.rectangle((x-1,top,x+7,top+5),fill='#cbbda3',outline=ink)
        p.line((x+1,top+1,x+5,top+1),fill='#e1d2b7')
sides.save(root/'sprite.png')
