"""A two-cover round terrace table with its far and near bentwood chairs."""
from pathlib import Path
from PIL import Image, ImageDraw

im=Image.new("RGBA",(74,52))
d=ImageDraw.Draw(im)
rattan,edge,lit = "#bd9666","#846b50","#e2bf86"

def chair(d,x,y):
    for dx,dy in [(3,0),(17,0),(2,4),(16,5)]:
        d.line((x+dx,y+19,x+dx-1,y+25+dy),fill=edge,width=2)
        d.line((x+dx,y+19,x+dx-1,y+24+dy),fill=rattan)
    d.arc((x+2,y+16,x+17,y+25),0,160,fill=edge)
    d.arc((x+1,y,x+19,y+21),163,365,fill=edge,width=3)
    d.arc((x+2,y+1,x+18,y+20),165,360,fill=rattan,width=2)
    d.line((x+2,y+10,x+2,y+17),fill=edge,width=2)
    d.line((x+18,y+10,x+16,y+19),fill=edge,width=2)
    d.pieslice((x+5,y+4,x+15,y+13),175,365,fill="#d3ae76",outline="#a18056")
    d.line((x+6,y+9,x+14,y+9),fill=lit)
    d.ellipse((x,y+13,x+19,y+21),fill=rattan,outline=edge)
    d.ellipse((x+1,y+13,x+18,y+18),fill="#d3ad76",outline="#a3815d")
    d.line((x+5,y+15,x+10,y+14),fill=lit)

seat=Image.new("RGBA",(20,31))
chair(ImageDraw.Draw(seat),0,0)
seat.save(Path(__file__).with_name("terrace_chair.png"))
d.ellipse((28,36,44,42),fill=rattan,outline=edge)
d.rectangle((34,30,38,38),fill="#bc9064",outline=edge)
skirt=[(13,16),(19,11),(50,11),(56,16),(59,31),(55,34),(51,33),(46,36),
       (39,34),(35,37),(29,35),(24,36),(19,33),(15,34),(11,31)]
d.polygon(skirt,fill="#e6d5ba",outline="#ad9781")
d.line(skirt[6:]+[skirt[0]],fill="#bb8c77")
for x,y in [(18,30),(27,33),(40,32),(51,30)]:
    d.line((x+1,23,x,y),fill="#cdbba3")
d.ellipse((12,7,57,24),fill="#f2e7d0",outline="#bdaa91")
d.arc((15,9,54,22),183,295,fill="#fff2dc")

im.save(Path(__file__).with_name("linen_table.png"))
