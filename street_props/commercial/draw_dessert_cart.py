from pixel_prop import Prop, INK, STEEL, CREAM, PAPER, CORAL, GOLD, WOOD

p = Prop(73,47,(25,38))
d = p.d
d.line([(43,31),(55,17)],fill=WOOD,width=3)
d.polygon([(43,13),(55,13),(58,18),(43,18)],fill=GOLD,outline=INK)
d.line((44,16,55,16),fill=WOOD)
d.line([(9,16),(4,15),(2,19),(7,21)],fill=STEEL,width=2)
d.line((41,28,42,39),fill=INK,width=2)
d.rectangle((7,16,43,33),fill="#9fbdb0",outline=INK)
d.line((8,31,40,31),fill="#7b9c92")
d.polygon([(7,17),(10,4),(40,4),(44,17),(43,21),(7,21)],fill=CREAM,outline=INK)
d.polygon([(9,17),(12,6),(38,6),(42,17)],fill="#94a9a7",outline=STEEL)
for x,color,lit in [(12,"#ce8a8b","#e4abb0"),(21,GOLD,CREAM),(30,"#9ca66c","#bec78b")]:
    d.rounded_rectangle((x,9,x+7,16),1,fill=STEEL)
    d.ellipse((x+1,10,x+6,15),fill=color)
    d.line((x+2,11,x+4,11),fill=lit)
d.line((11,10,15,6),fill=PAPER)
d.line((37,9,39,7),fill=PAPER)
for x in (14,36):
    d.ellipse((x-6,27,x+6,40),outline=INK,width=2)
    d.line((x,29,x,38),fill=WOOD)
    d.line((x-4,33,x+4,34),fill=WOOD)
    d.ellipse((x-1,32,x+1,35),fill=GOLD)
d.polygon([(21,26),(28,26),(24,32)],fill=GOLD)
d.ellipse((20,23,25,27),fill=CREAM)
d.ellipse((24,22,28,26),fill=CORAL)
p.save("GelatoCart",(37,11))
