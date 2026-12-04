"""Counter with two short returns, vitreous top and a continuous chrome apron."""
from pathlib import Path
from PIL import Image, ImageDraw

im=Image.new("RGBA",(184,42))
d=ImageDraw.Draw(im)
# On each depth slice the silhouette keeps the asymmetric north-side recess.
profile=[(1,6),(3,4),(17,4),(20,6),(20,12),(23,15),(150,15),(154,12),
         (154,3),(157,1),(167,1),(175,4),(181,9),(183,14),(183,18),
         (180,22),(174,25),(166,26),(12,26),(6,24),(2,21),(0,17),(0,9)]
for depth,fill,outline in [(15,"#b1a694","#8c8071"),(13,"#ded1b8","#9c9281"),
                           (8,"#bb775f","#946350"),(3,"#b8bbaa","#898c7d"),
                           (0,"#eedfc1","#a38b72")]:
    d.polygon([(x,y+depth) for x,y in profile],fill=fill,outline=outline)
d.line([(3,8),(4,6),(16,6)],fill="#f9ecd3")
d.line([(21,14),(24,17),(151,17),(156,13),(156,4)],fill="#dac9ad")
d.line([(3,19),(7,22),(13,24),(166,24),(174,23),(179,20)],fill="#f9e9ce")
d.line([(4,30),(11,33),(168,33),(177,30)],fill="#d1bca2")
d.line([(5,35),(12,38),(166,38),(175,36)],fill="#d0d0be")
im.save(Path(__file__).with_name("lunch_counter.png"))
