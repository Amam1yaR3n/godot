from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, GOLD, WOOD, DARK

def signal(walk):
    p = Prop(31,60,(5,56))
    d = p.d
    for y in (9,17,34):
        d.rectangle((2,y,11,y+2),fill=SILVER,outline=INK)
    d.rectangle((10,15,12,34),fill=WOOD,outline=INK)
    p.panel((8,3,24,21),GOLD,2,STEEL,DARK)
    d.rectangle((10,7,22,19),fill=DARK)
    p.panel((7,30,15,39),GOLD,2)
    d.ellipse((9,34,13,38),fill=CREAM,outline=STEEL)
    if walk:
        c = "#a7cc99"
        d.ellipse((16,8,18,10),fill=c)
        d.line([(12,13),(15,11),(17,12),(20,13)],fill=c)
        d.line([(16,11),(15,15),(12,18)],fill=c,width=2)
        d.line([(15,15),(18,16),(19,18)],fill=c)
    else:
        c = "#ec9675"
        d.polygon([(12,13),(19,13),(21,11),(21,13),(18,18),(14,18)],fill=c)
        for x,y in [(12,10),(14,9),(16,8),(18,10)]:
            d.line((x,y,x,14),fill=c)
    p.save("WalkSignal" if walk else "StopHandSignal",shadow=False)

signal(False)
signal(True)
