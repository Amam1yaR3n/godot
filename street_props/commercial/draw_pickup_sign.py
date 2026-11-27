from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, PAPER, TEAL, GOLD, DARK

p = Prop(46,59,(17,51))
d = p.d
for x in (11,22):
    d.rectangle((x,14,x+2,51),fill=SILVER,outline=INK)
    d.rectangle((x-1,49,x+3,52),fill=STEEL,outline=INK)
d.rounded_rectangle((4,3,30,22),3,fill=CREAM,outline=INK)
d.rectangle((14,6,19,8),fill=GOLD)
d.polygon([(9,14),(12,9),(21,9),(24,14),(25,14),(25,18),(9,18)],fill=DARK)
d.polygon([(12,13),(14,10),(20,10),(22,13)],fill="#a9c3bc")
d.point((11,16),fill=PAPER)
d.point((22,16),fill=PAPER)
d.rectangle((7,26,27,34),fill=TEAL,outline=INK)
d.polygon([(11,29),(19,29),(19,27),(24,30),(19,33),(19,31),(11,31)],fill=CREAM)
p.save("PickupSign",(15,5))

p = Prop(88,18,(44,2))
d = p.d
d.rectangle((2,2,85,4),fill=GOLD)
for x in (2,83):
    d.rectangle((x,2,x+2,4),fill=PAPER)
d.polygon([(36,10),(46,10),(46,7),(53,12),(46,16),(46,13),(36,13)],fill=CREAM)
p.save("PickupCurbMark",ground=True,shadow=False)
