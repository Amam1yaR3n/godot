from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, TEAL, BLUE, GOLD, DARK

def dock(occupied):
    p = Prop(58,43,(8,35))
    d = p.d
    if occupied:
        for x in [17,42]:
            d.ellipse((x-7,20,x+7,34),outline=INK,width=2)
            d.line((x-5,23,x+5,31),fill=SILVER)
            d.line((x,22,x,32),fill=SILVER)
        d.pieslice((34,18,50,34),180,345,fill=TEAL,outline=INK)
        d.line([(17,27),(21,14),(25,23),(29,26),(34,16),(42,27),(29,27)],
               fill=DARK,width=3)
        d.line([(20,16),(25,24),(29,25),(34,16),(42,26)],fill=BLUE,width=2)
        d.line([(21,15),(22,10),(20,8),(17,8)],fill=INK,width=2)
        d.line((33,17,34,12),fill=STEEL,width=2)
        d.line((30,12,37,12),fill=INK,width=3)
        d.polygon([(9,11),(19,11),(18,18),(11,18)],fill=CREAM,outline=INK)
        for x in [12,15,18]:
            d.point((x,14),fill=STEEL)
        d.line((27,26,30,30),fill=SILVER)
        d.line((28,30,32,30),fill=INK)
    p.panel((2,32,13,36),SILVER,2)
    d.polygon([(4,32),(4,22),(7,19),(12,22),(10,32)],fill=SILVER,outline=INK)
    d.line((5,23,9,24),fill=TEAL,width=2)
    p.save("DockWithBike" if occupied else "EmptyCycleDock",(10,6),
           extra_feet=[(24,-2,31,5)] if occupied else [])

dock(False)
dock(True)
p = Prop(38,47,(12,40))
d = p.d
p.panel((4,6,20,41),BLUE,3,CREAM,TEAL)
d.rectangle((5,7,19,11),fill=CREAM)
d.rectangle((7,13,17,18),fill=DARK)
d.line((8,15,13,15),fill=SILVER)
d.rectangle((14,19,17,20),fill=GOLD)
for x in (9,16):
    d.ellipse((x-2,23,x+2,27),outline=CREAM)
d.line([(9,25),(11,22),(13,25),(15,22),(16,25)],fill=CREAM)
d.rectangle((7,31,17,38),fill=SILVER,outline=STEEL)
p.save("CycleHireTerminal",(14,7))
