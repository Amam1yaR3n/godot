from service_pixels import canvas, HERE, STEEL, RIM, DARK, BRASS, BRASS_SHADE

img, d = canvas(82, 47)
for x in (3,75):
    d.rectangle((x,2,x+2,40), STEEL, outline=RIM)
    d.rectangle((x,43,x+3,46), DARK)
d.rounded_rectangle((2,0,79,4),1,fill=STEEL,outline=RIM)
d.line((4,1,76,1), "#d7d4bf")
for x in (21,59):
    d.rectangle((x-1,4,x+1,9), BRASS, outline=BRASS_SHADE)
    d.polygon([(x-10,15),(x-9,12),(x-5,9),(x-2,8),(x+2,8),
               (x+7,10),(x+10,14),(x+10,16),(x+7,17),(x-8,17)], BRASS, outline=BRASS_SHADE)
    d.line((x-6,13,x-2,10), "#ecd399", width=2)
    d.line((x-8,15,x+8,15), "#bd935c")
    d.line((x-7,16,x+7,16), "#f8d895")
d.polygon([(0,41),(3,37),(78,37),(81,41),(81,44),(79,45),(2,45),(0,44)], STEEL, outline=RIM)
d.rectangle((4,38,77,40), "#c8c7ad")
d.line((2,42,79,42), "#e2dcc3")
for x in (3,75):
    d.line((x,38,x+3,38), DARK)
img.save(HERE / "hot_display.png")
