"""Native 108 px steel car shelter. The roof can fade independently."""
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).parent
posts = Image.new('RGBA',(108,73))
p = ImageDraw.Draw(posts)
for x in (8,99):
    for foot in (37,69):
        p.rectangle((x-4,foot-2,x+4,foot+1), fill='#c5bca8',outline='#776f60')
        p.rectangle((x-2,max(7,foot-39),x+2,foot-2), fill='#688584',outline='#435855')
        p.line((x-1,max(8,foot-38),x-1,foot-4),fill='#a5b6ac')
    p.line((x,37,x+(8 if x<50 else -8),30),fill='#556d64',width=2)
posts.save(root/'sprite.png')
roof = Image.new('RGBA', posts.size)
p = ImageDraw.Draw(roof)
ink = '#566869'
p.polygon([(2,26),(5,3),(101,3),(105,26),(105,31),(2,31)],fill='#a2b3b4',outline=ink)
p.rectangle((5,4,101,6),fill='#c5ceca')
for x in range(11,100,13):
    p.line((x,7,x-1,25),fill='#899c9e')
    p.line((x+1,7,x,25),fill='#b9c6c4')
p.line((4,25,103,25),fill='#d5d6c9')
p.rectangle((2,27,105,31),fill='#648083',outline='#486362')
p.line((4,28,102,28),fill='#93a8a5')
for x in (7,98):
    p.rectangle((x,30,x+3,33),fill='#748682',outline='#526560')
roof.save(root/'roof.png')
