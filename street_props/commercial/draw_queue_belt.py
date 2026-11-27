from pixel_prop import Prop, INK, STEEL, SILVER, BLUE, DARK

p=Prop(24,33,(9,26))
d=p.d
d.ellipse((4,23,14,28),fill=STEEL,outline=INK)
d.line((6,25,12,25),fill=SILVER)
d.rectangle((8,8,10,25),fill=SILVER,outline=STEEL)
d.rounded_rectangle((6,4,12,10),2,fill=INK)
d.ellipse((7,3,11,6),fill=SILVER,outline=STEEL)
p.save("QueuePost",(6,4))

p=Prop(39,33,(19,28))
d=p.d
d.line([(4,7),(12,8),(24,8),(34,7)],fill=DARK,width=3)
d.line([(4,6),(12,7),(24,7),(34,6)],fill=BLUE)
p.save("QueueBelt",(32,2),shadow=False)

p=Prop(13,56,(6,37))
d=p.d
d.polygon([(5,4),(7,4),(8,17),(7,28),(5,28),(6,17)],fill=DARK)
d.line((5,4,6,15),fill=BLUE)
p.save("QueueReturn",(2,24),shadow=False)
