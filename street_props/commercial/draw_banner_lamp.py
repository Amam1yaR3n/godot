from pixel_prop import Prop, INK, STEEL, SILVER, CREAM, PAPER, TEAL, BLUE, CORAL

def lamp(name, cloth, shade, wave):
    p = Prop(67, 94, (26,86))
    d = p.d
    p.panel((20,80,31,88),STEEL,2)
    d.rectangle((24,6,28,84),fill=STEEL,outline=INK)
    d.line((25,7,25,81),fill=SILVER)
    d.rectangle((10,7,25,10),fill=STEEL,outline=INK)
    p.panel((2,5,16,12),STEEL,2)
    d.line((4,12,14,12),fill=CREAM)
    p.emit.line((4,12,14,12),fill=PAPER)
    for y in [26,52]:
        d.rectangle((24,y,46,y+2),fill=SILVER,outline=INK)
    d.polygon([(31,29),(46,29),(46,57),(39,53),(31,56)],fill=cloth,outline=INK)
    d.line((44,30,44,52),fill=shade)
    if wave:
        d.polygon([(32,46),(34,44),(37,40),(40,39),(42,40),(39,41),(39,43),
                   (42,44),(44,43),(43,46),(39,47),(36,45),(33,48)],fill=CREAM)
    else:
        d.ellipse((34,35,42,43),fill=CREAM)
        d.line((33,46,43,46),fill=CREAM)
    p.save(name,(9,6),street_lamp_pool=(-17,-8))

lamp("WaveBannerLamp", BLUE,TEAL,True)
lamp("SunBannerLamp", CORAL,"#ae695a",False)
