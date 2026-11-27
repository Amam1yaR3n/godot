from pixel_prop import Prop, INK, CREAM, PAPER, TEAL, BLUE, CORAL, GOLD, WOOD

p = Prop(55,40,(22,33))
d = p.d
for x in (8,33):
    d.rectangle((x,25,x+4,34),fill=WOOD,outline=INK)
d.rectangle((7,20,39,30),fill=GOLD,outline=INK)
d.rectangle((11,23,35,27),fill=TEAL)
d.polygon([(5,3),(40,3),(44,19),(44,22),(2,22),(2,19)],fill=WOOD,outline=INK)
d.polygon([(6,4),(39,4),(42,18),(4,18)],fill=CREAM)
d.polygon([(7,14),(12,11),(17,11),(20,8),(24,9),(31,5),(35,6),(33,10),
           (27,11),(24,14),(17,15),(13,17),(7,17)],fill="#95ac8b")
d.line([(8,16),(16,13),(20,13),(24,10),(30,9),(33,7)],fill=BLUE)
d.line([(9,14),(14,12),(19,12),(22,9),(27,9),(30,7)],fill=CORAL)
d.ellipse((17,10,21,14),fill="#b55f51",outline=PAPER)
d.polygon([(35,3),(38,3),(41,21),(38,21)],fill=TEAL)
p.save("IslandWayfinder",(29,9))
