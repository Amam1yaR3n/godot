from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, BLUE, GOLD, DARK

def arrival(side):
    p = Prop(58,76,(24,66))
    d = p.d
    p.panel((18,61,28,67),STEEL,2)
    d.rectangle((22,17,26,63),fill=STEEL,outline=INK)
    d.line((23,19,23,62),fill=SILVER)
    if side:
        d.rounded_rectangle((20,2,28,31),2,fill=STEEL,outline=INK)
        d.rounded_rectangle((20,19,28,37),2,fill=DARK,outline=INK)
        d.line((21,5,21,18),fill=SILVER)
        p.save("ArrivalScreenSide",(7,10))
        return
    p.panel((4,10,42,30),STEEL,2)
    d.rounded_rectangle((6,17,40,28),2,fill=DARK)
    d.rectangle((19,13,25,16),fill=CREAM)
    d.line((20,14,24,14),fill=DARK)
    d.line((8,22,23,22),fill="#8cb8ae",width=2)
    d.rectangle((9,20,11,24),fill=BLUE)
    for y in (19,22,26):
        d.line((31,y,36,y),fill=GOLD)
    d.line((36,20,36,25),fill=GOLD,width=2)
    p.glow.paste(p.art.crop((7,18,39,28)),(7,18))
    p.save("ArrivalScreenFront",(10,6),light=(23,22,.48))

arrival(False)
arrival(True)
