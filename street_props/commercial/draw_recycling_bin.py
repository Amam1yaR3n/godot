from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, PAPER, DARK

p = Prop(53,39,(22,32))
d = p.d
p.panel((4,5,39,32),STEEL,3)
d.rectangle((6,10,21,28),fill="#839fac")
d.rectangle((23,10,38,28),fill="#a4ad92")
d.ellipse((9,11,18,17),fill=DARK,outline=SILVER)
d.line((12,16,15,16),fill=STEEL)
d.rectangle((25,12,36,17),fill=DARK)
d.polygon([(25,11),(35,11),(37,14),(24,14)],fill=SILVER,outline=INK)
d.polygon([(14,19),(16,20),(15,22),(15,24),(12,27),(9,25),(12,21),(13,21)],fill=PAPER)
d.polygon([(29,19),(33,19),(32,21),(35,24),(34,26),(27,26),(27,23),(30,21)],fill=CREAM)
p.panel((2,2,40,10),"#c4b9a8",4,"#dbceba",STEEL)
p.save("DualStreamBin",(32,10))
